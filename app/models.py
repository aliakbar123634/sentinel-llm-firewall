from pydantic import BaseModel

class GuardRequest(BaseModel):
    prompt: str
    context: str | None = None

class GuardResponse(BaseModel):
    trace_id: str
    reasons: list[str]
    verdict: str  # "allow", "flag", ya "block"
    injection_score: float
    pii_found: list[str]
    redacted_prompt: str
   

class TraceDetail(BaseModel):
    trace_id:str
    time:str
    latency:float
    verdict:str
    tokens:int
    cost:float
    redacted_prompt: str
