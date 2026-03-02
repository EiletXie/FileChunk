## 系统设计文档（v0.3）

### 1. 架构总览
- 前端：React（Vite）+ TypeScript，简约风格 UI，路由包含 上传/搜索（聊天）/文档库/分块/统计/设置。
- 后端：Python（Flask），本地优先；通过 Ollama 调用 embeddings 与 chat。
- 存储：本地文件
  - 文档文件：./data/uploads
  - 元数据：./data/pyindex/docs.json
  - 分块与向量：./data/pyindex/meta.jsonl 与 ./data/pyindex/vectors.jsonl（按行对齐）
- 模型：嵌入默认 nomic-embed-text，可切 bge-m3；生成默认 deepseek‑r1:8b。

### 2. 模块划分
- Ingest：上传、类型识别、解析、分块、嵌入与存储（同步完成）。
- Index：向量文件写入与读取，按 meta/vectors 行下标一一对应。
- Search：语义检索（向量 TopK）；后续加入关键词与混合。
- QA：RAG（TopK 召回→拼接上下文→LLM 生成→返回答案与引用）。
- Stats：文档与分块统计。

### 3. 数据模型（文件结构）
- docs.json：[{ id(hash), name, path, mime, size, created_at }]
- meta.jsonl：每行一个 JSON，{ doc_id, doc_name, chunk_idx, text }
- vectors.jsonl：每行一个向量数组，与 meta.jsonl 行号一一对应。

### 4. 解析与分块策略
- PDF：pypdf 提取页面文本。
- DOCX：python-docx 提取段落文本。
- PPTX：python-pptx 提取每页文本框文字。
- TXT/MD：直接读取 utf8。
- CSV：直接读取文本。
- XLSX：openpyxl 逐行读取，以制表符拼接。
- 分块参数：chunk_size=1000、overlap=150。

### 5. 向量与检索
- 嵌入：Ollama embeddings API，默认 nomic-embed-text。
- 向量存储：vectors.jsonl（文本格式），与 meta 行号对齐。
- 检索：向量 TopK（余弦相似度）。
- 生成：Ollama chat API，默认 deepseek‑r1:8b。

### 6. API（当前实现）
- POST /api/upload（form-data files[]）→ { ok: true }
- GET /api/documents → { items, total }
- GET /api/stats → { doc_count, total_size, chunk_count, by_type }
- GET /api/chunks?doc_id=&q=&offset=&limit=&full= → { items, total, offset, limit }
- POST /api/search { query, topK? } → { hits: [{ doc_id, doc_name, chunk_id, score, preview }] }
- POST /api/qa { query, topK? } → { answer, citations }
- GET /api/health → { ok: true }

### 7. 配置与环境变量
- 端口：后端 8788；前端开发代理 /api → 8788。
- OLLAMA_BASE（默认 http://localhost:11434）
- OLLAMA_EMBED_MODEL（默认 nomic-embed-text）
- OLLAMA_CHAT_MODEL（默认 deepseek‑r1:8b）

### 8. 安全（MVP）
- 上传白名单与大小限制；错误与健康检查。
- 环境变量使用，不落日志；数据仅存本地。

### 9. 部署
- 本地：Python 3.11+ 推荐；pip 安装 pyapi/requirements.txt 后运行 flask_app.py。
- 如需切换模型：在终端设置环境变量后重启服务；Ollama 需提前 pull 模型。

### 10. 默认参数
- chunk_size=1000、overlap=150、topK=8。

（本文档为 v0.3，将随实现推进迭代。）
