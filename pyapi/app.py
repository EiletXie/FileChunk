from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import io
import json
import time
import hashlib
from typing import List, Dict, Any

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_ollama import ChatOllama, OllamaEmbeddings

# Basic readers
from pypdf import PdfReader
import docx  # python-docx
from pptx import Presentation  # python-pptx
import csv
from openpyxl import load_workbook

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data"))
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
INDEX_DIR = os.path.join(DATA_DIR, "pyindex")
DOCS_PATH = os.path.join(INDEX_DIR, "docs.json")
META_PATH = os.path.join(INDEX_DIR, "meta.jsonl")
VEC_PATH = os.path.join(INDEX_DIR, "vectors.jsonl")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(INDEX_DIR, exist_ok=True)

OLLAMA_BASE = os.environ.get("OLLAMA_BASE", "http://localhost:11434")
EMBED_MODEL = os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.environ.get("OLLAMA_CHAT_MODEL", "deepseek-r1:8b")

embeddings = OllamaEmbeddings(base_url=OLLAMA_BASE, model=EMBED_MODEL)
llm = ChatOllama(base_url=OLLAMA_BASE, model=CHAT_MODEL, temperature=0.2)

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def load_docs() -> Dict[str, Any]:
    if os.path.exists(DOCS_PATH):
        with open(DOCS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"documents": []}

def save_docs(d: Dict[str, Any]):
    with open(DOCS_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def append_meta(row: Dict[str, Any]):
    with open(META_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def load_meta() -> List[Dict[str, Any]]:
    if not os.path.exists(META_PATH):
        return []
    out = []
    with open(META_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out

def load_vectors() -> List[List[float]]:
    if not os.path.exists(VEC_PATH):
        return []
    out: List[List[float]] = []
    with open(VEC_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out

def append_vectors(vecs: List[List[float]]):
    with open(VEC_PATH, "a", encoding="utf-8") as f:
        for v in vecs:
            f.write(json.dumps(v) + "\n")

def parse_text(file_path: str, mime: str) -> str:
    name = os.path.basename(file_path).lower()
    if name.endswith((".txt", ".md")) or mime in ("text/plain", "text/markdown"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    if name.endswith(".pdf"):
        text = []
        with open(file_path, "rb") as f:
            reader = PdfReader(f)
            for p in reader.pages:
                try:
                    text.append(p.extract_text() or "")
                except Exception:
                    pass
        return "\n".join(text)
    if name.endswith(".docx"):
        d = docx.Document(file_path)
        return "\n".join([p.text for p in d.paragraphs])
    if name.endswith((".pptx", ".ppt")):
        prs = Presentation(file_path)
        texts = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    texts.append(shape.text)
        return "\n".join(texts)
    if name.endswith((".csv", ".xlsx", ".xls")):
        try:
            if name.endswith(".csv"):
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read()
            else:
                wb = load_workbook(filename=file_path, read_only=True)
                texts = []
                for ws in wb.worksheets:
                    for row in ws.iter_rows(values_only=True):
                        texts.append("\t".join("" if v is None else str(v) for v in row))
                return "\n".join(texts)
        except Exception:
            return ""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)

def cosine(u: List[float], v: List[float]) -> float:
    s = 0.0
    nu = 0.0
    nv = 0.0
    ln = min(len(u), len(v))
    for i in range(ln):
        a = float(u[i])
        b = float(v[i])
        s += a * b
        nu += a * a
        nv += b * b
    if nu <= 0 or nv <= 0:
        return 0.0
    return s / ((nu ** 0.5) * (nv ** 0.5))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchBody(BaseModel):
    query: str
    topK: int | None = 8
    mode: str | None = "vector"

class QaBody(BaseModel):
    query: str
    topK: int | None = 8
    scope: str | None = "multi"

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/upload")
async def upload(files: List[UploadFile] = File(...)):
    docs = load_docs()
    meta = load_meta()
    vecs = load_vectors()
    for f in files:
        content = await f.read()
        file_hash = sha256_bytes(content)
        if any(d.get("hash") == file_hash for d in docs["documents"]):
            continue
        ts = int(time.time() * 1000)
        safe_name = "".join([c if c.isalnum() or c in "._-" else "_" for c in f.filename])
        dest = os.path.join(UPLOAD_DIR, f"{ts}_{safe_name}")
        with open(dest, "wb") as out:
            out.write(content)
        docs["documents"].append({
            "id": file_hash,
            "name": f.filename,
            "path": dest,
            "mime": f.content_type,
            "size": len(content),
            "created_at": int(time.time())
        })
        text = parse_text(dest, f.content_type)
        if not text.strip():
            continue
        chunks = splitter.split_text(text)
        embs = embeddings.embed_documents(chunks)
        append_vectors(embs)
        for idx, ck in enumerate(chunks):
            append_meta({
                "doc_id": file_hash,
                "doc_name": f.filename,
                "chunk_idx": idx,
                "text": ck
            })
    save_docs(docs)
    # vectors already appended
    return {"ok": True}

@app.get("/api/documents")
def documents():
    d = load_docs()
    items = [
        {
            "id": x["id"],
            "name": x["name"],
            "size": x["size"],
            "mime": x["mime"],
            "created_at": x["created_at"]
        } for x in d["documents"]
    ]
    return {"items": items, "total": len(items)}

@app.get("/api/stats")
def stats():
    d = load_docs()
    total_size = sum(x.get("size", 0) for x in d["documents"])
    by_type: Dict[str, int] = {}
    for x in d["documents"]:
        ext = x["name"].split(".")[-1].lower() if "." in x["name"] else ""
        by_type[ext] = by_type.get(ext, 0) + 1
    meta = load_meta()
    return {"doc_count": len(d["documents"]), "total_size": total_size, "chunk_count": len(meta), "by_type": by_type}

@app.post("/api/search")
def search(body: SearchBody):
    query = body.query.strip()
    topk = body.topK or 8
    if not query:
        return {"hits": []}
    qv = embeddings.embed_query(query)
    vecs = load_vectors()
    meta = load_meta()
    if len(vecs) == 0 or len(meta) == 0:
        return {"hits": []}
    sims = [cosine(v, qv) for v in vecs]
    idxs = sorted(range(len(sims)), key=lambda i: sims[i], reverse=True)[:topk]
    hits = []
    for i in idxs:
        m = meta[i]
        hits.append({
            "doc_id": m["doc_id"],
            "doc_name": m["doc_name"],
            "chunk_id": i,
            "score": float(sims[i]),
            "preview": m["text"][:240]
        })
    return {"hits": hits}

@app.post("/api/qa")
def qa(body: QaBody):
    query = body.query.strip()
    topk = body.topK or 8
    if not query:
        return {"answer": ""}
    q = SearchBody(query=query, topK=topk)
    res = search(q)
    hits = res.get("hits", [])
    context = "\n".join([f"【{h['doc_name']}】{h['preview']}" for h in hits])
    if not context.strip():
        return {"answer": "未检索到相关内容，请先上传文档或更换问题表述。"}
    sys = "你是文档助理。仅基于提供的上下文回答，优先给出要点和引用内容摘要。没有依据时明确说明。"
    prompt = f"问题：{query}\n\n上下文：\n{context}\n\n请结合上下文简洁作答，并列出要点。"
    resp = llm.invoke(prompt)
    answer = str(resp.content) if hasattr(resp, "content") else str(resp)
    return {"answer": answer, "citations": [{"doc_id": h["doc_id"], "text": h["preview"]} for h in hits]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8788, reload=False)
