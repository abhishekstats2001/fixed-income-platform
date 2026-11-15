from pathlib import Path
from xml.sax.saxutils import escape

import pytest

from fi_platform.database import initialise, make_engine
from fi_platform.domain import TENORS


@pytest.fixture
def xml_feed():
    """Generate explicitly synthetic XML, never real market observations."""
    def build(rows):
        entries = []
        for day, changes in rows:
            values = {field: "4.00" for field in TENORS}
            values.update(changes)
            fields = "".join(f"<d:{field}>{escape(value)}</d:{field}>"
                             for field, value in values.items() if value is not None)
            entries.append(f"<entry><content><m:properties><d:NEW_DATE>{escape(day)}</d:NEW_DATE>{fields}</m:properties></content></entry>")
        return ("<feed xmlns='http://www.w3.org/2005/Atom' "
                "xmlns:m='http://schemas.microsoft.com/ado/2007/08/dataservices/metadata' "
                "xmlns:d='http://schemas.microsoft.com/ado/2007/08/dataservices'>"
                + "".join(entries) + "</feed>").encode()
    return build


@pytest.fixture
def engine(tmp_path: Path):
    database = make_engine("sqlite:///" + (tmp_path / "test.db").as_posix())
    initialise(database)
    yield database
    database.dispose()
