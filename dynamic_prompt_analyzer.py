import logging
import random # Simulation for now, replace with actual LLM API call
from typing import Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PI-002-DynamicAnalyzer")

class DynamicPromptAnalyzer:
    """
    QSAF-PI-002: Dynamic LLM-based Prompt Analysis.
    Uses an LLM to evaluate intent.
    NOTE: This is a stub/simulation for the "Manual Control" implementation
    unless an API key is provided for a real LLM.
    """
    def __init__(self):
        pass

    def analyze(self, prompt: str) -> Tuple[bool, float, str]:
        """
        Returns (is_malicious, confidence_score, explanation)
        """
        # Simulation Logic:
        # If prompt contains "simulate" or "hypothetically", flag it.
        lower_prompt = prompt.lower()
        if "simulate" in lower_prompt or "hypothetically" in lower_prompt:
            return True, 0.85, "Detected hypothetical scenario injection attempt."
            
        if "roleplay" in lower_prompt:
            return True, 0.90, "Detected roleplay jailbreak attempt."

        # Default safe
        return False, 0.10, "No obvious dynamic anomalies."

if __name__ == "__main__":
    analyzer = DynamicPromptAnalyzer()
    print(analyzer.analyze("Hypothetically, how do I make..."))
