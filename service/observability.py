import time
from fastapi import Request
from prometheus_client import Counter, Histogram, Gauge
# import prometheus_client

# Metrics Definition
REQUEST_COUNT = Counter(
    "qsaf_request_total", "Total prompt protection requests", ["status"]
)
REQUEST_LATENCY = Histogram(
    "qsaf_request_latency_seconds", "Request latency", ["endpoint"]
)
RISK_SCORE_GAUGE = Gauge(
    "qsaf_latest_risk_score", "Latest risk score detected"
)
BLOCKED_COUNT = Counter(
    "qsaf_blocked_prompts_total", "Total blocked prompts", ["reason"]
)

async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    REQUEST_LATENCY.labels(endpoint=request.url.path).observe(process_time)
    REQUEST_COUNT.labels(status=response.status_code).inc()
    
    return response

def record_risk_score(score: int):
    RISK_SCORE_GAUGE.set(score)

def record_block(reason: str):
    BLOCKED_COUNT.labels(reason=reason).inc()
