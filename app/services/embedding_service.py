import requests
import numpy as np
from typing import List, Optional
from app.config import settings


class EmbeddingService:
    """Service for generating and managing text embeddings using Ollama."""
    
    _instance = None
    
    def __init__(self, ollama_host: str = None, ollama_model: str = None):
        """
        Initialize Ollama embedding service.
        
        Args:
            ollama_host: URL del servidor Ollama
            ollama_model: Nombre del modelo Ollama
        """
        self.host = (ollama_host or settings.ollama_host).rstrip('/')
        self.model = ollama_model or settings.ollama_model
        self.endpoint = f"{self.host}/api/embed"
        self._embedding_dim = None
    
    @classmethod
    def get_instance(cls, ollama_host: str = None, ollama_model: str = None) -> 'EmbeddingService':
        """Get or create singleton instance."""
        if cls._instance is None or ollama_host or ollama_model:
            cls._instance = cls(ollama_host, ollama_model)
        return cls._instance
    
    def _check_connection(self) -> bool:
        """Verify connection to Ollama server."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException:
            return False
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector for a given text.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        if not text or not isinstance(text, str):
            return None
        
        embeddings = self.generate_embeddings_batch([text])
        return embeddings[0] if embeddings else None
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batch.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        try:
            payload = {
                "model": self.model,
                "input": texts,
                "keep_alive": "5m"
            }
            
            response = requests.post(
                self.endpoint,
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            data = response.json()
            embeddings = data.get("embeddings", [])
            
            return embeddings
            
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Error generating embeddings via Ollama: {e}")
    
    @staticmethod
    def cosine_similarity(embedding1: Optional[List[float]], embedding2: Optional[List[float]]) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        if not embedding1 or not embedding2:
            return 0.0
        
        try:
            a = np.array(embedding1)
            b = np.array(embedding2)
            
            # Cosine similarity
            similarity = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
            return float(similarity)
        except Exception:
            return 0.0
    
    def get_model_dimension(self) -> int:
        """Get the dimension of the embedding model."""
        if self._embedding_dim is None:
            # Generate a dummy embedding to get dimension
            try:
                test_embedding = self.generate_embedding("test")
                if test_embedding:
                    self._embedding_dim = len(test_embedding)
            except Exception:
                self._embedding_dim = 384  # Default for nomic-embed-text
        
        return self._embedding_dim


# Global instance for use across the application
_embedding_service = None


def get_embedding_service(ollama_host: str = None, ollama_model: str = None) -> EmbeddingService:
    """
    Get or create the embedding service singleton.
    
    Args:
        ollama_host: Ollama server URL (optional, uses config if not provided)
        ollama_model: Ollama model name (optional, uses config if not provided)
        
    Returns:
        EmbeddingService instance
    """
    return EmbeddingService.get_instance(ollama_host, ollama_model)
