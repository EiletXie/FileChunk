import { Link, Outlet, Route, Routes } from 'react-router-dom'
import { Home } from './pages/Home'
import { Upload } from './pages/Upload'
import { Search } from './pages/Search'
import { Library } from './pages/Library'
import { Stats } from './pages/Stats'
import { Settings } from './pages/Settings'
import { TopNav } from './components/TopNav'
import { Chunks } from './pages/Chunks'

export default function App() {
  return (
    <div className="app">
      <TopNav />
      <div className="container">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/search" element={<Search />} />
          <Route path="/library" element={<Library />} />
          <Route path="/chunks" element={<Chunks />} />
          <Route path="/stats" element={<Stats />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </div>
      <footer className="footer">
        <span>文档解析与检索 · 本地优先</span>
      </footer>
    </div>
  )
}
