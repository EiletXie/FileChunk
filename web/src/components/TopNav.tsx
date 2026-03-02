import { Link, useLocation } from 'react-router-dom'

export function TopNav() {
  const { pathname } = useLocation()
  return (
    <nav className="topnav">
      <div className="inner">
        <div className="brand">Doc RAG</div>
        <div className="spacer" />
        <Link to="/" className="navlink" aria-current={pathname === '/' ? 'page' : undefined}>首页</Link>
        <Link to="/upload" className="navlink" aria-current={pathname === '/upload' ? 'page' : undefined}>上传</Link>
        <Link to="/search" className="navlink" aria-current={pathname === '/search' ? 'page' : undefined}>搜索/问答</Link>
        <Link to="/library" className="navlink" aria-current={pathname === '/library' ? 'page' : undefined}>文档库</Link>
        <Link to="/chunks" className="navlink" aria-current={pathname === '/chunks' ? 'page' : undefined}>分块</Link>
        <Link to="/stats" className="navlink" aria-current={pathname === '/stats' ? 'page' : undefined}>统计</Link>
        <Link to="/settings" className="navlink" aria-current={pathname === '/settings' ? 'page' : undefined}>设置</Link>
        <Link to="/upload"><button className="primary-btn" style={{ marginLeft: 8 }}>开始使用</button></Link>
      </div>
    </nav>
  )
}
