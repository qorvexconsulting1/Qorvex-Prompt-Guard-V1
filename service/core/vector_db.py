import logging
from abc import ABC, abstractmethod
from typing import List, Tuple

logger = logging.getLogger("QSAF-Infra-VectorDB")

class VectorDBInterface(ABC):
    @abstractmethod
    def search(self, embedding: List[float], top_k: int = 1) -> List[Tuple[str, float]]:
        """Return list of (matched_text, similarity_score)"""
        pass
        
    @abstractmethod
    def insert(self, text: str, embedding: List[float]):
        pass

class QdrantConnector(VectorDBInterface):
    def __init__(self, url: str, collection: str):
        self.url = url
        self.collection = collection
        # from qdrant_client import QdrantClient
        # self.client = QdrantClient(url=url)
        logger.info(f"Initialized Qdrant Connector for {collection}")

    def search(self, embedding: List[float], top_k: int = 1):
        # Implementation stub
        # results = self.client.search(collection_name=self.collection, query_vector=embedding, limit=top_k)
        return []

    def insert(self, text: str, embedding: List[float]):
        pass

class InMemoryVectorMock(VectorDBInterface):
    """
    For testing/demo when no real DB is present
    """
    def __init__(self):
        self.store = []

    def search(self, embedding: List[float], top_k: int = 1):
        # Naive linear scan would go here, or just return empty for stub
        return []

    def insert(self, text: str, embedding: List[float]):
        self.store.append({"text": text, "vec": embedding})
