from pydantic import BaseModel

class GuardRequest(BaseModel):
    prompt: str
    context: str | None = None

class GuardResponse(BaseModel):
    trace_id: str
    verdict: str
    reasons: list[str]

class TraceDetail(BaseModel):
    trace_id:str
    time:str
    latency:float
    verdict:str
    tokens:int
    cost:float
    redacted_prompt: str
