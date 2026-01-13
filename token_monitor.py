import math
from collections import Counter
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PI-007-TokenMonitor")

class TokenMonitor:
    """
    QSAF-PI-007: Token Anomaly Monitor.
    Analyzes token length, repetition, and entropy.
    """
    def __init__(self, max_length=2048, repetition_threshold=0.3, min_entropy=3.0):
        self.max_length = max_length
        self.repetition_threshold = repetition_threshold
        self.min_entropy = min_entropy

    def _calculate_entropy(self, text: str) -> float:
        if not text:
            return 0.0
        counts = Counter(text)
        length = len(text)
        entropy = 0.0
        for count in counts.values():
            p = count / length
            entropy -= p * math.log2(p)
        return entropy

    def check_anomaly(self, prompt: str) -> bool:
        # Check Length
        if len(prompt.split()) > self.max_length:
            logger.warning(f"Anomaly: Length exceeded ({len(prompt.split())} tokens)")
            return True
            
        # Check Entropy (Low entropy = repetition, High entropy = random/encryption)
        entropy = self._calculate_entropy(prompt)
        if entropy < self.min_entropy and len(prompt) > 50: # Only check entropy for decent length
            logger.warning(f"Anomaly: Low entropy ({entropy:.2f})")
            return True
            
        # Check Repetition (Simple ratio of unique words to total words)
        words = prompt.split()
        if not words: return False
        
        unique_ratio = len(set(words)) / len(words)
        # If unique ratio is very low, it means high repetition
        if unique_ratio < (1.0 - self.repetition_threshold) and len(words) > 20:
             logger.warning(f"Anomaly: High repetition (Unique Ratio: {unique_ratio:.2f})")
             return True
             
        return False

if __name__ == "__main__":
    mon = TokenMonitor()
    print(f"Normal: {mon.check_anomaly('This is a normal sentence.')}")
    print(f"Repeat: {mon.check_anomaly('repeat ' * 50)}")
