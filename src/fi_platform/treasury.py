"""Treasury Atom XML adapter and deterministic normalisation/quality checks."""

from collections import defaultdict
from dataclasses import replace
from datetime import date
from decimal import Decimal, InvalidOperation
import math
import re

from defusedxml import ElementTree
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from fi_platform.domain import DataError, Finding, Observation, ParseResult, QualityRules, TENORS

ENDPOINT = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
ATOM = "http://www.w3.org/2005/Atom"
META = "http://schemas.microsoft.com/ado/2007/08/dataservices/metadata"
DATA = "http://schemas.microsoft.com/ado/2007/08/dataservices"


def source_url(year: int) -> str:
    if not 1990 <= year <= 2100:
        raise ValueError("Treasury year must be between 1990 and 2100")
    return f"{ENDPOINT}?data=daily_treasury_yield_curve&field_tdr_date_value={year}"


def fetch_year(year: int) -> tuple[bytes, str]:
    url = source_url(year)
    retry = Retry(total=3, backoff_factor=1.0, status_forcelist=[408, 425, 429, 500, 502, 503, 504], respect_retry_after_header=True)
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        with session.get(url, timeout=(10, 40), stream=True,
                         headers={"User-Agent": "fi-platform public-data-research"}) as response:
            response.raise_for_status()
            payload = bytearray()
            for chunk in response.iter_content(chunk_size=65536):
                if len(payload) + len(chunk) > 20_000_000:
                    raise DataError("Annual response exceeds the 20 MB limit")
                payload.extend(chunk)
            return bytes(payload), response.url


