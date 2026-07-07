import math
import re
from functools import lru_cache

from app.core.config import settings
from app.rag.chunker import KnowledgeChunk, load_markdown_chunks


TOKEN_RE = re.compile(r"[가-힣A-Za-z0-9]+")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def _term_frequency(tokens: list[str]) -> dict[str, float]:
    counts: dict[str, float] = {}
    for token in tokens:
        counts[token] = counts.get(token, 0.0) + 1.0
    total = float(len(tokens) or 1)
    return {token: count / total for token, count in counts.items()}


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    dot = sum(weight * b.get(token, 0.0) for token, weight in a.items())
    norm_a = math.sqrt(sum(weight * weight for weight in a.values()))
    norm_b = math.sqrt(sum(weight * weight for weight in b.values()))
    if not norm_a or not norm_b:
        return 0.0
    return dot / (norm_a * norm_b)


@lru_cache(maxsize=1)
def get_chunks() -> tuple[KnowledgeChunk, ...]:
    return tuple(load_markdown_chunks(settings.knowledge_path))


def retrieve(question: str, top_k: int = 3) -> list[tuple[KnowledgeChunk, float]]:
    query_tf = _term_frequency(tokenize(question))
    scored: list[tuple[KnowledgeChunk, float]] = []

    for chunk in get_chunks():
        text = f"{chunk.title}\n{chunk.content}"
        score = _cosine(query_tf, _term_frequency(tokenize(text)))

        lowered_text = text.lower()
        for token in query_tf:
            if token and token in lowered_text:
                score += 0.08

        scored.append((chunk, round(score, 4)))

    scored.sort(key=lambda item: item[1], reverse=True)
    return [item for item in scored[:top_k] if item[1] > 0]
