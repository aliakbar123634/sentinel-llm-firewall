from fastapi import FastAPI , Depends , HTTPException , Security , Response , Request
from fastapi.security import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings , estimate_cost
from app.models import GuardRequest , GuardResponse , TraceDetail
from contextlib import asynccontextmanager
from .store import init_db
import time 
import uuid
from app.store import save_trace , get_trace
from datetime import datetime, timezone
from app.guards.injection import InjectionRule , detect_injection
from app.guards.input_guard import evaluate_input
from app.output_guard import evaluate_output
from app.models import StatsResponsefields
from .store import get_db_connection
from fastapi import Query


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


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def timming_middleware(request:Request , call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    end_time = time.perf_counter()
    latency_ms = (end_time - start_time) * 1000
    response.headers["X-Latency-Ms"] = f"{latency_ms:.2f}"
    return response



api_key_header=APIKeyHeader(name="X-API-Key", scheme_name="API Key" , auto_error=False)

def verify_api_key(api_key:str| None = Security(api_key_header)):
    if not api_key or api_key != settings.API_KEY:
        raise HTTPException(status_code=401 , detail="Invalid API key")
    return api_key


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/v1/guard" , response_model=GuardResponse)
async def guard(request:GuardRequest , response:Response, api_key:str=Depends(verify_api_key)):
    start_time=time.perf_counter()
    trace_id=str(uuid.uuid4())
    # Real Input Guard chalayein (Injection + PII Redaction)
    result = evaluate_input(request.prompt, request.context)
    output_checked=False
    output_result=None
    tokens_in=0
    tokens_out=0
    cost_usd=0.0
    if result['verdict'] != "block" and request.answer and request.context:
        output_checked=True
        output_result=await evaluate_output(
            context=request.context,
            answer=request.answer
        )
        tokens_in=output_result.tokens_in or 0
        tokens_out=output_result.tokens_out or 0
        cost_usd=estimate_cost(tokens_in , tokens_out)
    latency_ms = round((time.perf_counter() - start_time) * 1000, 3)

    estimated_tokens = max(1, len(request.prompt) // 4)

# Default values: jab Output Guard execute na ho
    grounded_score = None
    output_verdict = None
    unsupported_claims = []
    judge_reason = None
    judge_model = None
    warning = None

# Output Guard result se actual values extract karo
    if output_result is not None:
        grounded_score = output_result.grounded_score
        output_verdict = output_result.output_verdict
        unsupported_claims = output_result.unsupported_claims
        judge_reason = output_result.judge_reason
        warning = output_result.warning
        tokens_in=tokens_in
        tokens_out=tokens_out
        cost_usd=cost_usd

        if output_checked:
            judge_model = settings.JUDGE_MODEL                

    # SQLite mein sirf redacted_prompt aur real verdict save karein
    save_trace(
    {
        "trace_id": trace_id,
        "time": datetime.now(timezone.utc).isoformat(),
        "latency": latency_ms,
        "latency_ms": latency_ms, 
        "verdict": result["verdict"],
        "tokens": estimated_tokens,
        "cost": cost_usd,
        "tokens_in":tokens_in,
        "tokens_out":tokens_out,
        "cost_usd":cost_usd,
        "redacted_prompt": result["redacted_prompt"],
        "output_checked": output_checked,
        "grounded_score": grounded_score,
        "output_verdict": output_verdict,
        "unsupported_claims": unsupported_claims,
        "judge_reason": judge_reason,
        "judge_model": judge_model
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
        output_checked=output_checked,
        output_verdict=output_verdict,
        grounded_score=grounded_score,
        unsupported_claims=unsupported_claims,
        judge_reason=judge_reason,
        warning=warning
    )


@app.get("/v1/traces/{trace_id}", response_model=TraceDetail)
# def get_trace(trace_id:str, api_key:str=Depends(verify_api_key)):
def read_trace(trace_id: str, api_key: str = Depends(verify_api_key)):
    trace=get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace


@app.get("/v1/stats", response_model=StatsResponsefields)
# async def stats_endpoint():
async def stats_endpoint(api_key: str = Depends(verify_api_key)):
    conn=get_db_connection()
    # Query 1: Overall statistics
    stats=conn.execute("""
    SELECT 
    COUNT (*) AS total_requests,
    AVG(latency_ms) AS avg_latency_ms,
    SUM(tokens_in) AS total_tokens_in,
    SUM(tokens_out) AS total_tokens_out,
    SUM(cost_usd) AS total_cost_usd
    FROM traces
    """).fetchone()
    # Query 2: Count each verdict
    verdict_rows=conn.execute("""
    SELECT verdict , COUNT(*) AS count
    FROM traces
    GROUP BY verdict
    """).fetchall()
    # Convert rows into dictionary
    verdict_counts = {}
    for row in verdict_rows:
        verdict = row["verdict"]
        count = row["count"]
        verdict_counts[verdict] = count

    result= {
        "total_requests":stats["total_requests"],
        "allowed":verdict_counts.get("allow", 0),
        "blocked":verdict_counts.get("block", 0),
        "flagged":verdict_counts.get("flag", 0),
        "avg_latency_ms": stats["avg_latency_ms"] or 0.0,
        "total_tokens_in": stats["total_tokens_in"] or 0,
        "total_tokens_out": stats["total_tokens_out"] or 0,
        "total_cost_usd": stats["total_cost_usd"] or 0.0        
    }    
    conn.close()
    return result


@app.get("/v1/traces")
def read_recent_traces(
    limit:int = Query(default=10, ge=1, le=100) , api_key: str = Depends(verify_api_key)
):
    conn=get_db_connection()
    traces=conn.execute("""
    SELECT 
        trace_id, time, verdict, latency_ms, cost_usd
        FROM traces
        ORDER BY time DESC
        LIMIT ?
        """,(limit,)).fetchall()
    conn.close()
    result=[]
    for trace in traces:
        dict_converted=dict(trace)
        result.append(dict_converted)
    return result     
        

#   python -m venv venv 
#   uvicorn app.main:app --reload