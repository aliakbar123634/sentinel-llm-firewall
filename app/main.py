from fastapi import FastAPI , Depends , HTTPException , Security , Response
from fastapi.security import APIKeyHeader
from app.config import settings
from app.models import GuardRequest , GuardResponse , TraceDetail
from contextlib import asynccontextmanager
from .store import init_db
import time 
import uuid
from app.store import save_trace , get_trace
from datetime import datetime, timezone
from app.guards.injection import InjectionRule , detect_injection


@asynccontextmanager
async def lifespan(app:FastAPI):
    # Server start hone se pehle table create karega
    init_db()
    yield
    

app=FastAPI(
    title="Sentinel LLM Firewall",
    description="Security and guardrail layer for LLM applications",
    version="0.1.0",
    lifespan=lifespan,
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
def guard(request:GuardRequest , response:Response, api_key:str=Depends(verify_api_key)):
    start_time=time.perf_counter()
    trace_id=str(uuid.uuid4())
    # Prompt ko injection detector se scan karein
    injection_result=detect_injection(request.prompt)
    score=injection_result["score"]
    matched_patterns=injection_result["matched_patterns"]
    verdict="allow"
    # 2. Score ki bunyad par faisla (verdict) karein
    if score >= 0.5:
        verdict="block"
        reasons = matched_patterns
    else:
        verdict="allow"
        reasons=[]    
    # reasons=[]
    # latency_ms=((time.perf_counter()-start_time)*1000, 3)
    latency_ms = round((time.perf_counter() - start_time) * 1000, 3)
    save_trace({
        "trace_id":trace_id,
        "time":datetime.now(timezone.utc).isoformat(),
        "latency":latency_ms,
        "verdict":verdict,
        "tokens": len(request.prompt) // 4,
        "cost":0.0,
        "redacted_prompt":"[REDACTED_STUB]",
    })
    response.headers["X-Trace-ID"]=trace_id
    return GuardResponse(
        trace_id=trace_id,
        verdict=verdict,
        reasons=reasons,
    )
    # return GuardResponse(verdict="allow", reasons=[])


@app.get("/v1/traces/{trace_id}", response_model=TraceDetail)
# def get_trace(trace_id:str, api_key:str=Depends(verify_api_key)):
def read_trace(trace_id: str, api_key: str = Depends(verify_api_key)):
    trace=get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace








#   python -m venv venv 
#   uvicorn app.main:app --reload