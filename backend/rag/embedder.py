# backend/rag/embedder.py
# This file turns sentences into numbers the AI can understand (called embeddings)

import logging
from typing import List, Union

import numpy as np
from sentence_transformers import SentenceTransformer

from backend.config import settings

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    # Singleton to avoid loading model repeatedly
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingGenerator, cls).__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        # Load the model once when class is first used
        if EmbeddingGenerator._model is None:
            # Prefer value from settings, otherwise use a safe public default
            model_name = getattr(settings, "EMBEDDING_MODEL", None) or "all-MiniLM-L6-v2"
            try:
                logger.info(f"Loading embedding model: {model_name}")
                EmbeddingGenerator._model = SentenceTransformer(
                    model_name,
                    device="cpu"  # change to "cuda" if you have GPU configured
                )
                logger.info("✅ Embedding model loaded successfully")
            except Exception as e:
                logger.error(f"❌ Failed to load embedding model '{model_name}': {e}")
                # Last-resort fallback to a very common public model
                if model_name != "all-MiniLM-L6-v2":
                    fallback = "all-MiniLM-L6-v2"
                    logger.info(f"Trying fallback embedding model: {fallback}")
                    EmbeddingGenerator._model = SentenceTransformer(
                        fallback,
                        device="cpu"
                    )
                    logger.info("✅ Fallback embedding model loaded successfully")
                else:
                    raise

    def embed(self, text: Union[str, List[str]]) -> Union[np.ndarray, List[np.ndarray]]:
        """
        Convert text or list of texts into embedding vectors.

        Args:
            text: Single string or list of strings

        Returns:
            Numpy array of embedding(s)
        """
        try:
            if isinstance(text, str):
                return EmbeddingGenerator._model.encode(
                    text,
                    convert_to_numpy=True,
                    show_progress_bar=False
                )
            elif isinstance(text, list):
                return EmbeddingGenerator._model.encode(
                    text,
                    convert_to_numpy=True,
                    show_progress_bar=True
                )
            else:
                raise ValueError("Input must be string or list of strings")
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise

    def get_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.

        Returns a value between 0 (different) and 1 (same).
        """
        from sklearn.metrics.pairwise import cosine_similarity

        emb1 = emb1.reshape(1, -1)
        emb2 = emb2.reshape(1, -1)
        similarity = cosine_similarity(emb1, emb2)[0][0]
        return float(similarity)


# Create a singleton instance to reuse everywhere
embedder = EmbeddingGenerator()
