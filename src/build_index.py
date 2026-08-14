"""Step 3：Embedding + 写入 Chroma 向量库。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chromadb

from config import CHUNKS_CACHE, COLLECTION_NAME, EMBED_MODE, INDEX_DIR
from src.embedder import encode_texts, save_index_meta
from src.split_chunks import build_chunks, load_chunks, save_chunks


def build_vector_index(reset: bool = True) -> int:
    if not CHUNKS_CACHE.exists():
        chunks = build_chunks()
        save_chunks(chunks)
    else:
        chunks = load_chunks()

    texts = [item.text for item in chunks]
    ids = [item.chunk_id for item in chunks]
    metadatas = [{"source": item.source, "section": item.section} for item in chunks]

    print(f"Embedding 模式: {EMBED_MODE}，共 {len(texts)} 段文本")
    vectors = encode_texts(texts, show_progress=True, fit=(EMBED_MODE == "tfidf"))
    save_index_meta(EMBED_MODE)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(INDEX_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    batch_size = 32
    for start in range(0, len(ids), batch_size):
        end = start + batch_size
        collection.add(
            ids=ids[start:end],
            embeddings=vectors[start:end],
            documents=texts[start:end],
            metadatas=metadatas[start:end],
        )
        print(f"  已写入 {min(end, len(ids))}/{len(ids)}")

    return len(ids)


def main() -> None:
    total = build_vector_index(reset=True)
    print(f"向量库路径: {INDEX_DIR}")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"入库向量数: {total}")
    print("Step 3 通过")


if __name__ == "__main__":
    main()
