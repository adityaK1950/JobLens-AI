import { useState } from 'react'
import type { InterviewQuestion } from '../types'

interface Props {
  questions: InterviewQuestion[]
}

const categoryColors: Record<string, { bg: string; color: string; border: string }> = {
  technical:   { bg: '#1e1b4b', color: '#a78bfa', border: '#7c3aed' },
  behavioral:  { bg: '#0c1a3a', color: '#60a5fa', border: '#2563eb' },
  situational: { bg: '#1c1007', color: '#fb923c', border: '#ea580c' },
}

const difficultyColors: Record<string, { bg: string; color: string; border: string }> = {
  easy:   { bg: '#052e16', color: '#4ade80', border: '#16a34a' },
  medium: { bg: '#1c1a07', color: '#facc15', border: '#ca8a04' },
  hard:   { bg: '#2d0a0a', color: '#f87171', border: '#dc2626' },
}

function Badge({ label, style }: { label: string; style: { bg: string; color: string; border: string } }) {
  return (
    <span
      style={{
        background: style.bg,
        color: style.color,
        border: `1px solid ${style.border}`,
        borderRadius: 6,
        padding: '3px 10px',
        fontSize: 12,
        fontWeight: 600,
        textTransform: 'capitalize',
      }}
    >
      {label}
    </span>
  )
}

export default function InterviewPrep({ questions }: Props) {
  const [expanded, setExpanded] = useState<Set<number>>(new Set())

  function toggle(i: number) {
    setExpanded(prev => {
      const next = new Set(prev)
      next.has(i) ? next.delete(i) : next.add(i)
      return next
    })
  }

  if (!questions.length) return <p style={{ color: '#64748b' }}>No interview questions available.</p>

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      {questions.map((q, i) => {
        const isOpen = expanded.has(i)
        const catStyle = categoryColors[q.category] || categoryColors.behavioral
        const diffStyle = difficultyColors[q.difficulty] || difficultyColors.medium

        return (
          <div
            key={i}
            style={{
              background: '#1e293b',
              border: '1px solid #334155',
              borderRadius: 10,
              overflow: 'hidden',
            }}
          >
            <button
              onClick={() => toggle(i)}
              style={{
                width: '100%',
                background: 'none',
                border: 'none',
                padding: '16px',
                cursor: 'pointer',
                textAlign: 'left',
                display: 'flex',
                alignItems: 'flex-start',
                gap: 12,
              }}
            >
              <span style={{ color: '#0284c7', fontSize: 16, marginTop: 1, flexShrink: 0 }}>
                {isOpen ? '▼' : '▶'}
              </span>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', gap: 8, marginBottom: 8, flexWrap: 'wrap' }}>
                  <Badge label={q.category} style={catStyle} />
                  <Badge label={q.difficulty} style={diffStyle} />
                </div>
                <p style={{ color: '#f1f5f9', fontSize: 14, margin: 0, lineHeight: 1.5 }}>{q.question}</p>
              </div>
            </button>

            {isOpen && (
              <div style={{ padding: '0 16px 16px 44px' }}>
                {q.ideal_answer_points.length > 0 && (
                  <div style={{ marginBottom: 12 }}>
                    <p style={{ color: '#94a3b8', fontSize: 13, fontWeight: 600, marginBottom: 8, marginTop: 0 }}>
                      Key points to cover:
                    </p>
                    <ul style={{ margin: 0, paddingLeft: 20 }}>
                      {q.ideal_answer_points.map((pt, j) => (
                        <li key={j} style={{ color: '#cbd5e1', fontSize: 14, marginBottom: 4, lineHeight: 1.5 }}>
                          {pt}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {q.tip && (
                  <div
                    style={{
                      background: '#1c1a07',
                      border: '1px solid #ca8a04',
                      borderRadius: 8,
                      padding: '10px 14px',
                    }}
                  >
                    <span style={{ color: '#facc15', fontSize: 13 }}>💡 <strong>Tip:</strong> {q.tip}</span>
                  </div>
                )}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
