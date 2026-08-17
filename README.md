# 数仓笔记 RAG Demo

基于实习笔记的检索增强问答 Demo：本地向量检索 + DeepSeek API 生成回答。

## 知识文档

| 文件 | 主题 |
|------|------|
| 删分区.md | Hive 大表 DDL 前先 DROP PARTITION |
| 修改弱成功机制.md | 调度弱成功机制（主表/辅表置信度与超时） |
| 小文件处理.md | HDFS 小文件诊断与 CACHE 合并 |
| Hive同步Doris失败.md | Doris 分区缺失排查与 ADD PARTITION |
| 同步GP数据库.md | Hive → Greenplum 同步 |

修改 `data/docs/` 后需 **重新切片 + 重建索引**（两步缺一不可）：

```powershell
python -m src.split_chunks
python -m src.build_index
```

---

## 快速开始

### 1. 环境

```powershell
cd d:\Wx_data\own_data\rag-demo
python -m venv venv

# Windows：若 Activate.ps1 报「禁止运行脚本」，先执行（只需一次）
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install sentence-transformers   # BGE 语义向量（config 默认 bge）
python verify_env.py
```

### 2. 配置 DeepSeek API

```powershell
copy .env.example .env
```

编辑 `.env`，填入 API Key：

```env
DEEPSEEK_API_KEY=sk-你的密钥
DEEPSEEK_MODEL=deepseek-v4-flash
LLM_THINKING=false
```

Key 在 https://platform.deepseek.com 申请。`.env` 已在 `.gitignore` 中，不会提交。

### 3. 建索引

```powershell
python -m src.split_chunks
python -m src.build_index
```

BGE 模型放 `models/bge-small-zh-v1.5/`（约 100MB，不入 Git）。在线失败见下文「BGE 模型」。

### 4. 问答

```powershell
python -m src.rag_chat "Hive 同步 Doris 失败怎么排查？"
```

输出：检索 Top-3 → DeepSeek 流式回答 → 保存到 `index/last_prompt.txt` 和 `index/last_answer.txt`。

---

## 常用命令

```powershell
# 问答（默认调 API + 流式输出）
python -m src.rag_chat "你的问题"

# 只检索 + 生成 Prompt，不调 API
python -m src.rag_chat --no-llm "你的问题"

# 关闭流式输出
python -m src.rag_chat --no-stream "你的问题"

# 检索 5 段资料（默认 3）
python -m src.rag_chat --top-k 5 "你的问题"

# 纯检索
python -m src.query "你的问题"

# 批量测试
Get-Content tests\sample_questions.txt | ForEach-Object { python -m src.rag_chat $_ ; Write-Host "==========" }
```

---

## 完整链路

```
data/docs/*.md
  → split_chunks    按标题切片（400 字 / 重叠 80）
  → build_index     BGE 向量化 → ChromaDB
  → rag_chat        检索 Top-K → DeepSeek API → 回答
```

| 步骤 | 命令 | 说明 |
|------|------|------|
| 加载（可选） | `python -m src.load_docs` | 查看文档加载结果 |
| 切片 | `python -m src.split_chunks` | 生成 `index/chunks.json` |
| 建索引 | `python -m src.build_index` | 写入 `index/chroma_db/` |
| 纯检索 | `python -m src.query "问题"` | 不调 API |
| 问答 | `python -m src.rag_chat "问题"` | 检索 + API |

---

## 目录

```
rag-demo/
├── .env.example            # API Key 模板（复制为 .env）
├── config.py
├── data/docs/              # 知识库 Markdown（入 Git，已脱敏）
├── models/                 # BGE 模型（不入 Git）
├── index/                  # 向量库 + 最近问答（不入 Git）
└── src/
    ├── load_docs.py
    ├── split_chunks.py
    ├── build_index.py
    ├── embedder.py
    ├── query.py
    ├── rag_chat.py         # 检索 + API 问答
    └── llm_client.py       # DeepSeek API 封装
```

---

## BGE 模型

`config.py` 默认 `EMBED_MODE = "bge"`，模型目录 `models/bge-small-zh-v1.5/`。

**离线下载：**

```powershell
cd models
git lfs install
git clone https://huggingface.co/BAAI/bge-small-zh-v1.5
```

目录内需有 `config.json`，控制台出现 `加载本地 BGE 模型` 即表示未走联网。

**卡住时：** 改 `config.py` 中 `EMBED_MODE = "tfidf"`，本地秒级、无需下载模型。

---

## 技术选型

| 组件 | 说明 |
|------|------|
| 向量库 | ChromaDB |
| 嵌入 | BGE `bge-small-zh-v1.5`（本地）；可切 `tfidf` |
| 大模型 | DeepSeek API（OpenAI 兼容，`deepseek-v4-flash`） |
| 检索 | Top-K=3，按向量距离排序 |

---

## 数据脱敏说明

`data/docs/` 内文档已脱敏，包括但不限于：

- 内网 IP / JDBC / Kerberos 域 → 占位符（`<zk-host-1>`、`<KERBEROS_REALM>`）
- 真实库名 → 示例库名（`dw_schema`）
- 同步任务 label / 长 ID → 占位（`<task_id>`）
- 内网 HDFS 路径、项目目录 → 泛化示例

## 上传 GitHub 前

1. `models/`、`index/`、`.env` 已在 `.gitignore`，不会上传。
2. 建议全文检索敏感关键字确认无遗漏
3. 克隆后需本地执行 `split_chunks` + `build_index` 重建索引。

---

## 详细说明

本地笔记版操作文档：`own_data/笔记/20260811_问题处理/rag说明.md`
