"""Evidence-backed upgrade inventory and fail-closed release acceptance.

Archived research evidence, current executed tests and hosted publication evidence
are distinct. None implies organizational independence or production approval.
"""
import ast
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

REGISTRY='config/validation/upgrade_acceptance.json'
EXPECTED={'A1.1','A1.2','A2.1','A2.2','A3','A4','B1','B2','B3','B4','B5.1','B5.2','B6',
          'C1','C2','C3','D1','D2','D3','E1','E2','E3','E4'}


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def contained(root,name):
    root=Path(root).resolve();path=(root/name).resolve()
    if not path.is_relative_to(root) or not path.is_file():raise ValueError('Missing or out-of-root evidence: '+str(name))
    return path


def load_registry(root):
    root=Path(root);registry=json.loads(contained(root,REGISTRY).read_bytes())
    if registry.get('schema_version')!=1:raise ValueError('Unknown acceptance schema')
    if digest(contained(root,registry['specification']))!=registry['specification_sha256']:
        raise ValueError('Upgrade specification hash changed')
    rows=registry['capabilities'];ids=[r['id'] for r in rows]
    if len(ids)!=len(set(ids)) or set(ids)!=EXPECTED:raise ValueError('Missing or duplicate required capabilities')
    for row in rows:
        if row['production_ready'] is not False or row['organizational_independence'] is not False:
            raise ValueError('Unsupported production or independent organizational approval')
        if row['implementation']!='implemented_in_stated_scope' or not row['supported_scope'] or not row['limitations']:
            raise ValueError('Explicit supported scope and limitations required')
        if not row['source_files'] or not row['documentation'] or not row['test_selectors'] or row['benchmark'] not in registry['receipts']:
            raise ValueError('Concrete source, documentation, tests and benchmark required')
        for name in row['source_files']+row['documentation']:contained(root,name)
        for selector in row['test_selectors']:
            filename,function=selector.split('::')
            tree=ast.parse(contained(root,filename).read_text(encoding='utf-8'))
            if function not in {n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}:
                raise ValueError('Unknown test selector: '+selector)
    for name in registry['release_requirements']['documentation']:contained(root,name)
    return registry


def check_receipt(receipt,expected_count,*,revision=None,require_clean=False):
    checks=receipt.get('checks',[])
    if receipt.get('status')!='passed' or len(checks)!=expected_count or not checks:
        raise ValueError('Missing, incomplete or failed benchmark receipt')
    if not all(c.get('passed',c.get('status')=='pass') is True for c in checks):
        raise ValueError('Benchmark contains failed/nonboolean check')
    if revision is not None and receipt.get('source_revision')!=revision:raise ValueError('Benchmark revision mismatch')
    if require_clean and receipt.get('working_tree_dirty') is not False:raise ValueError('Dirty or unknown benchmark checkout')
    return len(checks)


def junit_results(path):
    document=ET.parse(path).getroot();cases=list(document.iter('testcase'))
    suites=list(document.iter('testsuite'))
    if not cases or not suites:raise ValueError('Executed JUnit cases required')
    if any(c.find(k) is not None for c in cases for k in ('failure','error','skipped')):
        raise ValueError('Failure, error or skip blocks final acceptance')
    if any(int(s.get(k,'0')) for s in suites for k in ('failures','errors','skipped')):
        raise ValueError('JUnit summary reports failure/error/skip')
    if sum(int(s.get('tests','0')) for s in suites)!=len(cases):raise ValueError('JUnit case count mismatch')
    names={(c.get('classname','').split('.')[-1],c.get('name','').split('[')[0]) for c in cases}
    return {'tests':len(cases),'failures':0,'errors':0,'skipped':0,
            'seconds':sum(float(s.get('time','0')) for s in suites)},names


def verify_test_mapping(registry,names):
    for row in registry['capabilities']:
        for selector in row['test_selectors']:
            file,function=selector.split('::')
            if (Path(file).stem,function) not in names:raise ValueError('Required test did not execute: '+selector)


