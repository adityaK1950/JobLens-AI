import React, { useState } from 'react'
import { api } from '../api'

interface Props {
  onAnalysisStarted: (sessionId: string) => void
}

const featureCards = [
  { title: 'Match Score', desc: 'AI-powered scoring against the job description', icon: '🎯' },
  { title: 'Skills Gap', desc: 'See exactly what skills you need to develop', icon: '📊' },
  { title: 'Interview Questions', desc: 'Tailored questions with ideal answer guidance', icon: '💬' },
  { title: 'Study Roadmap', desc: 'Week-by-week plan to land the role', icon: '🗺️' },
]

export default function UploadSection({ onAnalysisStarted }: Props) {
  const [jdText, setJdText] = useState('')
  const [resumeText, setResumeText] = useState('')
  const [jobTitle, setJobTitle] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!jdText.trim()) {
      setError('Job description is required.')
      return
    }
    setError(null)
    setLoading(true)
    try {
      const res = await api.postAnalyze({
        jd_text: jdText,
        resume_text: resumeText || null,
        job_title: jobTitle || null,
        company_name: companyName || null,
      })
      onAnalysisStarted(res.session_id)
    } catch (err: any) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  const inputStyle: React.CSSProperties = {
    width: '100%',
    background: '#0f172a',
    border: '1px solid #334155',
    borderRadius: 8,
    color: '#f1f5f9',
    padding: '10px 12px',
    fontSize: 14,
    outline: 'none',
    boxSizing: 'border-box',
  }

  return (
    <div style={{ maxWidth: 860, margin: '0 auto', padding: '32px 16px' }}>
      <h1 style={{ color: '#f1f5f9', fontSize: 28, fontWeight: 700, marginBottom: 4 }}>JobLens AI</h1>
      <p style={{ color: '#94a3b8', marginBottom: 28, fontSize: 15 }}>
        Paste a job description and your resume to get an AI-powered match analysis.
      </p>

      <form onSubmit={handleSubmit}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
          <div>
            <label style={{ color: '#94a3b8', fontSize: 13, display: 'block', marginBottom: 6 }}>
              Job Description <span style={{ color: '#f87171' }}>*</span>
            </label>
            <textarea
              rows={14}
              value={jdText}
              onChange={e => setJdText(e.target.value)}
              placeholder="Paste the job description here..."
              style={{ ...inputStyle, resize: 'vertical' }}
            />
          </div>
          <div>
            <label style={{ color: '#94a3b8', fontSize: 13, display: 'block', marginBottom: 6 }}>
              Resume <span style={{ color: '#64748b' }}>(optional)</span>
            </label>
            <textarea
              rows={14}
              value={resumeText}
              onChange={e => setResumeText(e.target.value)}
              placeholder="Paste your resume here..."
              style={{ ...inputStyle, resize: 'vertical' }}
            />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 20 }}>
          <div>
            <label style={{ color: '#94a3b8', fontSize: 13, display: 'block', marginBottom: 6 }}>Job Title</label>
            <input
              type="text"
              value={jobTitle}
              onChange={e => setJobTitle(e.target.value)}
              placeholder="e.g. Senior Software Engineer"
              style={inputStyle}
            />
          </div>
          <div>
            <label style={{ color: '#94a3b8', fontSize: 13, display: 'block', marginBottom: 6 }}>Company Name</label>
            <input
              type="text"
              value={companyName}
              onChange={e => setCompanyName(e.target.value)}
              placeholder="e.g. Acme Corp"
              style={inputStyle}
            />
          </div>
        </div>

        {error && (
          <div style={{ color: '#f87171', background: '#1e293b', border: '1px solid #f87171', borderRadius: 8, padding: '10px 14px', marginBottom: 16, fontSize: 14 }}>
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !jdText.trim()}
          style={{
            background: loading || !jdText.trim() ? '#1e3a5f' : '#0284c7',
            color: loading || !jdText.trim() ? '#64748b' : '#fff',
            border: 'none',
            borderRadius: 8,
            padding: '12px 32px',
            fontSize: 15,
            fontWeight: 600,
            cursor: loading || !jdText.trim() ? 'not-allowed' : 'pointer',
            transition: 'background 0.2s',
          }}
        >
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </form>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 14, marginTop: 40 }}>
        {featureCards.map(card => (
          <div
            key={card.title}
            style={{
              background: '#1e293b',
              border: '1px solid #334155',
              borderRadius: 10,
              padding: '18px 16px',
            }}
          >
            <div style={{ fontSize: 24, marginBottom: 8 }}>{card.icon}</div>
            <div style={{ color: '#f1f5f9', fontWeight: 600, fontSize: 14, marginBottom: 4 }}>{card.title}</div>
            <div style={{ color: '#94a3b8', fontSize: 13 }}>{card.desc}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
