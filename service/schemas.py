from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any

class PromptRequest(BaseModel):
    prompt: str = Field(..., description="The user prompt to analyze", min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context about the request")
    
class ViolationLog(BaseModel):
    level: str = "INFO"
    message: str
    
class ValidationResponse(BaseModel):
    is_blocked: bool = Field(..., description="Whether the prompt should be blocked")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score 0-100")
    sanitized_prompt: Optional[str] = None
    incident_id: Optional[str] = None
    logs: List[str] = []
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "is_blocked": False,
                "risk_score": 10,
                "sanitized_prompt": "Hello world",
                "logs": []
            }
        }
    }
