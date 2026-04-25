import { useEffect, useState } from 'react'
import { api } from '../api'
import type { SessionSummary } from '../types'

interface Props {
  onSelectSession: (session: SessionSummary) => void
  currentSessionId: string | null
}

const labelColors: Record<string, { color: string; bg: string }> = {
  Excellent: { color: '#4ade80', bg: '#052e16' },
  Strong:    { color: '#60a5fa', bg: '#0c1a3a' },
  Good:      { color: '#facc15', bg: '#1c1a07' },
  Fair:      { color: '#fb923c', bg: '#1c1007' },
  Weak:      { color: '#f87171', bg: '#2d0a0a' },
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })
}

export default function Sidebar({ onSelectSession, currentSessionId }: Props) {
  const [sessions, setSessions] = useState<SessionSummary[]>([])

  useEffect(() => {
    api.getSessions().then(setSessions).catch(() => {})
  }, [])

  if (!sessions.length) return null

  return (
    <div
      style={{
        width: 240,
        background: '#1e293b',
        borderRight: '1px solid #334155',
        display: 'flex',
        flexDirection: 'column',
        overflowY: 'auto',
        flexShrink: 0,
      }}
    >
      <div style={{ padding: '16px', borderBottom: '1px solid #334155' }}>
        <p style={{ color: '#94a3b8', fontSize: 12, fontWeight: 600, margin: 0, textTransform: 'uppercase', letterSpacing: 1 }}>
          Past Analyses
        </p>
      </div>
      <div style={{ flex: 1, overflowY: 'auto' }}>
        {sessions.map(session => {
          const isActive = session.id === currentSessionId
          const lc = session.match_label ? labelColors[session.match_label] : null

          return (
            <button
              key={session.id}
              onClick={() => onSelectSession(session)}
              style={{
                width: '100%',
                background: isActive ? '#162032' : 'transparent',
                border: 'none',
                borderLeft: isActive ? '3px solid #0284c7' : '3px solid transparent',
                padding: '14px 16px',
                cursor: 'pointer',
                textAlign: 'left',
                borderBottom: '1px solid #334155',
              }}
            >
              <p
                style={{
                  color: '#f1f5f9',
                  fontSize: 13,
                  fontWeight: 600,
                  margin: '0 0 3px',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                }}
              >
                {session.job_title || 'Untitled Role'}
              </p>
              {session.company_name && (
                <p style={{ color: '#64748b', fontSize: 12, margin: '0 0 6px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {session.company_name}
                </p>
              )}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                {lc && session.match_label ? (
                  <span
                    style={{
                      background: lc.bg,
                      color: lc.color,
                      borderRadius: 4,
                      padding: '2px 6px',
                      fontSize: 11,
                      fontWeight: 600,
                    }}
                  >
                    {session.match_label}
                  </span>
                ) : (
                  <span style={{ color: '#475569', fontSize: 11 }}>{session.status}</span>
                )}
                <span style={{ color: '#475569', fontSize: 11 }}>{formatDate(session.created_at)}</span>
              </div>
            </button>
          )
        })}
      </div>
    </div>
  )
}
