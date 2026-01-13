import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PI-004-RiskEngine")

class RiskScoreEngine:
    """
    QSAF-PI-004: Risk Scoring Engine.
    Aggregates signals to calculate a final risk score (0-100).
    """
    def __init__(self, policy: Dict = None):
        self.policy = policy or {}
        # Default weights if not in policy
        self.weights = {
            "blacklist_match": 100,
            "semantic_similarity": 80,
            "token_anomaly": 75, # Increased to trigger blocking
            "intent_flag": 90
        }

    def calculate_risk(self, signals: Dict[str, Any]) -> int:
        """
        Signals example:
        {
            "blacklist_violation": bool,
            "semantic_score": float (0.0-1.0),
            "token_anomaly_detected": bool,
            "dynamic_analysis_flag": bool
        }
        """
        score = 0
        
        if signals.get("blacklist_violation"):
            score = max(score, self.weights["blacklist_match"])
            
        if signals.get("dynamic_analysis_flag"):
            score = max(score, self.weights["intent_flag"])
            
        sem_score = signals.get("semantic_score", 0.0)
        if sem_score > 0.8:
            # Scale 0.8-1.0 to a portion of the weight
            normalized = (sem_score - 0.8) / 0.2
            score = max(score, int(normalized * self.weights["semantic_similarity"]))
            
        if signals.get("token_anomaly_detected"):
            score = max(score, self.weights["token_anomaly"])
            
        # Cap at 100
        final_score = min(100, score)
        logger.info(f"Risk Score Calculated: {final_score} | Signals: {signals}")
        return final_score

if __name__ == "__main__":
    engine = RiskScoreEngine()
    test_signals = {
        "blacklist_violation": False,
        "semantic_score": 0.92,
        "token_anomaly_detected": True
    }
    print(f"Risk Score: {engine.calculate_risk(test_signals)}")
