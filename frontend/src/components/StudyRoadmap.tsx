import type { WeekItem } from '../types'

interface Props {
  roadmap: WeekItem[]
}

const priorityConfig = {
  high:   { color: '#f87171', bg: '#2d0a0a', border: '#dc2626', label: 'Must Do' },
  medium: { color: '#facc15', bg: '#1c1a07', border: '#ca8a04', label: 'Important' },
  low:    { color: '#94a3b8', bg: '#1a1f2e', border: '#475569', label: 'Nice to Have' },
}

const dayColors = [
  { accent: '#0284c7', bg: '#0c1a3a', border: '#1d4ed8' },
  { accent: '#7c3aed', bg: '#1e1b4b', border: '#5b21b6' },
  { accent: '#059669', bg: '#052e16', border: '#065f46' },
  { accent: '#d97706', bg: '#1c1007', border: '#92400e' },
  { accent: '#db2777', bg: '#2d0a1e', border: '#9d174d' },
]

function totalHours(topics: WeekItem['topics']) {
  return topics.reduce((sum, t) => sum + (t.estimated_hours || 0), 0)
}

export default function StudyRoadmap({ roadmap }: Props) {
  if (!roadmap.length) {
    return (
      <div style={{ textAlign: 'center', padding: '48px 16px', color: '#64748b' }}>
        <div style={{ fontSize: 40, marginBottom: 12 }}>📚</div>
        <p style={{ fontSize: 15, margin: 0 }}>No study plan available yet.</p>
      </div>
    )
  }

  const totalTime = roadmap.reduce((sum, w) => sum + totalHours(w.topics), 0)

  return (
    <div>
      {/* Summary bar */}
      <div style={{
        background: '#1e293b', border: '1px solid #334155',
        borderRadius: 10, padding: '14px 20px', marginBottom: 24,
        display: 'flex', alignItems: 'center', gap: 24, flexWrap: 'wrap',
      }}>
        <div>
          <div style={{ color: '#94a3b8', fontSize: 12, marginBottom: 2 }}>Total prep time</div>
          <div style={{ color: '#f1f5f9', fontSize: 20, fontWeight: 700 }}>{totalTime.toFixed(1)}h</div>
        </div>
        <div style={{ width: 1, height: 36, background: '#334155' }} />
        <div>
          <div style={{ color: '#94a3b8', fontSize: 12, marginBottom: 2 }}>Days covered</div>
          <div style={{ color: '#f1f5f9', fontSize: 20, fontWeight: 700 }}>{roadmap.length}</div>
        </div>
        <div style={{ width: 1, height: 36, background: '#334155' }} />
        <div>
          <div style={{ color: '#94a3b8', fontSize: 12, marginBottom: 2 }}>Topics</div>
          <div style={{ color: '#f1f5f9', fontSize: 20, fontWeight: 700 }}>
            {roadmap.reduce((sum, w) => sum + w.topics.length, 0)}
          </div>
        </div>
        <div style={{ marginLeft: 'auto' }}>
          <span style={{
            background: '#1c1a07', color: '#facc15',
            border: '1px solid #ca8a04', borderRadius: 20,
            padding: '5px 14px', fontSize: 12, fontWeight: 600,
          }}>
            ⚡ Realistic prep plan — fits around your schedule
          </span>
        </div>
      </div>

      {/* Timeline */}
      <div style={{ position: 'relative' }}>
        {/* Vertical line */}
        <div style={{
          position: 'absolute', left: 19, top: 0, bottom: 0,
          width: 2, background: '#1e293b', zIndex: 0,
        }} />

        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
          {roadmap.map((day, i) => {
            const c = dayColors[i % dayColors.length]
            const hrs = totalHours(day.topics)

            return (
              <div key={i} style={{ display: 'flex', gap: 16, position: 'relative', zIndex: 1 }}>
                {/* Day circle */}
                <div style={{
                  width: 40, height: 40, borderRadius: '50%',
                  background: c.bg, border: `2px solid ${c.accent}`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  flexShrink: 0, color: c.accent, fontWeight: 800, fontSize: 13,
                }}>
                  {i + 1}
                </div>

                {/* Card */}
                <div style={{
                  flex: 1, background: '#1e293b',
                  border: `1px solid ${c.border}`,
                  borderRadius: 12, overflow: 'hidden',
                }}>
                  {/* Header */}
                  <div style={{
                    padding: '12px 18px',
                    borderBottom: `1px solid ${c.border}`,
                    background: c.bg,
                    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                  }}>
                    <div>
                      <span style={{ color: c.accent, fontSize: 11, fontWeight: 600, textTransform: 'uppercase', letterSpacing: 1 }}>
                        {day.focus.includes('Day') ? day.focus : `Day ${day.week} — ${day.focus}`}
                      </span>
                    </div>
                    <span style={{ color: '#64748b', fontSize: 12 }}>⏱ {hrs.toFixed(1)}h total</span>
                  </div>

                  {/* Topics */}
                  <div style={{ padding: '14px 18px', display: 'flex', flexDirection: 'column', gap: 12 }}>
                    {day.topics.map((topic, j) => {
                      const p = priorityConfig[topic.priority] || priorityConfig.low
                      return (
                        <div key={j} style={{
                          background: '#0f172a', border: '1px solid #334155',
                          borderRadius: 8, padding: '12px 14px',
                        }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6, flexWrap: 'wrap' }}>
                            <span style={{ color: '#f1f5f9', fontWeight: 600, fontSize: 14 }}>{topic.topic}</span>
                            <span style={{
                              background: p.bg, color: p.color,
                              border: `1px solid ${p.border}`,
                              borderRadius: 20, padding: '2px 8px', fontSize: 11, fontWeight: 600,
                            }}>{p.label}</span>
                            <span style={{ color: '#475569', fontSize: 12, marginLeft: 'auto' }}>
                              {topic.estimated_hours}h
                            </span>
                          </div>

                          {topic.why && (
                            <p style={{ color: '#64748b', fontSize: 13, margin: '0 0 8px', lineHeight: 1.5 }}>
                              {topic.why}
                            </p>
                          )}

                          {topic.resources.length > 0 && (
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                              {topic.resources.map((r, k) => (
                                <span key={k} style={{
                                  background: '#1e293b', color: '#60a5fa',
                                  border: '1px solid #2563eb',
                                  borderRadius: 6, padding: '3px 10px', fontSize: 12,
                                }}>
                                  🔗 {r}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      )
                    })}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Footer tip */}
      <div style={{
        marginTop: 20, background: '#1c1a07',
        border: '1px solid #ca8a04', borderRadius: 10,
        padding: '12px 16px', display: 'flex', gap: 10,
      }}>
        <span style={{ fontSize: 16, flexShrink: 0 }}>💡</span>
        <p style={{ color: '#fde68a', fontSize: 13, margin: 0, lineHeight: 1.6 }}>
          <strong>Pro tip:</strong> Focus on "Must Do" topics first. Even 1-2 hours per day adds up fast. Use the Ask AI tab to get deeper explanations on any topic.
        </p>
      </div>
    </div>
  )
}
