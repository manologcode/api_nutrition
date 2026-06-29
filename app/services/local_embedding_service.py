import numpy as np
from typing import List, Optional, Union
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)


class LocalEmbeddingService:
    """Service for generating embeddings locally using Jina embeddings model."""
    
    _instance = None
    _model = None
    
    def __init__(self, model_name: str = "jinaai/jina-embeddings-v2-base-es"):
        """
        Initialize local embedding service with Jina model.
        
        Args:
            model_name: Name of the Jina model to use (default: jinaai/jina-embeddings-v2-base-es)
        """
        self.model_name = model_name
        self._embedding_dim = None
        self.model = self._load_model()
    
    def _load_model(self) -> SentenceTransformer:
        """
        Load the Jina embeddings model.
        
        Returns:
            Loaded SentenceTransformer model
        """
        if LocalEmbeddingService._model is None:
            try:
                logger.info(f"Loading model: {self.model_name}")
                LocalEmbeddingService._model = SentenceTransformer(
                    self.model_name,
                    trust_remote_code=True,
                    cache_folder=".cache/models"
                )
                logger.info(f"Model loaded successfully. Embedding dimension: {LocalEmbeddingService._model.get_sentence_embedding_dimension()}")
            except Exception as e:
                logger.error(f"Error loading model: {e}")
                raise
        return LocalEmbeddingService._model
    
    @classmethod
    def get_instance(cls, model_name: str = "jinaai/jina-embeddings-v2-base-es") -> 'LocalEmbeddingService':
        """
        Get or create singleton instance.
        
        Args:
            model_name: Name of the model to load
            
        Returns:
            Singleton instance of LocalEmbeddingService
        """
        if cls._instance is None:
            cls._instance = cls(model_name)
        return cls._instance
    
    @property
    def embedding_dim(self) -> int:
        """Get the dimension of the embeddings."""
        if self._embedding_dim is None:
            self._embedding_dim = self.model.get_sentence_embedding_dimension()
        return self._embedding_dim
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding vector for a given text.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector, or None if error
        """
        if not text or not isinstance(text, str):
            logger.warning("Invalid text provided for embedding")
            return None
        
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def generate_embeddings_batch(self, texts: List[str]) -> Optional[List[List[float]]]:
        """
        Generate embedding vectors for multiple texts (more efficient than individual calls).
        
        Args:
            texts: List of input texts to embed
            
        Returns:
            List of embedding vectors, or None if error
        """
        if not texts or not isinstance(texts, list):
            logger.warning("Invalid texts provided for batch embedding")
            return None
        
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
            return [emb.tolist() for emb in embeddings]
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            return None
    
    def generate_embedding_numpy(self, text: str) -> Optional[np.ndarray]:
        """
        Generate embedding vector as numpy array for a given text.
        
        Args:
            text: Input text to embed
            
        Returns:
            Numpy array representing the embedding vector, or None if error
        """
        if not text or not isinstance(text, str):
            logger.warning("Invalid text provided for embedding")
            return None
        
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def similarity(self, text1: str, text2: str) -> Optional[float]:
        """
        Calculate similarity between two texts.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Cosine similarity score between -1 and 1, or None if error
        """
        try:
            embedding1 = self.model.encode(text1, convert_to_numpy=True)
            embedding2 = self.model.encode(text2, convert_to_numpy=True)
            
            # Calculate cosine similarity
            similarity_score = np.dot(embedding1, embedding2) / (
                np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
            )
            return float(similarity_score)
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return None
    
    def semantic_search(self, query: str, corpus: List[str], top_k: int = 5) -> Optional[List[dict]]:
        """
        Semantic search in a corpus of texts.
        
        Args:
            query: Query text
            corpus: List of texts to search in
            top_k: Number of top results to return
            
        Returns:
            List of dictionaries with 'text' and 'score' keys, or None if error
        """
        try:
            query_embedding = self.model.encode(query, convert_to_numpy=True)
            corpus_embeddings = self.model.encode(corpus, convert_to_numpy=True)
            
            # Calculate similarities
            similarities = np.dot(corpus_embeddings, query_embedding) / (
                np.linalg.norm(corpus_embeddings, axis=1) * np.linalg.norm(query_embedding)
            )
            
            # Get top-k results
            top_indices = np.argsort(similarities)[-top_k:][::-1]
            
            results = [
                {
                    'text': corpus[idx],
                    'score': float(similarities[idx])
                }
                for idx in top_indices
            ]
            
            return results
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return None
    
    def clear_cache(self):
        """Clear the model from memory."""
        LocalEmbeddingService._model = None
        self._embedding_dim = None
        logger.info("Model cache cleared")
