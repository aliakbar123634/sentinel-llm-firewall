from pydantic import BaseModel , Field
from typing import Optional

class GuardRequest(BaseModel):
    prompt: str
    context: str | None = None
    answer: str | None = None    # <-- YE LINE ADD KARO

class GuardResponse(BaseModel):
    trace_id: str
    reasons: list[str]
    verdict: str  # "allow", "flag", ya "block"
    injection_score: float
    pii_found: list[str]
    redacted_prompt: str

    output_checked: bool = False
    output_verdict: Optional[str] = None
    grounded_score: Optional[float] = None
    unsupported_claims: list[str] = Field(default_factory=list)
    judge_reason: Optional[str] = None
    warning: Optional[str] = None
   

class TraceDetail(BaseModel):
    trace_id:str
    time:str
    latency:float
    verdict:str      # allow / flag / block
    tokens:int
    cost:float
    redacted_prompt: str
    output_checked:bool = False
    grounded_score: Optional[float] = None
    output_verdict:Optional[str] = None           #   allow / flag / block
    unsupported_claims:list[str]
    judge_reason: str | None = None
    judge_model:str | None = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0


class OutputResult(BaseModel):
    output_verdict: str
    grounded_score: Optional[float] = None
    answer: Optional[str] = None
    warning: Optional[str] = None
    unsupported_claims: list[str] = Field(default_factory=list)
    judge_reason: Optional[str] = None
    error: Optional[str] = None
    tokens_in: int = 0 # <-- ye do line joro
    tokens_out: int = 0


class StatsResponsefields(BaseModel):
    total_requests: int
    allowed: int
    blocked: int
    flagged: int
    avg_latency_ms: float
    total_tokens_in: int
    total_tokens_out: int
    total_cost_usd: float