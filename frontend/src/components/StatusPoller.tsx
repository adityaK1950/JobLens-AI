import { useEffect, useRef } from 'react'
import { api } from '../api'
import type { AnalysisSession } from '../types'

interface Props {
  sessionId: string
  onReady: (session: AnalysisSession) => void
  onError: (msg: string) => void
}

export default function StatusPoller({ sessionId, onReady, onError }: Props) {
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    async function poll() {
      try {
        const session = await api.getSession(sessionId)
        if (session.status === 'ready') {
          if (intervalRef.current) clearInterval(intervalRef.current)
          onReady(session)
        } else if (session.status === 'error') {
          if (intervalRef.current) clearInterval(intervalRef.current)
          onError(session.error_message || 'Analysis failed.')
        }
      } catch (err: any) {
        if (intervalRef.current) clearInterval(intervalRef.current)
        onError(err.message || 'Failed to fetch session status.')
      }
    }

    poll()
    intervalRef.current = setInterval(poll, 2000)

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [sessionId])

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '80px 16px', gap: 20 }}>
      <div
        style={{
          width: 48,
          height: 48,
          border: '4px solid #334155',
          borderTop: '4px solid #0284c7',
          borderRadius: '50%',
          animation: 'spin 0.8s linear infinite',
        }}
      />
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
      <p style={{ color: '#94a3b8', fontSize: 15 }}>Analyzing your profile — this takes about 30 seconds...</p>
    </div>
  )
}
