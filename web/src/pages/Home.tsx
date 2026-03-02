export function Home() {
  return (
    <div>
      <section className="hero">
        <div className="headline">
          <h1>更现代的文档解析与检索</h1>
          <p>本地优先，支持关键词与语义检索、RAG 问答与多文档总结。简洁而强大。</p>
          <div className="cta">
            <a href="/upload" className="primary-btn">开始上传</a>
            <a href="/search" className="muted-btn">体验检索</a>
          </div>
        </div>
        <div className="art">
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
          <div className="tile" />
        </div>
      </section>

      <div className="grid">
        <div className="col-6">
          <div className="card">
            <h2>上传与解析</h2>
            <p>支持 PDF、DOCX、PPTX、MD、TXT、CSV、XLSX，异步解析并通知。</p>
          </div>
        </div>
        <div className="col-6">
          <div className="card">
            <h2>检索与问答</h2>
            <p>关键词、语义与混合检索，单文档问答与多文档总结，引用可追溯。</p>
          </div>
        </div>
      </div>
    </div>
  )
}
