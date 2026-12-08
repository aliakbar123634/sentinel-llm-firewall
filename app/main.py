from fastapi import FastAPI , Depends , HTTPException , Security
from fastapi.security import APIKeyHeader
from app.config import settings
from app.models import GuardRequest , GuardResponse

app=FastAPI(
    title="Sentinel LLM Firewall",
    description="Security and guardrail layer for LLM applications",
    version="0.1.0",
)

api_key_header=APIKeyHeader(name="X-API-Key", scheme_name="API Key" , auto_error=False)

def verify_api_key(api_key:str| None = Security(api_key_header)):
    if not api_key or api_key != settings.API_KEY:
        raise HTTPException(status_code=401 , detail="Invalid API key")
    return api_key


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/v1/guard" , response_model=GuardResponse)
def guard(request:GuardRequest , api_key:str=Depends(verify_api_key)):
    return GuardResponse(verdict="allow", reasons=[])







#   python -m venv venv 
#   uvicorn app.main:app --reload