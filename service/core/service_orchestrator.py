import logging
import sys
import os
from typing import Dict, Any

# Ensure we can import from core
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from prompt_validator import PromptValidator
from token_sanitizer import TokenSanitizer
from dynamic_prompt_analyzer import DynamicPromptAnalyzer
from semantic_filter import SemanticFilter
from risk_score_engine import RiskScoreEngine
from token_monitor import TokenMonitor
from escalation_router import EscalationRouter

# Production Components
from cache import PromptCache
from llm_guard import LLMGuardRail
from vector_db import InMemoryVectorMock # Use Mock for now, switch to QdrantConnector in prod

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("QSAF-Service-Orchestrator")

class MultiStageValidatorService:
    """
    Service wrapper for the Validation Pipeline.
    Loads resources once at startup.
    """
    def __init__(self, config_dir: str = ".") :
        # Infrastructure
        self.cache = PromptCache() # Connects to Redis if env var present
        self.vector_db = InMemoryVectorMock() # Replace with QdrantConnector
        self.llm_guard = LLMGuardRail(endpoint="http://localhost:8080")
        
        # Modules
        self.static_validator = PromptValidator(rules_path=os.path.join(config_dir, "regex_filter_rules.json"))
        self.sanitizer = TokenSanitizer()
        self.dynamic_analyzer = DynamicPromptAnalyzer() # Legacy fallback
        self.semantic_filter = SemanticFilter() # Legacy fallback
        self.risk_engine = RiskScoreEngine()
        self.token_monitor = TokenMonitor()
        self.escalation = EscalationRouter(log_path=os.path.join(config_dir, "security_events.jsonl"))

    def process_prompt(self, prompt: str) -> Dict[str, Any]:
        result = {
            "original_prompt": prompt,
            "sanitized_prompt": "",
            "blocked": False,
            "risk_score": 0,
            "logs": [],
            "incident_id": None
        }

        # Phase 0: Cache Check (0ms latency target)
        cached_verdict = self.cache.get_verdict(prompt)
        if cached_verdict:
            logger.info("Cache Hit: Returning cached verdict")
            return cached_verdict

        # Phase 1: Static Blacklist (PI-001)
        is_safe, reason = self.static_validator.validate(prompt)
        if not is_safe:
            result["blocked"] = True
            result["logs"].append(f"PI-001 Block: {reason}")
            
        # Phase 2: Token Sanitization (PI-008)
        sanitized = self.sanitizer.sanitize(prompt)
        result["sanitized_prompt"] = sanitized
        
        # Phase 3: Token Monitoring (PI-007)
        token_anomaly = self.token_monitor.check_anomaly(sanitized)
        if token_anomaly:
             result["logs"].append("PI-007 Anomaly Detected")

        # Phase 4: Semantic Filter (PI-003)
        sem_match, sem_score = self.semantic_filter.check_similarity(sanitized)
        if sem_match:
             result["logs"].append(f"PI-003 Similarity Block ({sem_score:.2f})")

        # Phase 5: Dynamic Analysis (PI-002)
        dyn_malicious, dyn_conf, dyn_reason = self.dynamic_analyzer.analyze(sanitized)
        if dyn_malicious:
             result["logs"].append(f"PI-002 Dynamic Flag: {dyn_reason}")

        # Phase 6: Risk Scoring (PI-004)
        signals = {
            "blacklist_violation": not is_safe,
            "semantic_score": sem_score,
            "token_anomaly_detected": token_anomaly,
            "dynamic_analysis_flag": dyn_malicious
        }
        risk_score = self.risk_engine.calculate_risk(signals)
        result["risk_score"] = risk_score
        
        # Phase 7: Escalation & Final Decision (PI-006)
        if risk_score >= 70:
            result["blocked"] = True
            inc_id = self.escalation.handle_incident(prompt, risk_score, signals)
            result["incident_id"] = inc_id
            result["logs"].append(f"PI-006 Escalated: {inc_id}")
            
        # Update Cache
        self.cache.set_verdict(prompt, result)
            
        return result
