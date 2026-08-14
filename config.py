from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "data" / "docs"
INDEX_DIR = BASE_DIR / "index" / "chroma_db"
CHUNKS_CACHE = BASE_DIR / "index" / "chunks.json"
VECTORIZER_PATH = BASE_DIR / "index" / "tfidf_vectorizer.joblib"
INDEX_META_PATH = BASE_DIR / "index" / "index_meta.json"

CHUNK_SIZE = 400
CHUNK_OVERLAP = 80
TOP_K = 3

# tfidf：本地秒级，无需联网（Demo 默认）
# bge：语义向量，首次需从 HuggingFace 下载模型（可能较慢）
EMBED_MODE = "bge"
EMBED_MODEL = "BAAI/bge-small-zh-v1.5"
# 留空则使用 HuggingFace 官方源站 https://huggingface.co
HF_ENDPOINT = ""
# 手动下载模型后解压到此目录（见 README「手动下载 BGE」）
LOCAL_MODEL_DIR = BASE_DIR / "models" / "bge-small-zh-v1.5"
LAST_PROMPT_PATH = BASE_DIR / "index" / "last_prompt.txt"
COLLECTION_NAME = "dwh_notes"

DOC_CATALOG = {
    "删分区.md": "Hive 大表 DDL 变更前先按天 DROP PARTITION，清理 Metastore 元数据",
    "测试数据.md": "5G stat 表 _valid 字段改造、Grouping Sets 验收与速率验算",
    "小文件处理.md": "HDFS 小文件诊断、CACHE 合并与上游 ETL 优化",
    "Hive同步Doris失败.md": "Hive→Doris 同步失败排查与 Doris 分区新建",
    "同步GP数据库.md": "Hive 数据同步 Greenplum 的配置与操作",
}
