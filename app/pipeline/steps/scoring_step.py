"""ScoringStep: keyword score, embedding score, and final match score computation."""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.pipeline.keyword_scorer import KeywordScorer
from app.pipeline.scoring import compute_match_score
from app.pipeline.embedder import Embedder
from app.logger import get_logger

logger = get_logger(__name__)

_keyword_scorer = KeywordScorer()
_embedder = Embedder()


class ScoringStep:
    def compute_keyword(self, jd_text: str, resume_text: str) -> float:
        """Delegates to KeywordScorer.score()."""
        score = _keyword_scorer.score(jd_text, resume_text)
        logger.info("Keyword score: %.2f", score)
        return score

    def compute_embedding(self, jd_embeddings: list[list[float]], resume_text: str) -> float:
        """Cosine similarity between mean JD embedding and mean resume embedding, normalised to [0, 100]."""
        if not resume_text or not resume_text.strip():
            return 0.0
        try:
            resume_chunks = _embedder.chunk(resume_text)
            resume_embeddings = _embedder.embed(resume_chunks)

            if not jd_embeddings or not resume_embeddings:
                return 0.0

            jd_mean = np.mean(jd_embeddings, axis=0).reshape(1, -1)
            resume_mean = np.mean(resume_embeddings, axis=0).reshape(1, -1)

            sim = cosine_similarity(jd_mean, resume_mean)[0][0]
            score = round(float(sim) * 100, 2)
            score = max(0.0, min(100.0, score))
            logger.info("Embedding score: %.2f", score)
            return score
        except Exception as exc:
            logger.warning("Embedding score computation failed: %s", exc)
            return 0.0

    def compute_final(self, keyword_score: float, embedding_score: float, llm_score: float) -> float:
        """Delegates to compute_match_score()."""
        return compute_match_score(keyword_score, embedding_score, llm_score)
