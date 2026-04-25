import { useState } from 'react'
import type { ResumeBullet } from '../types'

interface Props {
  bullets: ResumeBullet[]
}

const sectionColors: Record<string, { color: string; bg: string; border: string }> = {
  Experience: { color: '#60a5fa', bg: '#0c1a3a', border: '#2563eb' },
  Skills:     { color: '#4ade80', bg: '#052e16', border: '#16a34a' },
  Summary:    { color: '#a78bfa', bg: '#1e1b4b', border: '#7c3aed' },
  Education:  { color: '#fb923c', bg: '#1c1007', border: '#ea580c' },
}

function getSectionStyle(section: string) {
  return sectionColors[section] || { color: '#94a3b8', bg: '#1e293b', border: '#475569' }
}

export default function ResumeBooster({ bullets }: Props) {
  const [copied, setCopied] = useState<number | null>(null)

  async function handleCopy(text: string, i: number) {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(i)
      setTimeout(() => setCopied(null), 2000)
    } catch { /* ignore */ }
  }

  if (!bullets.length) {
    return (
      <div style={{ textAlign: 'center', padding: '48px 16px', color: '#64748b' }}>
        <div style={{ fontSize: 40, marginBottom: 12 }}>📝</div>
        <p style={{ fontSize: 15, margin: 0 }}>No resume suggestions available.</p>
      </div>
    )
  }

  // Group by section
  const grouped = bullets.reduce<Record<string, ResumeBullet[]>>((acc, b) => {
    const key = b.section || 'Other'
    if (!acc[key]) acc[key] = []
    acc[key].push(b)
    return acc
  }, {})

  return (
    <div>
      {/* Header */}
      <div style={{
        background: '#1e293b', border: '1px solid #334155',
        borderRadius: 10, padding: '14px 20px', marginBottom: 24,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12,
      }}>
        <div>
          <p style={{ color: '#f1f5f9', fontWeight: 600, fontSize: 15, margin: '0 0 4px' }}>
            ✨ {bullets.length} Resume Improvement{bullets.length !== 1 ? 's' : ''}
          </p>
          <p style={{ color: '#64748b', fontSize: 13, margin: 0 }}>
            Tailored to this specific job description — click Copy to use any suggestion
          </p>
        </div>
        <span style={{
          background: '#1c1a07', color: '#facc15',
          border: '1px solid #ca8a04', borderRadius: 20,
          padding: '5px 14px', fontSize: 12, fontWeight: 600,
        }}>
          💡 ATS-optimized suggestions
        </span>
      </div>

      {/* Grouped by section */}
      {Object.entries(grouped).map(([section, items]) => {
        const sc = getSectionStyle(section)
        return (
          <div key={section} style={{ marginBottom: 24 }}>
            {/* Section header */}
            <div style={{
              display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12,
            }}>
              <div style={{
                background: sc.bg, border: `1px solid ${sc.border}`,
                borderRadius: 8, padding: '4px 14px',
                color: sc.color, fontSize: 13, fontWeight: 700,
              }}>
                {section}
              </div>
              <div style={{ flex: 1, height: 1, background: '#1e293b' }} />
              <span style={{ color: '#475569', fontSize: 12 }}>{items.length} suggestion{items.length !== 1 ? 's' : ''}</span>
            </div>

            {/* Bullets */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {items.map((bullet, i) => {
                const globalIdx = bullets.indexOf(bullet)
                return (
                  <div key={i} style={{
                    background: '#1e293b', border: '1px solid #334155',
                    borderRadius: 10, overflow: 'hidden',
                  }}>
                    {/* Before → After */}
                    <div style={{ padding: '14px 16px' }}>
                      {bullet.original ? (
                        <>
                          <div style={{
                            background: '#2d0a0a', border: '1px solid #7f1d1d',
                            borderRadius: 8, padding: '10px 14px', marginBottom: 8,
                          }}>
                            <div style={{ color: '#64748b', fontSize: 11, fontWeight: 600, marginBottom: 4, textTransform: 'uppercase', letterSpacing: 0.5 }}>Before</div>
                            <p style={{ color: '#f87171', fontSize: 13, margin: 0, lineHeight: 1.6, textDecoration: 'line-through', opacity: 0.8 }}>
                              {bullet.original}
                            </p>
                          </div>
                          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 8 }}>
                            <span style={{ color: '#4ade80', fontSize: 18 }}>↓</span>
                          </div>
                        </>
                      ) : null}

                      <div style={{
                        background: '#052e16', border: '1px solid #16a34a',
                        borderRadius: 8, padding: '10px 14px',
                      }}>
                        {bullet.original && (
                          <div style={{ color: '#64748b', fontSize: 11, fontWeight: 600, marginBottom: 4, textTransform: 'uppercase', letterSpacing: 0.5 }}>After</div>
                        )}
                        <p style={{ color: '#4ade80', fontSize: 13, margin: 0, lineHeight: 1.6 }}>
                          {bullet.improved_bullet}
                        </p>
                      </div>
                    </div>

                    {/* Footer: why + copy */}
                    <div style={{
                      borderTop: '1px solid #334155',
                      padding: '10px 16px',
                      display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12,
                      background: '#0f172a',
                    }}>
                      <p style={{ color: '#64748b', fontSize: 12, margin: 0, lineHeight: 1.5, flex: 1 }}>
                        💡 {bullet.why}
                      </p>
                      <button
                        onClick={() => handleCopy(bullet.improved_bullet, globalIdx)}
                        style={{
                          background: copied === globalIdx ? '#052e16' : '#1e3a5f',
                          color: copied === globalIdx ? '#4ade80' : '#60a5fa',
                          border: `1px solid ${copied === globalIdx ? '#16a34a' : '#2563eb'}`,
                          borderRadius: 6, padding: '5px 14px',
                          fontSize: 12, cursor: 'pointer', flexShrink: 0,
                          transition: 'all 0.2s', fontWeight: 500,
                        }}
                      >
                        {copied === globalIdx ? '✓ Copied' : '📋 Copy'}
                      </button>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )
      })}

      {/* Footer tip */}
      <div style={{
        background: '#1c1a07', border: '1px solid #ca8a04',
        borderRadius: 10, padding: '12px 16px',
        display: 'flex', gap: 10,
      }}>
        <span style={{ fontSize: 16, flexShrink: 0 }}>🎯</span>
        <p style={{ color: '#fde68a', fontSize: 13, margin: 0, lineHeight: 1.6 }}>
          <strong>Pro tip:</strong> Copy the improved bullets directly into your resume. The more your resume mirrors the job description language, the better your ATS score.
        </p>
      </div>
    </div>
  )
}