def verify_archives(root):
    manifest=json.loads(contained(root,'config/validation/upgrade_archive_baseline.json').read_bytes())
    if not manifest['files']:raise ValueError('Empty preserved archive baseline')
    for name,sha in manifest['files'].items():
        if digest(contained(root,name))!=sha:raise ValueError('Archived bytes changed: '+name)
    return {'baseline_revision':manifest['revision'],'preserved_files':len(manifest['files'])}


def verify_learning(root):
    records=[]
    for p in sorted((Path(root)/'docs/model_development_learning_guide').glob('[0-9][0-9]_*.md')):
        if not 2<=int(p.name[:2])<=12:continue
        text=p.read_text(encoding='utf-8');sections=re.findall(r'^## (\d+)\. (.+)$',text,re.M)
        if [int(n) for n,_ in sections]!=list(range(1,13)):raise ValueError('Twelve ordered learning elements required: '+p.name)
        if not all(word in text.lower() for word in ('python','calibration','interview','exercise')) or not any(word in sections[8][1].lower() for word in ('validation','evidence')):
            raise ValueError('Missing substantive learning element: '+p.name)
        # Git text checkout may use CRLF on Windows and LF on Linux. Learning
        # content uses a declared LF text contract; archived numeric bytes do not.
        records.append({'chapter':p.name,'sections':12,'text_sha256_lf':hashlib.sha256(text.encode('utf-8')).hexdigest(),
                        'hash_contract':'UTF-8 text with normalized LF line endings',
                        'assessment':'Structural evidence only; learner understanding is not certified'})
    if len(records)!=11:raise ValueError('All eleven major model/engineering chapters required')
    return records


def verify_notebook(root,stem,minimum_plots):
    receipt=json.loads(contained(root,'notebooks/'+stem+'_execution_receipt.json').read_bytes())
    if receipt.get('errors')!=0 or receipt.get('fresh_kernel') is not True or receipt.get('embedded_plots',0)<minimum_plots:
        raise ValueError('Notebook execution incomplete: '+stem)
    for kind in ('notebook','html'):
        path=contained(root,'notebooks/'+receipt[kind])
        if digest(path)!=receipt[kind+'_sha256']:raise ValueError('Notebook digest mismatch: '+stem)
    book=json.loads(contained(root,'notebooks/'+receipt['notebook']).read_bytes())
    cells=[c for c in book['cells'] if c['cell_type']=='code']
    if len(cells)!=receipt['code_cells'] or any(c['execution_count'] is None for c in cells):
        raise ValueError('Unexecuted notebook cells')
    if any(o['output_type']=='error' for c in cells for o in c.get('outputs',[])):raise ValueError('Notebook error output')
    return {'notebook':receipt['notebook'],'code_cells':len(cells),'plots':receipt['embedded_plots'],'errors':0}


def build_snapshot(root):
    registry=load_registry(root);benchmarks=[]
    for key,item in registry['receipts'].items():
        path=contained(root,item['archived']);receipt=json.loads(path.read_bytes())
        count=check_receipt(receipt,item['archived_checks'])
        benchmarks.append({'family':key,'receipt':item['archived'],'checks':count,'sha256':digest(path),
                           'source_revision':receipt['source_revision'],'working_tree_dirty':receipt['working_tree_dirty']})
    rows=deepcopy(registry['capabilities'])
    for row in rows:
        row['tested']='Archived executed evidence; current-release regression is a separate gate'
        row['independently_validated']='Technical method described in technical_validation; no external approval'
    return {'schema_version':1,'scope':'Model-development upgrade, separate from original M1-M10 acceptance',
        'status':'research_capabilities_with_restrictions','capabilities':rows,'benchmarks':benchmarks,
        'specification_sha256':registry['specification_sha256'],'registry_sha256':digest(Path(root)/REGISTRY),
        'learning':verify_learning(root),'archive_preservation':verify_archives(root),
        'release_evidence':'Final exact-revision tests, security/container CI and publication receipts are in the Phase 6 release; this inventory does not claim those jobs ran merely because it exists.',
        'production_ready':False,'organizational_independence':False}
