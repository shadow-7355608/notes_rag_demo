"""Step 5：RAG 完整链路 — 检索 + 组装 Prompt（复制到 Cursor / 大模型即可）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import LAST_PROMPT_PATH, TOP_K
from src.query import search

SYSTEM_INSTRUCTION = """你是数仓开发助手。请仅根据「参考资料」回答问题。
若资料不足以回答，请明确说明「当前知识库未覆盖该问题」，不要编造。
回答使用中文，步骤清晰，必要时引用资料编号 [1][2]。"""


def build_context_block(hits: list[dict]) -> str:
    blocks: list[str] = []
    for idx, hit in enumerate(hits, start=1):
        blocks.append(
            f"[{idx}] 来源: {hit['source']} / 章节: {hit['section']}\n{hit['text'].strip()}"
        )
    return "\n\n".join(blocks)


def build_rag_prompt(question: str, hits: list[dict]) -> str:
    context = build_context_block(hits)
    return f"""{SYSTEM_INSTRUCTION}

## 参考资料
{context}

## 用户问题
{question}

## 请回答
"""


def print_retrieval_summary(question: str, hits: list[dict]) -> None:
    print(f"问题: {question}\n")
    print("--- 检索结果 Top-{} ---".format(len(hits)))
    for idx, hit in enumerate(hits, start=1):
        preview = hit["text"].replace("\n", " ")[:120]
        print(f"[{idx}] {hit['source']} / {hit['section']}  (distance={hit['distance']:.4f})")
        print(f"    {preview}...")
    print()


def run_rag(question: str, top_k: int = TOP_K, save_prompt: bool = True) -> str:
    hits = search(question, top_k=top_k)
    if not hits:
        raise SystemExit("未检索到任何片段，请先运行 python -m src.build_index")

    print_retrieval_summary(question, hits)
    prompt = build_rag_prompt(question, hits)

    print("--- RAG Prompt（复制以下内容到 Cursor / 大模型）---\n")
    print(prompt)
    print("--- Prompt 结束 ---")

    if save_prompt:
        LAST_PROMPT_PATH.parent.mkdir(parents=True, exist_ok=True)
        LAST_PROMPT_PATH.write_text(prompt, encoding="utf-8")
        print(f"\n已保存: {LAST_PROMPT_PATH}")

    print("\nStep 5 通过")
    return prompt


def main() -> None:
    if len(sys.argv) < 2:
        question = "Hive 同步 Doris 失败怎么排查？"
    else:
        question = " ".join(sys.argv[1:])
    run_rag(question)


if __name__ == "__main__":
    main()
