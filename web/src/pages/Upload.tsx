import { useState } from 'react'

export function Upload() {
  const [files, setFiles] = useState<File[]>([])
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<string>('')

  function onPick(e: React.ChangeEvent<HTMLInputElement>) {
    const list = e.target.files ? Array.from(e.target.files) : []
    setFiles(list)
  }

  async function onUpload() {
    if (files.length === 0) return
    setUploading(true)
    setResult('')
    const fd = new FormData()
    files.forEach(f => fd.append('files', f))
    try {
      const res = await fetch('/api/upload', { method: 'POST', body: fd })
      const data = await res.json()
      setResult(`上传完成：文档ID ${JSON.stringify(data.document_ids)}`)
      setFiles([])
    } catch (e) {
      setResult('上传失败，请检查服务是否已启动。')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="card">
      <h2>上传文档</h2>
      <p>支持：PDF、DOCX、PPTX、TXT、MD、HTML、CSV、XLSX</p>
      <input type="file" className="input" multiple onChange={onPick} />
      {files.length > 0 && (
        <div style={{ marginTop: 12 }}>
          <strong>已选 {files.length} 个文件</strong>
          <ul>
            {files.map(f => <li key={f.name}>{f.name} · {(f.size/1024/1024).toFixed(2)}MB</li>)}
          </ul>
          <button className="primary-btn" onClick={onUpload} disabled={uploading}>{uploading ? '上传中…' : '开始上传'}</button>
        </div>
      )}
      {result && <div style={{ marginTop: 12, color: 'var(--muted)' }}>{result}</div>}
    </div>
  )
}
