from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import json
import time
import hashlib
from typing import List, Dict, Any
import requests

from pypdf import PdfReader
import docx
from pptx import Presentation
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

def split_text(text: str, size: int = 1000, overlap: int = 150) -> List[str]:
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        end = min(i + size, n)
        out.append(text[i:end])
        if end == n:
            break
        i = max(0, end - overlap)
    return out

def embed_query(text: str) -> List[float]:
    try:
        r = requests.post(f"{OLLAMA_BASE}/api/embeddings", json={
            "model": EMBED_MODEL,
            "prompt": text
        }, timeout=60)
        r.raise_for_status()
        j = r.json()
        return j.get("embedding", [])
    except Exception:
        return []

def embed_documents(texts: List[str]) -> List[List[float]]:
    return [embed_query(t) for t in texts]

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

def chat_ollama(system: str, user: str) -> str:
    try:
        r = requests.post(f"{OLLAMA_BASE}/api/chat", json={
            "model": CHAT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            "stream": False
        }, timeout=120)
        r.raise_for_status()
        j = r.json()
        return (j.get("message", {}) or {}).get("content", "") or ""
    except Exception:
        return "生成模型暂不可用，已返回检索片段。"

app = Flask(__name__)
CORS(app)

@app.get("/api/health")
def health():
    return jsonify({"ok": True})

@app.post("/api/upload")
def upload():
    files = request.files.getlist("files")
    docs = load_docs()
    for f in files:
        content = f.read()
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
            "mime": f.mimetype,
            "size": len(content),
            "created_at": int(time.time())
        })
        text = parse_text(dest, f.mimetype)
        if not text.strip():
            continue
        chunks = split_text(text)
        embs = embed_documents(chunks)
        append_vectors(embs)
        for idx, ck in enumerate(chunks):
            append_meta({
                "doc_id": file_hash,
                "doc_name": f.filename,
                "chunk_idx": idx,
                "text": ck
            })
    save_docs(docs)
    return jsonify({"ok": True})

@app.get("/api/documents")
def documents():
    d = load_docs()
    items = [{
        "id": x["id"],
        "name": x["name"],
        "size": x["size"],
        "mime": x["mime"],
        "created_at": x["created_at"]
    } for x in d["documents"]]
    return jsonify({"items": items, "total": len(items)})

@app.get("/api/stats")
def stats():
    d = load_docs()
    total_size = sum(x.get("size", 0) for x in d["documents"])
    by_type: Dict[str, int] = {}
    for x in d["documents"]:
        ext = x["name"].split(".")[-1].lower() if "." in x["name"] else ""
        by_type[ext] = by_type.get(ext, 0) + 1
    meta = load_meta()
    return jsonify({"doc_count": len(d["documents"]), "total_size": total_size, "chunk_count": len(meta), "by_type": by_type})

@app.post("/api/search")
def search():
    j = request.get_json(force=True, silent=True) or {}
    query = str(j.get("query", "")).strip()
    topk = int(j.get("topK", 8))
    if not query:
        return jsonify({"hits": []})
    qv = embed_query(query)
    vecs = load_vectors()
    meta = load_meta()
    if len(vecs) == 0 or len(meta) == 0:
        return jsonify({"hits": []})
    sims = []
    for v in vecs:
        sims.append(cosine(v, qv))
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
    return jsonify({"hits": hits})

@app.post("/api/qa")
def qa():
    j = request.get_json(force=True, silent=True) or {}
    query = str(j.get("query", "")).strip()
    topk = int(j.get("topK", 8))
    if not query:
        return jsonify({"answer": ""})
    res = search().get_json()
    hits = res.get("hits", [])
    context = "\n".join([f"【{h['doc_name']}】{h['preview']}" for h in hits])
    if not context:
        return jsonify({"answer": "未检索到相关内容，请先上传文档或更换问题表述。"})
    sys = "你是文档助理。仅基于提供的上下文回答，优先给出要点和引用内容摘要。没有依据时明确说明。"
    prompt = f"问题：{query}\n\n上下文：\n{context}\n\n请结合上下文简洁作答，并列出要点。"
    answer = chat_ollama(sys, prompt)
    return jsonify({"answer": answer, "citations": [{"doc_id": h["doc_id"], "text": h["preview"]} for h in hits]})

@app.get("/api/chunks")
def chunks():
    doc_id = request.args.get("doc_id", "").strip()
    q = request.args.get("q", "").strip()
    offset = int(request.args.get("offset", 0))
    limit = int(request.args.get("limit", 50))
    full = str(request.args.get("full", "0")).lower() in ("1", "true", "yes")
    meta = load_meta()
    rows = []
    for i, m in enumerate(meta):
        if doc_id and m.get("doc_id") != doc_id:
            continue
        text = m.get("text", "")
        if q and (q not in text):
            continue
        rows.append({
            "id": i,
            "doc_id": m.get("doc_id"),
            "doc_name": m.get("doc_name"),
            "chunk_idx": m.get("chunk_idx"),
            "length": len(text),
            "text": text if full else text[:500]
        })
    total = len(rows)
    items = rows[offset: offset + limit]
    return jsonify({"items": items, "total": total, "offset": offset, "limit": limit})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8788, debug=False)
