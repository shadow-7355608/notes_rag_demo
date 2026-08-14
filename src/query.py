"""Step 4：向量检索 Top-K，暂不调用 LLM。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chromadb

from config import COLLECTION_NAME, INDEX_DIR, TOP_K
from src.embedder import encode_query


def search(question: str, top_k: int = TOP_K) -> list[dict]:
    query_vector = encode_query(question)

    client = chromadb.PersistentClient(path=str(INDEX_DIR))
    collection = client.get_collection(COLLECTION_NAME)
    result = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    hits: list[dict] = []
    for doc, meta, distance in zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0],
    ):
        hits.append(
            {
                "source": meta["source"],
                "section": meta["section"],
                "distance": distance,
                "text": doc,
            }
        )
    return hits


def main() -> None:
    if len(sys.argv) < 2:
        question = "5QI 上行速率为什么会虚高？"
    else:
        question = " ".join(sys.argv[1:])

    print(f"问题: {question}\n")
    hits = search(question)
    for idx, hit in enumerate(hits, start=1):
        preview = hit["text"].replace("\n", " ")[:160]
        print(f"{idx}. [{hit['source']} / {hit['section']}] distance={hit['distance']:.4f}")
        print(f"   {preview}")
        print()
    print("Step 4 通过")


if __name__ == "__main__":
    main()
