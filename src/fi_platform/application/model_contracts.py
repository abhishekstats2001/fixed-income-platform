"""Strict, deliberately bounded interactive study contracts (all inputs synthetic)."""
from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)


class MeanReversion(Contract):
    kappa: float = Field(default=.6, ge=.05, le=3.)
    theta: float = Field(default=.04, ge=.005, le=.15)
    sigma: float = Field(default=.015, ge=.005, le=.3)


class GaussianParameters(Contract):
    a: float = Field(default=.2, ge=.05, le=3.)
    sigma: float = Field(default=.012, ge=.005, le=.08)


class ShortRateRequest(Contract):
    kind: Literal['short_rates'] = 'short_rates'
    seed: int = Field(default=20261117, ge=0, le=2**31-1000)
    paths: int = Field(default=1000, ge=100, le=4000)
    steps: int = Field(default=64, ge=16, le=256)
    horizon: float = Field(default=5., ge=.25, le=10.)
    initial_rate: float = Field(default=.03, ge=.005, le=.15)
    curve_shift: float = Field(default=0., ge=-.01, le=.03)
    vasicek: MeanReversion = Field(default_factory=MeanReversion)
    cir: MeanReversion = Field(default_factory=lambda: MeanReversion(sigma=.12))
    hull_white: GaussianParameters = Field(default_factory=GaussianParameters)


class DerivativesRequest(Contract):
    kind: Literal['derivatives'] = 'derivatives'
    seed: int = Field(default=20261117, ge=0, le=2**31-1000)
    paths: int = Field(default=1000, ge=100, le=2000, multiple_of=2)
    spot: float = Field(default=100., ge=50., le=200.)
    strike: float = Field(default=100., ge=50., le=200.)
    expiry: float = Field(default=1., ge=.1, le=3.)
    rate: float = Field(default=.03, ge=-.02, le=.1)
    dividend: float = Field(default=.01, ge=0., le=.1)
    volatility: float = Field(default=.2, ge=.05, le=.8)


class PortfolioRequest(Contract):
    kind: Literal['portfolio_risk'] = 'portfolio_risk'
    seed: int = Field(default=20261117, ge=0, le=2**31-1000)
    simulations: int = Field(default=128, ge=32, le=512)
    history_rows: int = Field(default=80, ge=40, le=180)
    lookback: int = Field(default=60, ge=20, le=160)
    replay_stride: int = Field(default=10, ge=5, le=50)
    discount_rate: float = Field(default=.03, ge=.015, le=.08)
    projection_rate: float = Field(default=.035, ge=.015, le=.1)
    black_volatility: float = Field(default=.25, ge=.1, le=.8)

    @model_validator(mode='after')
    def replay_budget(self):
        if not 2 <= len(range(self.lookback, self.history_rows, self.replay_stride)) <= 12:
            raise ValueError('Interactive replay requires 2..12 forecast dates')
        return self


ModelRequest = Annotated[Union[ShortRateRequest, DerivativesRequest, PortfolioRequest], Field(discriminator='kind')]
REQUEST = TypeAdapter(ModelRequest)


class RunResponse(Contract):
    run_id: str
    kind: Literal['short_rates', 'derivatives', 'portfolio_risk']
    status: Literal['running', 'completed', 'review_required', 'failed', 'interrupted']
    created_at: str
    finished_at: str | None
    model_version: str
    config_sha256: str
    config: dict
    calibration: dict
    artifacts: dict
    error_code: str | None
    report: dict | None = None
    reference: dict | None = None
    use: Literal['research_only'] = 'research_only'
    live_approved: Literal[False] = False


class RunList(Contract):
    runs: list[RunResponse]
    limit: int
    use: Literal['research_only'] = 'research_only'
    live_approved: Literal[False] = False


class ArtifactResponse(Contract):
    name: str
    sha256: str
    text: str
    use: Literal['research_only'] = 'research_only'


class BaselineResponse(Contract):
    kind: Literal['short_rates', 'derivatives', 'portfolio_risk']
    status: Literal['completed', 'review_required']
    report: dict
    artifacts: dict
    reference: dict
    origin: Literal['archived_phase_baseline']
    report_sha256: str
    use: Literal['research_only'] = 'research_only'
    live_approved: Literal[False] = False
