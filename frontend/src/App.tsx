import { useState } from 'react'
import type { AnalysisSession, SessionSummary } from './types'
import { api } from './api'
import UploadSection from './components/UploadSection'
import StatusPoller from './components/StatusPoller'
import AnalysisPanel from './components/AnalysisPanel'
import Sidebar from './components/Sidebar'

type View = 'upload' | 'polling' | 'results'

export default function App() {
  const [view, setView] = useState<View>('upload')
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [session, setSession] = useState<AnalysisSession | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  function handleAnalysisStarted(id: string) {
    setSessionId(id)
    setErrorMsg(null)
    setView('polling')
  }

  function handleReady(s: AnalysisSession) {
    setSession(s)
    setView('results')
  }

  function handleError(msg: string) {
    setErrorMsg(msg)
    setView('upload')
  }

  function handleReset() {
    setView('upload')
    setSessionId(null)
    setSession(null)
    setErrorMsg(null)
  }

  async function handleSelectSession(summary: SessionSummary) {
    try {
      const full = await api.getSession(summary.id)
      setSession(full)
      setSessionId(full.id)
      setView('results')
    } catch { /* ignore */ }
  }

  return (
    <div style={{ minHeight: '100vh', background: '#0f172a', color: '#f1f5f9', display: 'flex', flexDirection: 'column' }}>
      {/* Header */}
      <header style={{
        borderBottom: '1px solid #1e293b',
        padding: '0 24px',
        height: 52,
        display: 'flex',
        alignItems: 'center',
        gap: 12,
        background: '#0a0f1e',
        flexShrink: 0,
      }}>
        <div style={{
          width: 28, height: 28, borderRadius: 8,
          background: 'linear-gradient(135deg, #0284c7, #7c3aed)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 14,
        }}>🎯</div>
        <span style={{ fontSize: 16, fontWeight: 700, color: '#f1f5f9', letterSpacing: '-0.3px' }}>JobLens AI</span>
        <span style={{ color: '#334155', fontSize: 13 }}>—</span>
        <span style={{ fontSize: 13, color: '#475569' }}>Paste a Job Description. Get Your Complete Interview Prep Kit.</span>
      </header>

      <div style={{ display: 'flex', flex: 1, overflow: 'hidden', minHeight: 0 }}>
        {/* Sidebar */}
        <Sidebar onSelectSession={handleSelectSession} currentSessionId={sessionId} />

        {/* Main */}
        <main style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column' }}>
          {errorMsg && (
            <div style={{
              background: '#2d0a0a', border: '1px solid #dc2626',
              borderRadius: 8, padding: '12px 16px', margin: '16px 24px',
              color: '#f87171', fontSize: 14,
            }}>
              ⚠️ {errorMsg}
            </div>
          )}

          {view === 'upload' && <UploadSection onAnalysisStarted={handleAnalysisStarted} />}
          {view === 'polling' && sessionId && (
            <StatusPoller sessionId={sessionId} onReady={handleReady} onError={handleError} />
          )}
          {view === 'results' && session && (
            <AnalysisPanel session={session} onReset={handleReset} />
          )}
        </main>
      </div>
    </div>
  )
}
