from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from sqlalchemy import select, insert
from fi_platform.treasury import fetch_year
from fi_platform.domain import DataError
from fi_platform.exceptions import ledger


def test_treasury_stream_limit_stops_consuming(monkeypatch):
    consumed=[]
    def chunks(chunk_size):
        for i in range(400):
            consumed.append(i);yield b'x'*65536
    response=SimpleNamespace(raise_for_status=lambda:None,iter_content=chunks,url='https://example.test')
    session=Mock();session.get.return_value=nullcontext(response)
    monkeypatch.setattr('fi_platform.treasury.requests.Session',lambda:nullcontext(session))
    with pytest.raises(DataError,match='20 MB'):fetch_year(2025)
    assert len(consumed)<400 and session.get.call_args.kwargs['stream'] is True


def test_exception_schema_adoption_and_future_version_rejection(engine):
    ledger.initialize(engine);ledger.initialize(engine)
    with engine.begin() as conn:
        assert list(conn.execute(select(ledger.schema_versions.c.version)).scalars())==[1]
        conn.execute(insert(ledger.schema_versions).values(version=99,applied_at='future'))
    with pytest.raises(ValueError,match='Unsupported'):ledger.initialize(engine)
