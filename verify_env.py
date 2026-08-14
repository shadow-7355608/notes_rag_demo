"""Step 0：验证 Python 环境与核心依赖是否可用。"""

import sys


def main() -> None:
    print(f"Python: {sys.version.split()[0]}")
    if sys.version_info < (3, 10):
        raise SystemExit("需要 Python 3.10 及以上")

    import chromadb  # noqa: F401
    import sentence_transformers  # noqa: F401

    print(f"chromadb: {chromadb.__version__}")
    print(f"sentence-transformers: {sentence_transformers.__version__}")

    from config import BASE_DIR, DOCS_DIR, INDEX_DIR, EMBED_MODEL

    print(f"项目目录: {BASE_DIR}")
    print(f"文档目录: {DOCS_DIR} (exists={DOCS_DIR.exists()})")
    print(f"索引目录: {INDEX_DIR}")
    print(f"Embedding 模型: {EMBED_MODEL}")
    print("Step 0 通过")


if __name__ == "__main__":
    main()
