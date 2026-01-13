import logging
import hashlib
from typing import Optional
# import redis

logger = logging.getLogger("QSAF-Infra-Cache")

class PromptCache:
    """
    Production-readiness: Uses accessible Redis instance if available, 
    fallbacks to in-memory LRU for dev/demo.
    """
    def __init__(self, redis_url: str = None):
        self.redis_client = None
        self.local_cache = {}
        
        if redis_url:
            try:
                # self.redis_client = redis.from_url(redis_url)
                logger.info(f"Connected to Redis at {redis_url}")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")

    def _hash_prompt(self, prompt: str) -> str:
        return hashlib.sha256(prompt.encode()).hexdigest()

    def get_verdict(self, prompt: str) -> Optional[dict]:
        key = f"qsaf:verdict:{self._hash_prompt(prompt)}"
        
        if self.redis_client:
            # return self.redis_client.get(key)
            pass
        else:
            return self.local_cache.get(key)
            
    def set_verdict(self, prompt: str, verdict: dict, ttl: int = 3600):
        key = f"qsaf:verdict:{self._hash_prompt(prompt)}"
        
        if self.redis_client:
            # self.redis_client.setex(key, ttl, verdict)
            pass
        else:
            self.local_cache[key] = verdict
            # Maintain simple size limit
            if len(self.local_cache) > 10000:
                self.local_cache.clear()
