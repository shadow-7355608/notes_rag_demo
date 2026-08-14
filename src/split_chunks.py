"""Step 2：按 Markdown 标题切片，过长段落再按窗口切分。"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import CHUNK_OVERLAP, CHUNK_SIZE, CHUNKS_CACHE
from src.load_docs import load_documents


@dataclass
class Chunk:
    chunk_id: str
    source: str
    section: str
    text: str
    char_count: int


def split_by_sections(content: str) -> list[tuple[str, str]]:
    parts = re.split(r"\n(?=#{1,3}\s)", content.strip())
    sections: list[tuple[str, str]] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        first_line = part.splitlines()[0]
        section = re.sub(r"^#+\s*", "", first_line).strip() if first_line.startswith("#") else "正文"
        sections.append((section, part))
    return sections


def window_split(text: str, chunk_size: int, overlap: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text]
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def build_chunks() -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in load_documents():
        for section, section_text in split_by_sections(doc.content):
            for idx, piece in enumerate(window_split(section_text, CHUNK_SIZE, CHUNK_OVERLAP), start=1):
                chunk_id = f"{doc.source}::{section}::{idx}"
                chunks.append(
                    Chunk(
                        chunk_id=chunk_id,
                        source=doc.source,
                        section=section,
                        text=piece.strip(),
                        char_count=len(piece.strip()),
                    )
                )
    return chunks


def save_chunks(chunks: list[Chunk], output_path: Path = CHUNKS_CACHE) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(item) for item in chunks]
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_chunks(cache_path: Path = CHUNKS_CACHE) -> list[Chunk]:
    payload = json.loads(cache_path.read_text(encoding="utf-8"))
    return [Chunk(**item) for item in payload]


def main() -> None:
    chunks = build_chunks()
    save_chunks(chunks)
    by_source: dict[str, int] = {}
    for item in chunks:
        by_source[item.source] = by_source.get(item.source, 0) + 1

    print(f"切片总数: {len(chunks)}")
    print(f"缓存文件: {CHUNKS_CACHE}\n")
    for source, count in sorted(by_source.items()):
        print(f"- {source}: {count} 段")
    print("\n示例切片:")
    for item in chunks[:3]:
        preview = item.text.replace("\n", " ")[:100]
        print(f"[{item.source} / {item.section}] {preview}...")
    print("\nStep 2 通过")


if __name__ == "__main__":
    main()
