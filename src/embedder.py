"""Embedding：默认 TF-IDF 本地模式；可选 BGE 语义向量模式。"""

from __future__ import annotations

import json
import os
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from config import (
    EMBED_MODE,
    EMBED_MODEL,
    HF_ENDPOINT,
    INDEX_META_PATH,
    LOCAL_MODEL_DIR,
    VECTORIZER_PATH,
)

_BGE_MODEL = None
_BGE_MODEL_PATH: str | None = None


def save_index_meta(mode: str) -> None:
    INDEX_META_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_META_PATH.write_text(
        json.dumps({"embed_mode": mode, "embed_model": EMBED_MODEL}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_index_meta() -> dict:
    if not INDEX_META_PATH.exists():
        return {"embed_mode": EMBED_MODE}
    return json.loads(INDEX_META_PATH.read_text(encoding="utf-8"))


def _encode_tfidf(texts: list[str], fit: bool) -> list[list[float]]:
    if fit:
        print("使用 TF-IDF 本地向量化（字符 2-4 gram，无需下载模型）")
        vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 4), max_features=8192)
        matrix = vectorizer.fit_transform(texts)
        VECTORIZER_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(vectorizer, VECTORIZER_PATH)
    else:
        if not VECTORIZER_PATH.exists():
            raise FileNotFoundError(f"未找到向量器，请先运行: python -m src.build_index ({VECTORIZER_PATH})")
        vectorizer = joblib.load(VECTORIZER_PATH)
        matrix = vectorizer.transform(texts)
    dense = normalize(matrix, norm="l2").toarray()
    return dense.tolist()


def _resolve_bge_model_path() -> str:
    if LOCAL_MODEL_DIR.exists() and (LOCAL_MODEL_DIR / "config.json").exists():
        return str(LOCAL_MODEL_DIR)
    if HF_ENDPOINT:
        os.environ.setdefault("HF_ENDPOINT", HF_ENDPOINT)
    return EMBED_MODEL


def _get_bge_model():
    global _BGE_MODEL, _BGE_MODEL_PATH
    from sentence_transformers import SentenceTransformer

    model_path = _resolve_bge_model_path()
    if _BGE_MODEL is not None and _BGE_MODEL_PATH == model_path:
        return _BGE_MODEL
    if model_path == str(LOCAL_MODEL_DIR):
        print(f"加载本地 BGE 模型: {LOCAL_MODEL_DIR}")
    else:
        print(f"从 HuggingFace 加载 BGE: {EMBED_MODEL}")
    _BGE_MODEL = SentenceTransformer(model_path)
    _BGE_MODEL_PATH = model_path
    return _BGE_MODEL


def _encode_bge(texts: list[str], show_progress: bool) -> list[list[float]]:
    model = _get_bge_model()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=show_progress)
    return vectors.tolist()


def encode_texts(texts: list[str], show_progress: bool = False, fit: bool = False) -> list[list[float]]:
    mode = EMBED_MODE
    if mode == "tfidf":
        return _encode_tfidf(texts, fit=fit)
    if mode == "bge":
        return _encode_bge(texts, show_progress=show_progress)
    raise ValueError(f"未知 EMBED_MODE: {mode}")


def encode_query(question: str) -> list[float]:
    meta = load_index_meta()
    mode = meta.get("embed_mode", EMBED_MODE)
    if mode == "tfidf":
        return _encode_tfidf([question], fit=False)[0]
    if mode == "bge":
        return _encode_bge([question], show_progress=False)[0]
    raise ValueError(f"未知 embed_mode: {mode}")
