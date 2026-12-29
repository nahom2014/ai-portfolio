import re
from dataclasses import dataclass
from pathlib import Path

from read_docs import list_documents, read_document

MAX_CHARS = 400


@dataclass
class Chunk:
    source: str   # file name
    section: str  # heading
    text: str


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Cut after 。 or a line break, and repeat the last sentence in the next part."""
    sentences = re.findall(r"[^。\n]+[。\n]?", text)
    parts = []
    current: list[str] = []
    for sentence in sentences:
        if current and len("".join(current)) + len(sentence) > max_chars:
            parts.append("".join(current).strip())
            current = [current[-1]]  # overlap
        current.append(sentence)
    if current:
        parts.append("".join(current).strip())
    return parts


def make_chunks(path: Path) -> list[Chunk]:
    chunks = []
    before_first_heading, *sections = re.split(r"^# ", read_document(path), flags=re.MULTILINE)
    if before_first_heading.strip():
        sections.insert(0, "(no heading)\n" + before_first_heading)
    for section in sections:
        heading, _, body = section.partition("\n")
        for part in split_long(body):
            chunks.append(Chunk(source=path.name, section=heading.strip(), text=part))
    return chunks


if __name__ == "__main__":
    all_chunks = [chunk for path in list_documents() for chunk in make_chunks(path)]
    for chunk in all_chunks:
        print(f"[{chunk.source} / {chunk.section}] {len(chunk.text)} chars")
    print("Total:", len(all_chunks), "chunks")

    print("\nLong text test (max 30 characters):")
    for part in split_long("予約は電話で受け付ける。受付時間は9時から18時である。ただし、祝日は除く。変更は前日まで可能である。", 30):
        print(f"  {len(part)} chars: {part}")