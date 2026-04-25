import { useState, useRef, useEffect } from 'react'
import { api } from '../api'
import type { ChatMessage } from '../types'

interface Props {
  sessionId: string
  jobTitle: string | null
}

const SUGGESTIONS = [
  "What should I study first?",
  "Am I a good fit for this role?",
  "How should I answer 'Tell me about yourself'?",
  "What are the key skills I need to highlight?",
  "What salary should I expect for this role?",
  "How do I prepare for the technical interview?",
]

export default function ChatWindow({ sessionId, jobTitle }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  async function send(text: string) {
    const trimmed = text.trim()
    if (!trimmed || loading) return
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: trimmed }])
    setLoading(true)
    try {
      const res = await api.postChat({ session_id: sessionId, question: trimmed })
      setMessages(prev => [...prev, { role: 'assistant', content: res.answer }])
    } catch (err: any) {
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${err.message || 'Something went wrong.'}` }])
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      send(input)
    }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 520 }}>
      {jobTitle && (
        <div style={{ padding: '10px 16px', borderBottom: '1px solid #334155', color: '#94a3b8', fontSize: 13 }}>
          Chatting about: <strong style={{ color: '#f1f5f9' }}>{jobTitle}</strong>
        </div>
      )}

      {/* Message thread */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '16px', display: 'flex', flexDirection: 'column', gap: 12 }}>
        {messages.length === 0 && (
          <p style={{ color: '#64748b', fontSize: 14, textAlign: 'center', marginTop: 40 }}>
            Ask anything about this job or your application strategy.
          </p>
        )}
        {messages.map((msg, i) => (
          <div
            key={i}
            style={{
              display: 'flex',
              justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
            }}
          >
            <div
              style={{
                maxWidth: '75%',
                background: msg.role === 'user' ? '#0284c7' : '#1e293b',
                color: '#f1f5f9',
                border: msg.role === 'user' ? 'none' : '1px solid #334155',
                borderRadius: msg.role === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                padding: '10px 14px',
                fontSize: 14,
                lineHeight: 1.6,
                whiteSpace: 'pre-wrap',
              }}
            >
              {msg.content}
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
            <div
              style={{
                background: '#1e293b',
                border: '1px solid #334155',
                borderRadius: '16px 16px 16px 4px',
                padding: '12px 16px',
                display: 'flex',
                gap: 5,
                alignItems: 'center',
              }}
            >
              {[0, 1, 2].map(j => (
                <span
                  key={j}
                  style={{
                    width: 7,
                    height: 7,
                    borderRadius: '50%',
                    background: '#64748b',
                    display: 'inline-block',
                    animation: `bounce 1.2s ease-in-out ${j * 0.2}s infinite`,
                  }}
                />
              ))}
              <style>{`@keyframes bounce { 0%,80%,100%{transform:translateY(0)} 40%{transform:translateY(-6px)} }`}</style>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggestion chips */}
      {messages.length === 0 && (
        <div style={{ padding: '0 16px 12px', display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          {SUGGESTIONS.map(s => (
            <button
              key={s}
              onClick={() => send(s)}
              style={{
                background: '#1e293b',
                color: '#60a5fa',
                border: '1px solid #2563eb',
                borderRadius: 20,
                padding: '6px 14px',
                fontSize: 12,
                cursor: 'pointer',
              }}
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Input row */}
      <div
        style={{
          display: 'flex',
          gap: 10,
          padding: '12px 16px',
          borderTop: '1px solid #334155',
        }}
      >
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question..."
          disabled={loading}
          style={{
            flex: 1,
            background: '#0f172a',
            border: '1px solid #334155',
            borderRadius: 8,
            color: '#f1f5f9',
            padding: '10px 14px',
            fontSize: 14,
            outline: 'none',
          }}
        />
        <button
          onClick={() => send(input)}
          disabled={loading || !input.trim()}
          style={{
            background: loading || !input.trim() ? '#1e3a5f' : '#0284c7',
            color: loading || !input.trim() ? '#64748b' : '#fff',
            border: 'none',
            borderRadius: 8,
            padding: '10px 20px',
            fontSize: 14,
            fontWeight: 600,
            cursor: loading || !input.trim() ? 'not-allowed' : 'pointer',
          }}
        >
          Send
        </button>
      </div>
    </div>
  )
}
