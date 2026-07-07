import re
from dataclasses import dataclass
from pathlib import Path


HEADING_RE = re.compile(r"^(카테고리\s+\d+:.+|\d+\.\d+\s+.+)$")


@dataclass(frozen=True)
class KnowledgeChunk:
    chunk_id: str
    title: str
    content: str


def load_markdown_chunks(path: Path) -> list[KnowledgeChunk]:
    if not path.exists():
        raise FileNotFoundError(f"Knowledge file not found: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    chunks: list[KnowledgeChunk] = []
    current_title = "개요"
    current_lines: list[str] = []
    current_category = ""

    def flush() -> None:
        if not current_lines:
            return
        content = "\n".join(line for line in current_lines if line.strip()).strip()
        if not content or content == current_title or content == current_category:
            return
        chunk_no = len(chunks) + 1
        title = f"{current_category} - {current_title}" if current_category else current_title
        chunks.append(
            KnowledgeChunk(
                chunk_id=f"chunk-{chunk_no:03d}",
                title=title,
                content=content,
            )
        )

    for line in lines:
        stripped = line.strip()
        if not stripped:
            current_lines.append(line)
            continue

        if HEADING_RE.match(stripped):
            if stripped.startswith("카테고리"):
                flush()
                current_category = stripped
                current_title = stripped
                current_lines = []
            else:
                flush()
                current_title = stripped
                current_lines = [stripped]
            continue

        current_lines.append(line)

    flush()
    return chunks
