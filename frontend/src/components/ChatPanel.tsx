import React, { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import axios from 'axios'

interface Message {
  role: 'user' | 'assistant'
  content: string
  streaming?: boolean
}

interface Props {
  documentId: string
}

export default function ChatPanel({ documentId }: Props) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const send = async () => {
    const question = input.trim()
    if (!question || loading) return

    setInput('')
    setError(null)
    setMessages(prev => [...prev, { role: 'user', content: question }])
    setLoading(true)

    // Add empty assistant message that we'll stream into
    setMessages(prev => [...prev, { role: 'assistant', content: '', streaming: true }])

    try {
      const token = import.meta.env.VITE_API_TOKEN
      const headers: Record<string, string> = { 'Content-Type': 'application/json' }
      if (token) headers['Authorization'] = `Bearer ${token}`

      const response = await fetch(`/documents/${documentId}/chat/stream`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ question }),
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`)
      }

      const reader = response.body!.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const text = decoder.decode(value)
        const lines = text.split('\n')

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          try {
            const data = JSON.parse(line.slice(6))
            if (data.error) {
              setError(data.error)
              break
            }
            if (data.token) {
              setMessages(prev => {
                const updated = [...prev]
                const last = updated[updated.length - 1]
                if (last.role === 'assistant') {
                  updated[updated.length - 1] = { ...last, content: last.content + data.token }
                }
                return updated
              })
            }
            if (data.done) {
              setMessages(prev => {
                const updated = [...prev]
                updated[updated.length - 1] = { ...updated[updated.length - 1], streaming: false }
                return updated
              })
            }
          } catch {}
        }
      }
    } catch (err) {
      setError('Failed to get a response. Please try again.')
      setMessages(prev => prev.filter(m => !(m.role === 'assistant' && m.streaming)))
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) send()
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 600, background: '#1e293b', borderRadius: 12, overflow: 'hidden', border: '1px solid #334155' }}>
      <div style={{ padding: '12px 16px', borderBottom: '1px solid #334155', background: '#0f172a' }}>
        <h2 style={{ fontSize: 15, fontWeight: 600, color: '#f1f5f9', margin: 0 }}>💬 Ask your document</h2>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', padding: 16, display: 'flex', flexDirection: 'column', gap: 12 }}>
        {messages.length === 0 && (
          <p style={{ color: '#64748b', fontSize: 14, textAlign: 'center', marginTop: 40 }}>
            Ask anything about your document
          </p>
        )}

        {messages.map((msg, i) => (
          <div key={i} style={{ display: 'flex', justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start' }}>
            <div style={{
              maxWidth: '80%',
              padding: '10px 14px',
              borderRadius: msg.role === 'user' ? '12px 12px 2px 12px' : '12px 12px 12px 2px',
              background: msg.role === 'user' ? '#0284c7' : '#334155',
              color: '#f1f5f9',
              fontSize: 14,
              lineHeight: 1.6,
            }}>
              {msg.role === 'assistant' ? (
                <div className="markdown-body">
                  <ReactMarkdown>{msg.content || (msg.streaming ? '▋' : '')}</ReactMarkdown>
                </div>
              ) : (
                msg.content
              )}
            </div>
          </div>
        ))}

        {loading && messages[messages.length - 1]?.role !== 'assistant' && (
          <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
            <div style={{ background: '#334155', padding: '10px 14px', borderRadius: '12px 12px 12px 2px', color: '#94a3b8', fontSize: 20, letterSpacing: 4 }}>•••</div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {error && <p role="alert" style={{ color: '#f87171', fontSize: 13, padding: '0 16px 8px' }}>{error}</p>}

      <div style={{ padding: 12, borderTop: '1px solid #334155', display: 'flex', gap: 8 }}>
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question… (Enter to send)"
          disabled={loading}
          style={{
            flex: 1, padding: '10px 14px', borderRadius: 8,
            border: '1px solid #475569', background: '#0f172a',
            color: '#f1f5f9', fontSize: 14, outline: 'none',
          }}
        />
        <button
          onClick={send}
          disabled={loading || !input.trim()}
          style={{
            padding: '10px 18px', borderRadius: 8, border: 'none',
            background: loading || !input.trim() ? '#1e3a5f' : '#0284c7',
            color: loading || !input.trim() ? '#64748b' : '#fff',
            cursor: loading || !input.trim() ? 'not-allowed' : 'pointer',
            fontSize: 14, fontWeight: 500,
          }}
        >
          {loading ? '...' : 'Send'}
        </button>
      </div>
    </div>
  )
}
