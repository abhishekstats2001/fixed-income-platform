"""Bounded synchronous model studies, immutable artifacts and durable run metadata."""
from datetime import datetime, timezone
import hashlib
import json
import logging
import os
from pathlib import Path
from uuid import UUID, uuid4

from filelock import FileLock, Timeout
from sqlalchemy import URL, select, update, func
from fi_platform.database import make_engine
from fi_platform.migrations import upgrade
from fi_platform.model_storage import model_runs
from .model_contracts import REQUEST, ShortRateRequest, DerivativesRequest, PortfolioRequest, RunResponse

logger = logging.getLogger(__name__)
REGISTRY = {
    'short_rates': ('short_rates', 'upgrade_phase1_2026-11-16', ShortRateRequest),
    'derivatives': ('options', 'upgrade_phase2_2026-11-16', DerivativesRequest),
    'portfolio_risk': ('model_risk', 'upgrade_phase3_2026-11-17', PortfolioRequest),
}


class RunBusy(ValueError): pass
class RunMissing(ValueError): pass
class EvidenceCorrupt(ValueError): pass
class RunQuota(ValueError): pass


def encoded(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False).encode('utf-8')


def digest(raw): return hashlib.sha256(raw).hexdigest()


def run_engine(kind, request, output):
    if kind == 'short_rates':
        from fi_platform.short_rates.service import run_request
    elif kind == 'derivatives':
        from fi_platform.pricing.options.service import run_request
    else:
        from fi_platform.risk.upgrade import run_request
    return run_request(request, output)


def metadata_engine(state):
    if os.environ.get('FI_APP_POSTGRES_HOST'):
        password = os.environ.get('POSTGRES_PASSWORD')
        if not password: raise ValueError('PostgreSQL password is required')
        url = URL.create('postgresql+psycopg', username=os.environ.get('FI_APP_POSTGRES_USER', 'fi_user'),
                         password=password, host=os.environ['FI_APP_POSTGRES_HOST'],
                         port=int(os.environ.get('FI_APP_POSTGRES_PORT', '5432')),
                         database=os.environ.get('FI_APP_POSTGRES_DB', 'fi_platform'))
        return make_engine(url.render_as_string(hide_password=False))
    return make_engine('sqlite:///' + (state/'model_runs.db').as_posix())


