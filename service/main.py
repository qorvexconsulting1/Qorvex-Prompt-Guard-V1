from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import logging
import os
import sys

# Ensure core modules are found
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from schemas import PromptRequest, ValidationResponse
from core.service_orchestrator import MultiStageValidatorService
from utils.logger import setup_logger
from observability import metrics_middleware, record_risk_score, record_block
from prometheus_client import make_asgi_app

logger = setup_logger("QSAF-API")

app = FastAPI(
    title="QSAF Prompt Guard™ API",
    description="Enterprise API for QSAF Domain 1: Prompt Injection Protection",
    version="1.0.0"
)

# Prometheus Metrics Endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Middleware
app.middleware("http")(metrics_middleware)

# Rate Limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Initialize Service (Singleton)
service = None

@app.on_event("startup")
def startup_event():
    global service
    logger.info("Initializing QSAF Validation Engines...")
    config_dir = os.path.dirname(os.path.abspath(__file__))
    service = MultiStageValidatorService(config_dir=config_dir)
    logger.info("QSAF Engines Ready.")

from auth import get_api_key
from fastapi import Depends

@app.post("/v1/guard/validate", response_model=ValidationResponse, dependencies=[Depends(get_api_key)])
@limiter.limit("50/second")
async def validate_prompt(request: Request, prompt_req: PromptRequest):
    """
    Validates a prompt against all enabled QSAF controls (PI-001 to PI-008).
    Returns blocking status, risk score, and sanitization results.
    """
    if not service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    try:
        result = service.process_prompt(prompt_req.prompt)
        
        return ValidationResponse(
            is_blocked=result["blocked"],
            risk_score=result["risk_score"],
            sanitized_prompt=result["sanitized_prompt"],
            incident_id=result["incident_id"],
            logs=result["logs"]
        )
    except Exception as e:
        logging.error(f"Error processing prompt: {e}")
        raise HTTPException(status_code=500, detail="Internal processing error")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "QSAF-Domain1"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
