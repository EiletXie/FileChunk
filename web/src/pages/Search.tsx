import { Chat } from '../components/Chat'

export function Search() {
  return (
    <div className="grid">
      <div className="col-12">
        <div className="card" style={{ paddingBottom: 0 }}>
          <h2 style={{ marginBottom: 8 }}>问答</h2>
          <div style={{ color: 'var(--muted)', marginBottom: 12 }}>直接在下方对话，我会基于你的文档回答与总结。</div>
          <Chat />
        </div>
      </div>
    </div>
  )
}
