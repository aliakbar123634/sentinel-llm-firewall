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
from app.guards.input_guard import evaluate_input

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
    # Real Input Guard chalayein (Injection + PII Redaction)
    result = evaluate_input(request.prompt, request.context)
    latency_ms = round((time.perf_counter() - start_time) * 1000, 3)
    estimated_tokens = max(1, len(request.prompt) // 4)

    # SQLite mein sirf redacted_prompt aur real verdict save karein
    save_trace(
        {
            "trace_id": trace_id,
            "time": datetime.now(timezone.utc).isoformat(),
            "latency": latency_ms,
            "verdict": result["verdict"],
            "tokens": estimated_tokens,
            "cost": 0.0,
            "redacted_prompt": result["redacted_prompt"],
        }
    )

    # Header mein X-Trace-ID wapas bhejein
    response.headers["X-Trace-ID"] = trace_id
    
    
    return GuardResponse(
        verdict=result["verdict"],
        injection_score=result["injection_score"],
        pii_found=result["pii_found"],
        redacted_prompt=result["redacted_prompt"],
        reasons=result["reasons"],
        trace_id=trace_id,
    )




@app.get("/v1/traces/{trace_id}", response_model=TraceDetail)
# def get_trace(trace_id:str, api_key:str=Depends(verify_api_key)):
def read_trace(trace_id: str, api_key: str = Depends(verify_api_key)):
    trace=get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace








#   python -m venv venv 
#   uvicorn app.main:app --reload