import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'

type Doc = { id: string; name: string }
type Chunk = { id: number; doc_id: string; doc_name: string; chunk_idx: number; length: number; text: string }

export function Chunks() {
  const [docs, setDocs] = useState<Doc[]>([])
  const [items, setItems] = useState<Chunk[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [params, setParams] = useSearchParams()

  const docId = params.get('doc_id') || ''
  const q = params.get('q') || ''
  const full = (params.get('full') || '0') === '1'
  const offset = Number(params.get('offset') || '0')
  const limit = Number(params.get('limit') || '20')

  useEffect(() => {
    fetch('/api/documents').then(r=>r.json()).then(d=>{
      const list = (d.items || []).map((x:any)=>({ id: String(x.id), name: String(x.name) }))
      setDocs(list)
    })
  }, [])

  useEffect(() => {
    setLoading(true)
    const sp = new URLSearchParams()
    if (docId) sp.set('doc_id', docId)
    if (q) sp.set('q', q)
    sp.set('offset', String(offset))
    sp.set('limit', String(limit))
    sp.set('full', full ? '1' : '0')
    fetch('/api/chunks?' + sp.toString()).then(r=>r.json()).then(d=>{
      setItems(d.items || [])
      setTotal(Number(d.total || 0))
    }).finally(()=>setLoading(false))
  }, [docId, q, full, offset, limit])

  function setParam(k:string, v:string) {
    const next = new URLSearchParams(params)
    if (v) next.set(k, v)
    else next.delete(k)
    setParams(next, { replace: true })
  }

  const page = Math.floor(offset / limit) + 1
  const pages = Math.max(1, Math.ceil(total / limit))

  function prev() {
    const no = Math.max(0, offset - limit)
    setParam('offset', String(no))
  }
  function next() {
    const no = Math.min((pages - 1) * limit, offset + limit)
    setParam('offset', String(no))
  }
  function onCopy(t: string) {
    if (navigator.clipboard) navigator.clipboard.writeText(t)
  }

  return (
    <div className="card">
      <h2>分块浏览</h2>
      <div className="grid" style={{ alignItems: 'center', marginBottom: 8 }}>
        <div className="col-4">
          <select className="select" value={docId} onChange={e=>setParam('doc_id', e.target.value)}>
            <option value="">全部文档</option>
            {docs.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </div>
        <div className="col-4">
          <input className="input" placeholder="关键词过滤" value={q} onChange={e=>setParam('q', e.target.value)} />
        </div>
        <div className="col-2">
          <select className="select" value={String(limit)} onChange={e=>setParam('limit', e.target.value)}>
            <option value="10">每页10条</option>
            <option value="20">每页20条</option>
            <option value="50">每页50条</option>
          </select>
        </div>
        <div className="col-2" style={{ display: 'flex', gap: 8 }}>
          <button className="muted-btn" onClick={prev} disabled={offset<=0}>上一页</button>
          <button className="muted-btn" onClick={next} disabled={offset+limit>=total}>下一页</button>
        </div>
      </div>
      <div style={{ color: 'var(--muted)', marginBottom: 8 }}>
        第 {page}/{pages} 页 · 共 {total} 条
        <label style={{ marginLeft: 10 }}>
          <input type="checkbox" checked={full} onChange={e=>setParam('full', e.target.checked ? '1' : '')} style={{ marginRight: 6 }} />
          显示全文
        </label>
      </div>
      {loading && <div className="card">加载中…</div>}
      {!loading && items.length === 0 && <div className="card">暂无分块</div>}
      <div className="grid">
        {items.map(it => (
          <div className="col-12" key={it.id}>
            <div className="card">
              <div style={{ display:'flex', alignItems:'center', justifyContent:'space-between', marginBottom: 6 }}>
                <div style={{ fontWeight: 600 }}>{it.doc_name} · #{it.chunk_idx} · {it.length} 字</div>
                <div style={{ display:'flex', gap: 8 }}>
                  <button className="muted-btn" onClick={()=>onCopy(it.text)}>复制</button>
                </div>
              </div>
              <div style={{ whiteSpace: 'pre-wrap' }}>{it.text}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
