def compute_match_score(keyword_score: float, embedding_score: float, llm_score: float) -> float:
    return round(0.4 * keyword_score + 0.3 * embedding_score + 0.3 * llm_score, 1)


def get_match_label(score: float) -> str:
    if score >= 80:
        return "Excellent Match 🔥"
    elif score >= 65:
        return "Good Match ✅"
    elif score >= 50:
        return "Fair Match ⚠️"
    else:
        return "Needs Work 📚"
