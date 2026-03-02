export function Settings() {
  return (
    <div className="card">
      <h2>设置</h2>
      <div className="grid">
        <div className="col-6">
          <label>检索模式默认</label>
          <select className="select" defaultValue="hybrid">
            <option value="keyword">关键词</option>
            <option value="vector">语义</option>
            <option value="hybrid">混合</option>
          </select>
        </div>
        <div className="col-6">
          <label>主题</label>
          <select className="select" defaultValue="auto">
            <option value="auto">跟随系统</option>
            <option value="light">浅色</option>
            <option value="dark">深色</option>
          </select>
        </div>
      </div>
    </div>
  )
}
