<div align="center">

# FileChunk · 文档解析与检索（本地优先）

基于 React + Python(Flask) + Ollama 的本地文档解析、向量检索与对话式问答系统。

</div>

## 功能特性
- 上传多种文档：PDF / DOCX / PPTX / TXT / MD / CSV / XLSX
- 类型化解析与分块：chunk≈1000，overlap≈150
- 语义检索 TopK（Ollama 嵌入：nomic-embed-text，可切 bge-m3）
- 对话式问答（RAG）：默认 deepseek‑r1:8b，本地生成
- 分块浏览：按文档筛选、关键词过滤、分页、全文/预览切换、复制
- 统计与健康检查：文档总数、大小、索引条目、/api/health

## 目录结构
```
FileChunk/
├─ web/                # 前端（React + Vite + TS）
├─ pyapi/              # 后端（Flask）
├─ data/
│  ├─ uploads/         # 原始文档存储
│  └─ pyindex/         # 轻量向量索引（文本文件）
│     ├─ docs.json     # 文档信息
│     ├─ meta.jsonl    # 分块元信息（行对齐）
│     └─ vectors.jsonl # 对应分块的向量
└─ docs/
   ├─ PRD.md           # 产品文档 v0.3
   └─ Design.md        # 设计文档 v0.3
```

## 环境要求
- Node 18+（前端）
- Python 3.11+（后端推荐）
- Ollama 已安装并拉取模型：
  - 嵌入：`ollama pull nomic-embed-text`（或 `bge-m3`）
  - 生成：`ollama pull deepseek-r1:8b`

## 快速开始
1) 启动后端（Flask）
```
cd pyapi
python -m pip install -r requirements.txt --user
python flask_app.py
```
- 默认监听 `http://localhost:8788`
- 可用环境变量：
  - `OLLAMA_BASE`（默认 `http://localhost:11434`）
  - `OLLAMA_EMBED_MODEL`（默认 `nomic-embed-text`）
  - `OLLAMA_CHAT_MODEL`（默认 `deepseek-r1:8b`）

2) 启动前端（Vite）
```
cd web
npm install
npm run dev
```
- 开发地址：`http://localhost:5173`
- 代理：`/api` → `http://localhost:8788`（见 `web/vite.config.ts`）

## 截图预览
将你的截图放到 `./assets/screenshots/` 目录下，并命名为以下文件名，即可在 README 中显示：

![首页](./assets/screenshots/home.png)

![上传](./assets/screenshots/upload.png)

![搜索与问答](./assets/screenshots/chat.png)

![文档库](./assets/screenshots/library.png)

![分块浏览](./assets/screenshots/chunks.png)

![统计](./assets/screenshots/stats.png)

## 页面与流程
- 首页：简洁介绍与 CTA
- 上传：选择文件→上传→后端解析/分块/嵌入
- 搜索/问答：直接在底部聊天框输入 → 语义召回 + LLM 生成答案
- 文档库：已上传文档列表
- 分块：按文档/关键词查看分块，分页、全文开关、复制
- 统计：文档数量、总大小、索引条目

## 后端 API（MVP）
- `POST /api/upload`（form-data files[]）→ `{ ok: true }`
- `GET /api/documents` → `{ items, total }`
- `GET /api/stats` → `{ doc_count, total_size, chunk_count, by_type }`
- `GET /api/chunks?doc_id=&q=&offset=&limit=&full=` → `{ items, total, offset, limit }`
- `POST /api/search` `{ query, topK? }` → `{ hits: [{ doc_id, doc_name, chunk_id, score, preview }] }`
- `POST /api/qa` `{ query, topK? }` → `{ answer, citations }`
- `GET /api/health` → `{ ok: true }`

## 故障排查
- 无回答或只返回占位：
  - 确认 Ollama 正常（`ollama list`）；确保已安装嵌入模型
  - 首次上传后需等待嵌入生成完成，再进行问答
- 端口冲突：修改前端或后端端口（`web/vite.config.ts` / 启动命令）
- Windows PowerShell 查询带 `&` 的参数：请用浏览器访问或在前端页面中查看

## 路线图
- 混合检索（关键词+语义）与重排序
- 问答流式输出与引用片段高亮/跳转
- 多用户、权限与通知
- 可选外置向量库（Qdrant/Milvus/pgvector）

## 许可
- 代码示例用于学习与内部评估，可按需添加开源许可证（MIT/GPL 等）。

## 致谢
- [Ollama](https://ollama.com/) 本地模型运行时
- 文档解析相关开源组件（pypdf、python-docx、python-pptx、openpyxl 等）
