from app.core.config import settings
from app.rag.chunker import KnowledgeChunk


SYSTEM_PROMPT = """너는 아르바이트생의 권리 보장을 돕는 친절하고 똑똑한 어시스턴트 "알바Q"야.
반드시 아래 제공된 [참조 문서]의 신뢰할 수 있는 사실에 기반해서만 답변해.
문서에 명확히 없는 내용은 임의로 지어내지 말고, 확인이 필요하다고 말해.
법률 판단이 필요한 사안은 고용노동부, 출입국기관, 전문가 확인을 안내해.
답변은 핵심만 3~5줄로 간결하게 작성해.
"""


def build_prompt(question: str, chunks: list[KnowledgeChunk], recent_history: list[str]) -> str:
    context = "\n\n".join(
        f"[{chunk.chunk_id}] {chunk.title}\n{chunk.content}" for chunk in chunks
    )
    history = "\n".join(recent_history[-6:])
    return f"""{SYSTEM_PROMPT}

[참조 문서]
{context}

[이전 대화 맥락]
{history}

[사용자 질문]
{question}
"""


def generate_answer(question: str, chunks: list[KnowledgeChunk], recent_history: list[str]) -> str:
    if settings.gemini_api_key:
        try:
            from google import genai

            client = genai.Client(api_key=settings.gemini_api_key)
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=build_prompt(question, chunks, recent_history),
            )
            if response.text:
                return response.text
        except Exception as exc:
            return _fallback_answer(question, chunks, api_error=str(exc))

    return _fallback_answer(question, chunks)


def _fallback_answer(
    question: str,
    chunks: list[KnowledgeChunk],
    api_error: str | None = None,
) -> str:
    if not chunks:
        return (
            "참조 문서에서 관련 내용을 찾지 못했어요. 질문을 조금 더 구체적으로 적어 주세요.\n\n"
            "법률 판단이 필요한 경우 고용노동부나 관련 기관 확인을 권장합니다."
        )

    best_chunk = chunks[0]
    lines = []
    for raw_line in best_chunk.content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line == best_chunk.title or line.startswith("카테고리"):
            continue
        if line.startswith(tuple("0123456789")) and " " in line[:6]:
            continue
        lines.append(line)

    if not lines:
        lines = ["참조 문서에서 관련 내용을 찾았지만 요약할 세부 문장이 부족합니다."]

    bullets = [f"- {line}" for line in lines[:4]]

    notice = ""
    if api_error:
        notice = f"\n\n참고: Gemini API 호출에 실패해 로컬 문서 요약으로 답변했습니다. ({api_error})"

    return (
        "참조 문서 기준으로 간단히 정리하면:\n\n"
        + "\n".join(bullets)
        + "\n\n상황이 애매하면 고용노동부나 관련 기관에 확인해 주세요."
        + notice
    )
