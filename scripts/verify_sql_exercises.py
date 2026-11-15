"""Execute controlled SQL lessons on PostgreSQL and prove archive preservation."""
import argparse
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from sqlalchemy import select, text
from fi_platform import database as db
from fi_platform.history import write_json
from verify_postgres import local_url

ROOT = Path(__file__).resolve().parents[1]


def fingerprint(conn):
    """Digest all observation fields in primary-key order without changing data."""
    digest = hashlib.sha256()
    count = 0
    for row in conn.execute(select(db.observations).order_by(*db.observations.primary_key.columns)):
        digest.update((json.dumps(list(row), default=str, separators=(',', ':')) + '\n').encode())
        count += 1
    return {'rows': count, 'sha256': digest.hexdigest()}


def statements():
    sections = {}
    name = None
    for line in (ROOT / 'sql/controlled_crud.sql').read_text(encoding='utf-8').splitlines():
        if line.startswith('-- name: '):
            name = line.removeprefix('-- name: ')
            sections[name] = []
        elif name and not line.startswith('--'):
            sections[name].append(line)
    return {name: text('\n'.join(lines).strip().rstrip(';')) for name, lines in sections.items()}


def verify(engine):
    if engine.dialect.name != 'postgresql':
        raise ValueError('This lesson verifies actual PostgreSQL transaction semantics')
    sql = statements()
    with engine.connect() as conn:
        # A consistent read view also makes before/after comparisons reproducible.
        conn = conn.execution_options(isolation_level='REPEATABLE READ')
        transaction = conn.begin()
        try:
            before = fingerprint(conn)
            conn.execute(sql['create'])
            inserted = conn.execute(sql['insert']).rowcount
            assert inserted == 4
            updated = conn.execute(sql['update'], dict(corrected_rate=Decimal('.05'),
                record_id=2, expected_old_rate=Decimal('.50'))).fetchall()
            assert updated == [(2, Decimal('.05'))]
            # Optimistic old-value guard prevents accidentally repeating a correction.
            repeated = conn.execute(sql['update'], dict(corrected_rate=Decimal('.05'),
                record_id=2, expected_old_rate=Decimal('.50'))).fetchall()
            assert repeated == []
            deleted = conn.execute(sql['delete']).fetchall()
            assert deleted == [(4,)]
            remaining = conn.execute(sql['select']).fetchall()
            assert remaining == [(1, 24, date(2025, 1, 2), Decimal('.04')),
                (2, 24, date(2025, 1, 3), Decimal('.05')),
                (3, 120, date(2025, 1, 3), Decimal('.045'))]
            latest = conn.execute(sql['subquery']).fetchall()
            assert latest == [(24, date(2025, 1, 3), Decimal('.05')),
                (120, date(2025, 1, 3), Decimal('.045'))]
            # Demonstrate recovery from a hypothetical bad correction.
            savepoint = conn.begin_nested()
            conn.execute(sql['update'], dict(corrected_rate=Decimal('.90'),
                record_id=2, expected_old_rate=Decimal('.05')))
            savepoint.rollback()
            assert conn.execute(sql['select']).fetchall() == remaining
            after = fingerprint(conn)
            assert before == after
        finally:
            transaction.rollback()
        assert conn.execute(text("SELECT to_regclass('pg_temp.fi_sql_lesson')")).scalar_one() is None
        assert fingerprint(conn) == before
    return {'status': 'passed', 'synthetic_only': True, 'inserted_rows': inserted,
        'updated_ids': [2], 'repeat_update_rows': 0, 'deleted_duplicate_ids': [4],
        'remaining_rows': 3, 'correlated_subquery_rows': 2,
        'latest_per_tenor': [dict(tenor_months=r[0], observed_on=str(r[1]), rate=str(r[2])) for r in latest],
        'savepoint_rollback_verified': True, 'outer_rollback_removed_temp_table': True,
        'archive_before': before, 'archive_after': after,
        'sql_sha256': hashlib.sha256((ROOT/'sql/controlled_crud.sql').read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'artifacts/m2_closure/sql_verification.json')
    args = parser.parse_args()
    engine = db.make_engine(local_url())
    try:
        result = verify(engine)
    finally:
        engine.dispose()
    write_json(args.output, result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
