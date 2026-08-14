# 数仓笔记 RAG Demo

基于 5 份实习笔记的检索增强问答 Demo。

## 知识文档

| 文件 | 主题 |
|------|------|
| 删分区.md | Hive 大表 DDL 前先 DROP PARTITION |
| 测试数据.md | _valid 字段、Grouping Sets 验收、5164→7.7 Mbps |
| 小文件处理.md | HDFS 小文件诊断与 CACHE 合并 |
| Hive同步Doris失败.md | Doris 分区缺失排查与 ADD PARTITION |
| 同步GP数据库.md | Hive → Greenplum 同步 |

## 环境

```powershell
cd d:\Wx_data\own_data\rag-demo
.\venv\Scripts\Activate.ps1
python verify_env.py
```

## 手动下载 BGE 模型（在线失败时）

可以。把模型文件放到项目内，**完全离线**也能跑 BGE。

### 1. 下载地址

官方源站：https://huggingface.co/BAAI/bge-small-zh-v1.5/tree/main

在网页上逐个下载 `main` 分支下的全部文件（约 100MB），或用 git：

```powershell
cd d:\Wx_data\own_data\rag-demo\models
git lfs install
git clone https://huggingface.co/BAAI/bge-small-zh-v1.5
```

### 2. 放置目录

确保路径为（文件夹名一致）：

```
rag-demo/models/bge-small-zh-v1.5/
├── config.json
├── model.safetensors          # 或 pytorch_model.bin
├── tokenizer.json
├── tokenizer_config.json
├── modules.json
├── sentence_bert_config.json
├── special_tokens_map.json
└── vocab.txt                  # 等其余小文件
```

关键：目录里必须有 `config.json`，程序才会识别为本地模型。

### 3. 配置与运行

`config.py` 已默认：

- `EMBED_MODE = "bge"`
- `LOCAL_MODEL_DIR = models/bge-small-zh-v1.5`

```powershell
cd d:\Wx_data\own_data\rag-demo
.\venv\Scripts\Activate.ps1
pip install sentence-transformers
python -m src.build_index
python -m src.query "5QI 上行速率为什么会虚高？"
```

控制台出现 `使用本地模型目录: ...\models\bge-small-zh-v1.5` 即表示未走联网下载。

### 4. 另一种方式：HuggingFace 缓存目录

若已用浏览器/工具下载到系统缓存，也可不改项目目录，模型一般在：

```
C:\Users\<用户名>\.cache\huggingface\hub\models--BAAI--bge-small-zh-v1.5\
```

此时直接在线模式 `SentenceTransformer("BAAI/bge-small-zh-v1.5")` 会读缓存，无需复制到项目。

## 卡住怎么办？

Step 3 若长时间停在「下载模型」，是因为 `EMBED_MODE=bge` 需从 HuggingFace 官方源站拉取约 100MB 模型。

可改用 **tfidf** 模式（`config.py` 中 `EMBED_MODE = "tfidf"`），本地秒级、无需联网。

或按上文「手动下载 BGE」从 https://huggingface.co 下载后放入 `models/bge-small-zh-v1.5/`。

在线下载 BGE 时确保能访问官方源站，无需设置 `HF_ENDPOINT`：

```powershell
cd d:\Wx_data\own_data\rag-demo
.\venv\Scripts\Activate.ps1
pip install sentence-transformers
python -m src.build_index
```

## 执行步骤

```powershell
python -m src.load_docs
python -m src.split_chunks
python -m src.build_index
python -m src.query "Hive 同步 Doris 失败怎么排查？"
python -m src.rag_chat "Hive 同步 Doris 失败怎么排查？"
```

Step 5 会输出完整 RAG Prompt，复制到 Cursor 即可生成回答；同时保存到 `index/last_prompt.txt`。

批量测试：

```powershell
Get-Content tests\sample_questions.txt | ForEach-Object { python -m src.rag_chat $_ ; Write-Host "==========" }
```

## 目录

```
rag-demo/
├── config.py
├── data/docs/          # 5 篇笔记（上传前请确认无敏感内网信息）
├── models/             # BGE 模型放这里，不入 Git
├── index/              # 向量库与 Prompt 缓存，不入 Git（运行后本地生成）
└── src/
    ├── load_docs.py    # Step 1
    ├── split_chunks.py # Step 2
    ├── build_index.py  # Step 3
    ├── query.py        # Step 4 纯检索
    └── rag_chat.py     # Step 5 检索 + Prompt
```

## 上传 GitHub 前

1. `models/bge-small-zh-v1.5/` 与 `index/` 已在 `.gitignore` 中，不会上传。
2. `data/docs/删分区.md` 含内网 IP / JDBC 示例，**公开仓库建议先脱敏或设为 Private 仓库**。
3. 克隆后需本地执行 `python -m src.build_index` 重建向量索引。
