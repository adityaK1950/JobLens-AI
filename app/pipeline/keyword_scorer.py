from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KeywordScorer:
    def score(self, jd_text: str, resume_text: str) -> float:
        """TF-IDF cosine similarity normalised to [0, 100]."""
        if not resume_text or not resume_text.strip():
            return 0.0
        vectorizer = TfidfVectorizer(stop_words="english")
        try:
            matrix = vectorizer.fit_transform([jd_text, resume_text])
            sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
            return round(float(sim) * 100, 2)
        except Exception:
            return 0.0
