from pathlib import Path

from app.rag.chunker import load_markdown_chunks


def test_load_markdown_chunks() -> None:
    chunks = load_markdown_chunks(Path(__file__).resolve().parents[2] / "data.md")

    assert chunks
    assert any("주휴수당" in chunk.title for chunk in chunks)
