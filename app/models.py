from pydantic import BaseModel

class GuardRequest(BaseModel):
    prompt: str
    context: str | None = None

class GuardResponse(BaseModel):
    verdict: str
    reasons: list[str]
