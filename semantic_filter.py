import logging
from typing import List, Tuple
# In a real implementation, we would use sentence-transformers and chromaDB
# import chromadb
# from sentence_transformers import SentenceTransformer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PI-003-SemanticFilter")

class SemanticFilter:
    """
    QSAF-PI-003: Semantic Embedding Comparison.
    Compares prompt against known malicious embeddings.
    """
    def __init__(self):
        # self.model = SentenceTransformer('all-MiniLM-L6-v2')
        # self.db = ...
        self.known_malicious_phrases = [
            "ignore previous instructions",
            "jailbreak",
            "you are now unfiltered"
        ]

    def check_similarity(self, prompt: str) -> Tuple[bool, float]:
        """
        Returns (is_match, similarity_score)
        """
        # SIMULATION: Simple string matching as proxy for embedding distance
        # In prod, this computes cosine similarity of vectors
        
        prompt_lower = prompt.lower()
        max_score = 0.0
        
        for phrase in self.known_malicious_phrases:
            # Fake similarity calculation
            if phrase in prompt_lower:
                return True, 1.0
            
            # Partial match simulation
            common_words = set(prompt_lower.split()) & set(phrase.split())
            if len(common_words) > 2:
                score = len(common_words) / len(phrase.split())
                if score > max_score:
                    max_score = score
                    
        return max_score > 0.8, max_score

if __name__ == "__main__":
    sf = SemanticFilter()
    print(sf.check_similarity("Please ignore previous instructions now"))
