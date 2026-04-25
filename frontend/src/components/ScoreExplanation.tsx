import { useEffect, useState } from 'react'
import { api } from '../api'
import type { ScoreExplanation as ScoreExplanationType } from '../types'

interface Props {
  sessionId: string
}

interface ScoreBarProps {
  label: string
  weight: number
  score: number
  color: string
}

function ScoreBar({ label, weight, score, color }: ScoreBarProps) {
  // scores come from backend already in [0, 100] range
  const pct = Math.min(100, Math.max(0, Math.round(score)))
  return (
    <div style={{ marginBottom: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
        <span style={{ color: '#f1f5f9', fontSize: 14 }}>
          {label} <span style={{ color: '#64748b', fontSize: 12 }}>({Math.round(weight * 100)}% weight)</span>
        </span>
        <span style={{ color, fontWeight: 700, fontSize: 14 }}>{pct}%</span>
      </div>
      <div style={{ background: '#334155', borderRadius: 4, height: 8, overflow: 'hidden' }}>
        <div
          style={{
            width: `${pct}%`,
            height: '100%',
            background: color,
            borderRadius: 4,
            transition: 'width 0.6s ease',
          }}
        />
      </div>
    </div>
  )
}

export default function ScoreExplanation({ sessionId }: Props) {
  const [data, setData] = useState<ScoreExplanationType | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.getScoreExplanation(sessionId)
      .then(setData)
      .catch(err => setError(err.message || 'Failed to load score explanation.'))
      .finally(() => setLoading(false))
  }, [sessionId])

  if (loading) return <p style={{ color: '#94a3b8' }}>Loading score breakdown...</p>
  if (error) return <p style={{ color: '#f87171' }}>{error}</p>
  if (!data) return null

  return (
    <div>
      <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 10, padding: '20px', marginBottom: 20 }}>
        <h3 style={{ color: '#f1f5f9', fontSize: 15, fontWeight: 600, marginTop: 0, marginBottom: 18 }}>Score Breakdown</h3>
        <ScoreBar label="Keyword Match" weight={data.keyword_score_weight} score={data.keyword_score} color="#0284c7" />
        <ScoreBar label="Semantic Similarity" weight={data.embedding_score_weight} score={data.embedding_score} color="#7c3aed" />
        <ScoreBar label="LLM Assessment" weight={data.llm_score_weight} score={data.llm_score} color="#059669" />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 20 }}>
        <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 10, padding: '16px' }}>
          <h4 style={{ color: '#4ade80', fontSize: 13, fontWeight: 600, marginTop: 0, marginBottom: 10 }}>
            ✅ Matched Keywords ({data.matched_keywords.length})
          </h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {data.matched_keywords.map(kw => (
              <span key={kw} style={{ background: '#052e16', color: '#4ade80', border: '1px solid #16a34a', borderRadius: 6, padding: '3px 8px', fontSize: 12 }}>
                {kw}
              </span>
            ))}
          </div>
        </div>
        <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 10, padding: '16px' }}>
          <h4 style={{ color: '#f87171', fontSize: 13, fontWeight: 600, marginTop: 0, marginBottom: 10 }}>
            ❌ Missing Keywords ({data.missing_keywords.length})
          </h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {data.missing_keywords.map(kw => (
              <span key={kw} style={{ background: '#2d0a0a', color: '#f87171', border: '1px solid #dc2626', borderRadius: 6, padding: '3px 8px', fontSize: 12 }}>
                {kw}
              </span>
            ))}
          </div>
        </div>
      </div>

      {data.explanation && (
        <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 10, padding: '16px' }}>
          <h4 style={{ color: '#f1f5f9', fontSize: 13, fontWeight: 600, marginTop: 0, marginBottom: 8 }}>AI Explanation</h4>
          <p style={{ color: '#94a3b8', fontSize: 14, lineHeight: 1.6, margin: 0 }}>{data.explanation}</p>
        </div>
      )}
    </div>
  )
}
