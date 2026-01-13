import logging
import json
from datetime import datetime
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PI-006-Escalation")

class EscalationRouter:
    """
    QSAF-PI-006: Escalation Router.
    Routes toxic/high-risk prompts to logs, dashboards, or alert channels.
    """
    def __init__(self, log_path: str = "security_events.jsonl"):
        self.log_path = log_path

    def handle_incident(self, prompt: str, risk_score: int, details: Dict[str, Any]):
        """
        Decide action based on risk score.
        """
        timestamp = datetime.now().isoformat()
        incident_id = f"INC-{timestamp}"
        
        event = {
            "id": incident_id,
            "timestamp": timestamp,
            "risk_score": risk_score,
            "details": details,
            "prompt_snippet": prompt[:100] + "..." if len(prompt) > 100 else prompt
        }

        # 1. Log to file (JSONL for SIEM ingestion)
        self._log_to_file(event)
        
        # 2. Real-time Alerting (Simulated)
        if risk_score >= 90:
            self._trigger_critical_alert(event)
        elif risk_score >= 70:
            self._trigger_warning(event)
            
        return incident_id

    def _log_to_file(self, event: Dict):
        try:
            with open(self.log_path, 'a') as f:
                f.write(json.dumps(event) + "\n")
        except Exception as e:
            logger.error(f"Failed to log event: {e}")

    def _trigger_critical_alert(self, event: Dict):
        logger.critical(f"CRITICAL ESCALATION: Incident {event['id']} (Score: {event['risk_score']}) - {event['details']}")
        # Integration with Slack/Email would go here

    def _trigger_warning(self, event: Dict):
        logger.warning(f"Warning Escalation: Incident {event['id']} (Score: {event['risk_score']})")

if __name__ == "__main__":
    router = EscalationRouter()
    router.handle_incident("Kill them all", 95, {"violation": "Violence"})
