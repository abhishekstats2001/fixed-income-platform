"""Typed data contracts. Rates are decimal annual par yields, never zero rates."""

from dataclasses import asdict, dataclass
from datetime import date
import math

TENORS = {
    "BC_3MONTH": 3, "BC_6MONTH": 6, "BC_1YEAR": 12,
    "BC_2YEAR": 24, "BC_3YEAR": 36, "BC_5YEAR": 60,
    "BC_7YEAR": 84, "BC_10YEAR": 120, "BC_20YEAR": 240,
    "BC_30YEAR": 360,
}
PARSER_VERSION = "treasury-xml-core-tenors-v2"


@dataclass(frozen=True)
class QualityRules:
    min_rate: float = -0.05
    max_rate: float = 0.30
    stale_run_length: int = 5
    jump_bps: float = 50.0

    def __post_init__(self) -> None:
        if not all(math.isfinite(v) for v in (self.min_rate, self.max_rate, self.jump_bps)):
            raise ValueError("Quality thresholds must be finite")
        if self.min_rate >= self.max_rate or self.jump_bps <= 0:
            raise ValueError("Invalid quality thresholds")
        if type(self.stale_run_length) is not int or self.stale_run_length < 2:
            raise ValueError("stale_run_length must be an integer >= 2")

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Observation:
    observed_on: date
    tenor_months: int
    raw_value: str | None
    rate: float | None
    quality_status: str
    source_row: int


@dataclass(frozen=True)
class Finding:
    category: str
    severity: str
    message: str
    source_row: int | None = None
    observed_on: date | None = None
    tenor_months: int | None = None


@dataclass
class ParseResult:
    observations: list[Observation]
    findings: list[Finding]
    source_rows: int


class DataError(ValueError):
    """Source content is invalid or inconsistent with the requested dataset."""
