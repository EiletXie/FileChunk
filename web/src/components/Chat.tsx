import { useEffect, useRef, useState } from 'react'

type Msg = { id: string; role: 'user' | 'assistant'; text: string }

function uid() {
  return Math.random().toString(36).slice(2)
}

async function askRemote(q: string) {
  try {
    const res = await fetch('/api/qa', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: q, scope: 'multi', topK: 8, max_tokens: 800 })
    })
    if (res.ok) {
      const data = await res.json()
      return data.answer || String(data)
    }
    throw new Error('bad status')
  } catch {
    return `这是针对你的问题「${q}」的占位回答。后端接通后将返回基于文档的真实答案与引用。`
  }
}

export function Chat() {
  const [messages, setMessages] = useState<Msg[]>([
    { id: uid(), role: 'assistant', text: '你好，我可以基于已上传的文档为你总结或回答问题，直接在下方输入即可。' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const scroller = useRef<HTMLDivElement>(null)

  useEffect(() => {
    scroller.current?.scrollTo({ top: scroller.current.scrollHeight })
  }, [messages])

  async function send() {
    const q = input.trim()
    if (!q || loading) return
    setInput('')
    const userMsg: Msg = { id: uid(), role: 'user', text: q }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)
    const ans = await askRemote(q)
    const botMsg: Msg = { id: uid(), role: 'assistant', text: ans }
    setMessages(prev => [...prev, botMsg])
    setLoading(false)
  }

  return (
    <div className="chat">
      <div className="chat-messages" ref={scroller}>
        {messages.map(m => (
          <div key={m.id} className={`row ${m.role}`}>
            <div className={`bubble ${m.role}`}>{m.text}</div>
          </div>
        ))}
        {loading && (
          <div className="row assistant">
            <div className="bubble assistant">正在思考…</div>
          </div>
        )}
      </div>
      <div className="chat-input">
        <input
          className="input"
          placeholder="直接输入你的问题，然后按 Enter 发送"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => {
            if (e.key === 'Enter') {
              e.preventDefault()
              send()
            }
          }}
        />
        <button className="primary-btn" onClick={send} disabled={loading}>
          发送
        </button>
      </div>
    </div>
  )
}
