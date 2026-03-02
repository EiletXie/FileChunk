import { useEffect, useState } from 'react'

export function Stats() {
  const [data, setData] = useState<{doc_count:number,total_size:number,chunk_count:number,by_type:Record<string,number>} | null>(null)

  useEffect(() => {
    fetch('/api/stats').then(r=>r.json()).then(setData).catch(()=>{})
  }, [])

  return (
    <div className="card">
      <h2>统计</h2>
      <div className="grid">
        <div className="col-4 col-12">
          <div className="card">
            <div>文档总数</div>
            <div style={{ fontSize: 28, fontWeight: 700 }}>{data ? data.doc_count : '—'}</div>
          </div>
        </div>
        <div className="col-4 col-12">
          <div className="card">
            <div>总大小</div>
            <div style={{ fontSize: 28, fontWeight: 700 }}>{data ? (data.total_size/1024/1024).toFixed(2)+' MB' : '—'}</div>
          </div>
        </div>
        <div className="col-4 col-12">
          <div className="card">
            <div>索引条目</div>
            <div style={{ fontSize: 28, fontWeight: 700 }}>{data ? data.chunk_count : '—'}</div>
          </div>
        </div>
      </div>
      {data && (
        <div className="card" style={{ marginTop: 12 }}>
          <div style={{ color: 'var(--muted)' }}>按类型</div>
          <div>{Object.entries(data.by_type).map(([k,v])=>`${k}:${v}`).join('  ') || '—'}</div>
        </div>
      )}
    </div>
  )
}
