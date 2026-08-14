"""Step 1：加载 data/docs 下全部 Markdown 文档。"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import DOC_CATALOG, DOCS_DIR


@dataclass
class Document:
    source: str
    title: str
    summary: str
    content: str
    char_count: int


def extract_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#"):
            return re.sub(r"^#+\s*", "", line).strip() or fallback
    return fallback


def load_documents(docs_dir: Path = DOCS_DIR) -> list[Document]:
    documents: list[Document] = []
    for path in sorted(docs_dir.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        source = path.name
        documents.append(
            Document(
                source=source,
                title=extract_title(content, path.stem),
                summary=DOC_CATALOG.get(source, ""),
                content=content,
                char_count=len(content),
            )
        )
    return documents


def main() -> None:
    docs = load_documents()
    if not docs:
        raise SystemExit(f"未找到文档，请先放入: {DOCS_DIR}")

    print(f"文档目录: {DOCS_DIR}")
    print(f"共加载 {len(docs)} 篇文档\n")
    total_chars = 0
    for idx, doc in enumerate(docs, start=1):
        total_chars += doc.char_count
        print(f"{idx}. {doc.source}")
        print(f"   标题: {doc.title}")
        print(f"   主题: {doc.summary}")
        print(f"   字数: {doc.char_count}")
        preview = doc.content.replace("\n", " ")[:80]
        print(f"   预览: {preview}...")
        print()
    print(f"合计字数: {total_chars}")
    print("Step 1 通过")


if __name__ == "__main__":
    main()