class ModelRuns:
    def __init__(self, root, state, engine=None):
        self.root, self.state = Path(root).resolve(), Path(state).resolve()
        self.state.mkdir(parents=True, exist_ok=True)
        self.folder = self.state/'model_runs'
        self.folder.mkdir(exist_ok=True)
        with FileLock(str(self.state/'model-store.lock'), timeout=10):
            identity = self.state/'model-store.json'
            if not identity.exists(): identity.write_bytes(encoded({'store_id':str(uuid4())}))
            self.store_id = str(UUID(json.loads(identity.read_bytes())['store_id']))
        self.engine = engine if engine is not None else metadata_engine(self.state)
        upgrade(self.engine)

    def catalog(self):
        return {'studies': [{'kind': kind, 'default_request': cls().model_dump(),
                            'request_schema': cls.model_json_schema(),
                            'baseline': '/v1/model-studies/'+kind} for kind, (_, _, cls) in REGISTRY.items()],
                'limits': {'concurrent_runs_per_shared_state': 1, 'retained_runs': 500,
                           'artifact_store_bytes': 500_000_000, 'run_artifact_bytes': 25_000_000},
                'use': 'research_only', 'live_approved': False,
                'notes': ['Synthetic research; study parameters are bounded interactive controls.',
                          'Black-Scholes controls affect the equity example; rate-option and surface examples retain their labelled fixed synthetic configurations.',
                          'Synchronous local/shared-volume deployment; no distributed execution or independent human approval.']}

    def config(self, request):
        request = REQUEST.validate_python(request)
        values = request.model_dump(); kind = values.pop('kind')
        raw = (self.root/'config'/REGISTRY[kind][0]/'synthetic_study.json').read_bytes()
        config = json.loads(raw)
        if kind == 'short_rates':
            shift = values.pop('curve_shift')
            config['curve']['zero_rates'] = [x+shift for x in config['curve']['zero_rates']]
        config.update(values)
        return kind, config

    def _path(self, run_id):
        if str(UUID(run_id)) != run_id: raise ValueError('Canonical run UUID required')
        path = (self.folder/run_id).resolve()
        if not path.is_relative_to(self.folder.resolve()): raise ValueError('Invalid run location')
        return path

    def _row(self, run_id):
        self._path(run_id)
        with self.engine.connect() as conn:
            row = conn.execute(select(model_runs).where(model_runs.c.run_id == run_id, model_runs.c.store_id == self.store_id)).mappings().first()
        if row is None: raise RunMissing('Model run not found')
        return dict(row)

    @staticmethod
    def _public(row):
        result = {k: row[k] for k in ('run_id','kind','status','model_version','config_sha256','error_code')}
        for name in ('created_at', 'finished_at'):
            value = row[name]
            result[name] = (value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)).isoformat() if value is not None else None
        for name in ('config', 'calibration', 'artifacts'):
            result[name] = json.loads(row[name+'_json'])
        return RunResponse(**result).model_dump()

    def list(self, limit=20):
        if type(limit) is not int or not 1 <= limit <= 100: raise ValueError('Limit must be 1..100')
        with self.engine.connect() as conn:
            rows = conn.execute(select(model_runs).where(model_runs.c.store_id == self.store_id).order_by(model_runs.c.created_at.desc(), model_runs.c.run_id).limit(limit)).mappings()
            return {'runs': [self._public(dict(r)) for r in rows], 'limit': limit,
                    'use': 'research_only', 'live_approved': False}

    def _read(self, folder, name, manifest):
        if name not in manifest or Path(name).name != name: raise RunMissing('Artifact not registered')
        path = (folder/name).resolve()
        if not path.is_relative_to(folder.resolve()): raise EvidenceCorrupt('Artifact location failed integrity check')
        raw = path.read_bytes()
        if len(raw) > 5_000_000 or digest(raw) != manifest[name]:
            raise EvidenceCorrupt('Artifact size or SHA256 integrity check failed')
        return raw

    def get(self, run_id):
        row = self._row(run_id); result = self._public(row)
        if row['status'] in ('completed', 'review_required'):
            result['report'] = json.loads(self._read(self._path(run_id)/'output', 'report.json', result['artifacts']))
            result['reference'] = self.reference(row['kind'])
        return RunResponse(**result).model_dump()

    def artifact(self, run_id, name):
        row = self._row(run_id)
        if row['status'] not in ('completed', 'review_required'): raise RunMissing('Run has no accepted artifacts')
        manifest = json.loads(row['artifacts_json'])
        raw = self._read(self._path(run_id)/'output', name, manifest)
        return {'name': name, 'sha256': digest(raw), 'text': raw.decode('utf-8'), 'use': 'research_only'}

    def reference(self, kind):
        if kind not in REGISTRY: raise ValueError('Unknown study kind')
        path = self.root/'artifacts'/REGISTRY[kind][1]/'verification.json'
        raw = path.read_bytes(); saved = json.loads(raw)
        return {'status': saved['status'], 'comparisons': len(saved['checks']), 'sha256': digest(raw),
                'evidence': path.relative_to(self.root).as_posix(),
                'scope': 'Archived baseline numerical validation, not a revalidation of this user-selected run.',
                'independent_organizational_validation': False}

    def baseline(self, kind, artifact=None):
        if kind not in REGISTRY: raise ValueError('Unknown study kind')
        folder = self.root/'artifacts'/REGISTRY[kind][1]/'study'
        raw = (folder/'report.json').read_bytes(); report = json.loads(raw)
        if artifact is not None:
            raw = self._read(folder, artifact, report['artifact_sha256'])
            return {'name': artifact, 'sha256': digest(raw), 'text': raw.decode('utf-8'), 'use': 'research_only'}
        return {'kind': kind, 'status': report['status'], 'report': report,
                'artifacts': report['artifact_sha256'], 'reference': self.reference(kind),
                'origin': 'archived_phase_baseline', 'report_sha256': digest(raw),
                'use': 'research_only', 'live_approved': False}

    def run(self, request):
        kind, config = self.config(request)  # Reject before allocating a run or touching study files.
        try:
            with FileLock(str(self.state/'model-run.lock'), timeout=0):
                return self._run_locked(kind, config)
        except Timeout as exc:
            raise RunBusy('Another model study is running; reopen its result before submitting again') from exc

    def _run_locked(self, kind, config):
        with self.engine.begin() as conn:
            if conn.execute(select(func.count()).select_from(model_runs).where(model_runs.c.store_id == self.store_id)).scalar_one() >= 500:
                raise RunQuota('Run retention limit reached; archive runtime evidence before more runs')
            # With the shared-state lock held, prior running rows cannot have an active owner.
            conn.execute(update(model_runs).where(model_runs.c.status == 'running', model_runs.c.store_id == self.store_id).values(
                status='interrupted', finished_at=datetime.now(timezone.utc), error_code='process_interrupted'))
        if sum(p.stat().st_size for p in self.folder.rglob('*') if p.is_file()) > 475_000_000:
            raise RunQuota('Artifact storage budget reached; archive runtime evidence before more runs')
        run_id = str(uuid4()); folder = self._path(run_id); folder.mkdir(exist_ok=False)
        raw = encoded(config); (folder/'request.json').write_bytes(raw)
        with self.engine.begin() as conn:
            conn.execute(model_runs.insert().values(run_id=run_id, store_id=self.store_id, kind=kind, status='running',
                created_at=datetime.now(timezone.utc), model_version='1.0.0', config_sha256=digest(raw),
                config_json=raw.decode(), calibration_json='{}', artifacts_json='{}'))
        logger.info('model_run id=%s kind=%s stage=compute status=running', run_id, kind)
        try:
            report = run_engine(kind, folder/'request.json', folder/'output')
            files = sorted((folder/'output').iterdir())
            if any(not p.is_file() or p.is_symlink() or p.stat().st_size > 5_000_000 for p in files):
                raise EvidenceCorrupt('Unsupported artifact or per-file budget exceeded')
            if sum(p.stat().st_size for p in files) > 25_000_000:
                raise EvidenceCorrupt('Per-run artifact budget exceeded')
            hashes = {p.name: digest(p.read_bytes()) for p in files}
            if json.loads((folder/'output/report.json').read_bytes()) != report or report['config_sha256'] != digest(raw):
                raise EvidenceCorrupt('Engine report or input provenance mismatch')
            for name, sha in report['artifact_sha256'].items():
                if hashes.get(name) != sha: raise EvidenceCorrupt('Engine artifact provenance mismatch')
            calibration = {'timestamp': report['created_at_utc'], 'models': {}}
            for name, value in report.get('pricing_Q_calibration', report.get('calibrations', {})).items():
                calibration['models'][name] = {key: value.get(key) for key in (
                    'parameters','objective','status','residuals','max_price_error','weak_identification')}
            status = report['status']
            if status not in ('completed','review_required'): raise EvidenceCorrupt('Unexpected engine status')
            with self.engine.begin() as conn:
                conn.execute(update(model_runs).where(model_runs.c.run_id == run_id).values(
                    status=status, finished_at=datetime.now(timezone.utc),
                    calibration_json=encoded(calibration).decode(), artifacts_json=encoded(hashes).decode()))
        except Exception:
            # No exception text/credentials/paths enter public responses or logs.
            with self.engine.begin() as conn:
                conn.execute(update(model_runs).where(model_runs.c.run_id == run_id).values(
                    status='failed', finished_at=datetime.now(timezone.utc), error_code='calculation_failed'))
            logger.warning('model_run id=%s kind=%s stage=compute status=failed', run_id, kind)
            return self.get(run_id)
        logger.info('model_run id=%s kind=%s stage=persist status=%s', run_id, kind, status)
        return self.get(run_id)
