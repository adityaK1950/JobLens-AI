import type { GapAnalysisResult } from '../types'

interface Props {
  data: GapAnalysisResult
  matchedKeywords: string[]
}

export default function GapAnalysis({ data }: Props) {
  const hasAny =
    data.skills_you_have.length > 0 ||
    data.skills_to_learn.length > 0 ||
    data.skills_to_highlight.length > 0

  if (!hasAny) {
    return (
      <div style={{ textAlign: 'center', padding: '48px 16px', color: '#64748b' }}>
        <div style={{ fontSize: 40, marginBottom: 12 }}>📄</div>
        <p style={{ fontSize: 15, margin: 0 }}>Add your resume to get a personalized skills gap analysis.</p>
      </div>
    )
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

      {/* Skills to Learn — most important, shown first and larger */}
      {data.skills_to_learn.length > 0 && (
        <div style={{
          background: '#1e293b',
          border: '1px solid #dc2626',
          borderRadius: 12,
          overflow: 'hidden',
        }}>
          <div style={{
            background: 'linear-gradient(90deg, #2d0a0a, #1e293b)',
            padding: '14px 20px',
            borderBottom: '1px solid #7f1d1d',
            display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span style={{ fontSize: 18 }}>📚</span>
              <span style={{ color: '#f87171', fontWeight: 700, fontSize: 15 }}>Skills to Learn</span>
              <span style={{
                background: '#dc2626', color: '#fff',
                borderRadius: 10, padding: '1px 8px', fontSize: 11, fontWeight: 700,
              }}>{data.skills_to_learn.length}</span>
            </div>
            <span style={{ color: '#64748b', fontSize: 12 }}>Required by this role — prioritize these</span>
          </div>
          <div style={{ padding: '16px 20px', display: 'flex', flexWrap: 'wrap', gap: 10 }}>
            {data.skills_to_learn.map((skill, i) => (
              <div key={i} style={{
                background: '#2d0a0a',
                border: '1px solid #7f1d1d',
                borderRadius: 8,
                padding: '8px 14px',
                display: 'flex', alignItems: 'center', gap: 8,
              }}>
                <span style={{ color: '#f87171', fontSize: 13, fontWeight: 600 }}>{skill}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Bottom row: Skills You Have + Skills to Highlight */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>

        {/* Skills You Have */}
        <div style={{
          background: '#1e293b',
          border: '1px solid #16a34a',
          borderRadius: 12,
          overflow: 'hidden',
        }}>
          <div style={{
            background: 'linear-gradient(90deg, #052e16, #1e293b)',
            padding: '12px 16px',
            borderBottom: '1px solid #166534',
            display: 'flex', alignItems: 'center', gap: 8,
          }}>
            <span style={{ fontSize: 16 }}>✅</span>
            <span style={{ color: '#4ade80', fontWeight: 600, fontSize: 14 }}>Skills You Have</span>
            <span style={{
              background: '#16a34a', color: '#fff',
              borderRadius: 10, padding: '1px 7px', fontSize: 11, fontWeight: 700,
            }}>{data.skills_you_have.length}</span>
          </div>
          <div style={{ padding: '14px 16px', display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {data.skills_you_have.length === 0 ? (
              <span style={{ color: '#64748b', fontSize: 13 }}>Add your resume to see matched skills</span>
            ) : (
              data.skills_you_have.map((skill, i) => (
                <span key={i} style={{
                  background: '#052e16', color: '#4ade80',
                  border: '1px solid #16a34a',
                  borderRadius: 20, padding: '4px 12px', fontSize: 13,
                }}>{skill}</span>
              ))
            )}
          </div>
        </div>

        {/* Skills to Highlight */}
        <div style={{
          background: '#1e293b',
          border: '1px solid #2563eb',
          borderRadius: 12,
          overflow: 'hidden',
        }}>
          <div style={{
            background: 'linear-gradient(90deg, #0c1a3a, #1e293b)',
            padding: '12px 16px',
            borderBottom: '1px solid #1d4ed8',
            display: 'flex', alignItems: 'center', gap: 8,
          }}>
            <span style={{ fontSize: 16 }}>💡</span>
            <span style={{ color: '#60a5fa', fontWeight: 600, fontSize: 14 }}>Skills to Highlight</span>
            <span style={{
              background: '#2563eb', color: '#fff',
              borderRadius: 10, padding: '1px 7px', fontSize: 11, fontWeight: 700,
            }}>{data.skills_to_highlight.length}</span>
          </div>
          <div style={{ padding: '14px 16px', display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {data.skills_to_highlight.length === 0 ? (
              <span style={{ color: '#64748b', fontSize: 13 }}>No specific skills to highlight identified</span>
            ) : (
              data.skills_to_highlight.map((skill, i) => (
                <span key={i} style={{
                  background: '#0c1a3a', color: '#60a5fa',
                  border: '1px solid #2563eb',
                  borderRadius: 20, padding: '4px 12px', fontSize: 13,
                }}>{skill}</span>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Action tip */}
      <div style={{
        background: '#1c1a07',
        border: '1px solid #ca8a04',
        borderRadius: 10,
        padding: '12px 16px',
        display: 'flex', alignItems: 'flex-start', gap: 10,
      }}>
        <span style={{ fontSize: 16, flexShrink: 0 }}>⚡</span>
        <p style={{ color: '#fde68a', fontSize: 13, margin: 0, lineHeight: 1.6 }}>
          <strong>Quick tip:</strong> Focus on "Skills to Learn" first — these are the gaps between your profile and the job requirements. Check the Study Plan tab for a week-by-week learning roadmap.
        </p>
      </div>
    </div>
  )
}