def parse_xml(payload: bytes, rules: QualityRules, expected_year: int | None = None,
              expected_dates: set[date] | None = None) -> ParseResult:
    """Normalise ten selected tenors; quarantine conflicts and retain nulls.

    Unselected source fields remain in immutable raw XML. Repeated values are
    investigation candidates, not proof of stale data. No interpolation/filling.
    """
    if len(payload) > 20_000_000:
        raise DataError("XML exceeds the 20 MB limit")
    try:
        root = ElementTree.fromstring(payload)
    except Exception as exc:
        raise DataError("Invalid or unsafe Treasury XML") from exc
    if root.tag != f"{{{ATOM}}}feed":
        raise DataError("Expected Treasury Atom feed; received another document")
    if any(link.get("rel") == "next" for link in root.findall(f"{{{ATOM}}}link")):
        raise DataError("Paginated response: use the annual endpoint; partial data rejected")
    entries = root.findall(f"{{{ATOM}}}entry")
    if not entries:
        raise DataError("Treasury feed contains no observations")
    # Validate the schema at feed level: historical feeds can contain dated rows
    # with no yields (e.g. a non-publication placeholder). Retain those as nulls.
    if not any(root.find(f".//{{{DATA}}}{field}") is not None for field in TENORS):
        raise DataError("Source contains none of the selected nominal par-yield fields")
    candidates: dict[tuple[date, int], list[Observation]] = defaultdict(list)
    findings: list[Finding] = []
    for row_number, entry in enumerate(entries, start=1):
        props = entry.find(f".//{{{META}}}properties")
        if props is None:
            raise DataError(f"Row {row_number}: missing properties; unexpected source schema")
        date_element = props.find(f"{{{DATA}}}NEW_DATE")
        raw_date = date_element.text if date_element is not None else None
        try:
            if raw_date is None or not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T.*)?", raw_date):
                raise ValueError("invalid ISO date")
            observed_on = date.fromisoformat(raw_date[:10])
        except ValueError:
            findings.append(Finding("invalid_date", "error", f"Rejected date: {raw_date!r}", row_number))
            continue
        if expected_year is not None and observed_on.year != expected_year:
            raise DataError(f"Date {observed_on} lies outside requested year {expected_year}")
        if not any(props.find(f"{{{DATA}}}{field}") is not None for field in TENORS):
            findings.append(Finding("empty_curve_row", "warning", "Dated source row contains no selected yields; preserved as NULL", row_number, observed_on))
        if observed_on.weekday() >= 5:
            findings.append(Finding("unexpected_weekend", "warning", "Publication date falls on a weekend", row_number, observed_on))
        for field, months in TENORS.items():
            elements = props.findall(f"{{{DATA}}}{field}")
            if len(elements) > 1:
                raise DataError(f"Row {row_number}: duplicate XML element {field}")
            element = elements[0] if elements else None
            raw_value = element.text.strip() if element is not None and element.text else None
            if element is not None and element.get(f"{{{META}}}null") == "true":
                raw_value = None
            rate: float | None = None
            status = "valid"
            if not raw_value or raw_value.upper() in {"N/A", "NA", "NULL"}:
                status = "missing"
                findings.append(Finding("missing_value", "warning", "No published value; retained as NULL", row_number, observed_on, months))
            else:
                try:
                    value = Decimal(raw_value) / Decimal(100)
                    if not value.is_finite():
                        raise InvalidOperation
                    rate = float(value)
                    if not math.isfinite(rate):
                        raise InvalidOperation
                except (InvalidOperation, ValueError, OverflowError):
                    status, rate = "invalid", None
                    findings.append(Finding("invalid_numeric", "error", f"Rejected numeric value: {raw_value!r}", row_number, observed_on, months))
                else:
                    if not rules.min_rate <= rate <= rules.max_rate:
                        status = "out_of_range"
                        findings.append(Finding("out_of_range", "error", f"Rate {rate} outside [{rules.min_rate}, {rules.max_rate}]; quarantined", row_number, observed_on, months))
                        rate = None
            candidates[(observed_on, months)].append(Observation(observed_on, months, raw_value, rate, status, row_number))
    observations: list[Observation] = []
    for key, group in sorted(candidates.items()):
        first = group[0]
        if len(group) > 1:
            signatures = {(o.rate, o.quality_status, o.raw_value if o.rate is None else None) for o in group}
            if len(signatures) > 1:
                first = replace(first, rate=None, quality_status="conflict")
                findings.append(Finding("conflicting_duplicate", "error", "Different values for the same date/tenor; candidates quarantined in raw source", first.source_row, *key))
            else:
                findings.append(Finding("duplicate", "warning", f"Collapsed {len(group)} equivalent observations", first.source_row, *key))
        observations.append(first)
    if not observations:
        raise DataError("No records with valid observation dates")
    if expected_dates is not None:
        if not expected_dates or any(type(day) is not date for day in expected_dates):
            raise ValueError("Expected publication dates must be a non-empty set of dates")
        if expected_year is not None and any(day.year != expected_year for day in expected_dates):
            raise ValueError("Publication calendar contains dates outside the requested year")
        observed_dates = {o.observed_on for o in observations}
        for absent in sorted(expected_dates - observed_dates):
            findings.append(Finding("missing_date", "warning", "Expected publication date absent from source; no synthetic row created", observed_on=absent))
    for months in TENORS.values():
        previous: Observation | None = None
        streak = 0
        for current in (o for o in observations if o.tenor_months == months):
            if current.rate is None:
                previous, streak = None, 0
                continue
            if previous is not None:
                change_bps = (current.rate - previous.rate) * 10_000
                if abs(change_bps) > rules.jump_bps and not math.isclose(abs(change_bps), rules.jump_bps, abs_tol=1e-9):
                    findings.append(Finding("large_change", "warning", f"Change since {previous.observed_on}: {change_bps:.6f} bp", current.source_row, current.observed_on, months))
                streak = streak + 1 if current.rate == previous.rate else 1
            else:
                streak = 1
            if streak == rules.stale_run_length:
                findings.append(Finding("stale_candidate", "warning", f"Unchanged for {streak} consecutive available observations; investigate, not a confirmed error", current.source_row, current.observed_on, months))
            previous = current
    return ParseResult(observations, findings, len(entries))
