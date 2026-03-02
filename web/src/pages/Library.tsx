import { useEffect, useState } from 'react'

type Doc = { id:number; name:string; size:number; mime:string; created_at:string }

export function Library() {
  const [docs, setDocs] = useState<Doc[]>([])
  useEffect(() => {
    fetch('/api/documents').then(r=>r.json()).then(d=>setDocs(d.items||[])).catch(()=>{})
  }, [])

  return (
    <div className="card">
      <h2>文档库</h2>
      {docs.length === 0 && <p>暂无文档，请前往“上传”添加。</p>}
      <div className="grid">
        {docs.map(d => (
          <div className="col-6" key={d.id}>
            <div className="card">
              <strong>{d.name}</strong>
              <div style={{ color: 'var(--muted)' }}>{(d.size/1024/1024).toFixed(2)}MB · {d.mime} · {new Date(d.created_at).toLocaleString()}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
