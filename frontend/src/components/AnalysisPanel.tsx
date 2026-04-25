import { useState } from 'react'
import type { AnalysisSession } from '../types'
import GapAnalysis from './GapAnalysis'
import InterviewPrep from './InterviewPrep'
import StudyRoadmap from './StudyRoadmap'
import ResumeBooster from './ResumeBooster'
import ScoreExplanation from './ScoreExplanation'
import ChatWindow from './ChatWindow'

interface Props {
  session: AnalysisSession
  onReset: () => void
}

type Tab = 'gap' | 'interview' | 'roadmap' | 'resume' | 'score' | 'chat'

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: 'gap',       label: 'Gap Analysis',    icon: '📊' },
  { id: 'interview', label: 'Interview Prep',  icon: '🎤' },
  { id: 'roadmap',   label: 'Study Plan',      icon: '📚' },
  { id: 'resume',    label: 'Resume Tips',     icon: '📝' },
  { id: 'score',     label: 'Score Breakdown', icon: '🔍' },
  { id: 'chat',      label: 'Ask AI',          icon: '💬' },
]

function scoreColor(score: number | null) {
  if (score === null) return '#94a3b8'
  if (score >= 80) return '#4ade80'
  if (score >= 65) return '#60a5fa'
  if (score >= 50) return '#facc15'
  return '#f87171'
}

function scoreBg(score: number | null) {
  if (score === null) return '#1e293b'
  if (score >= 80) return '#052e16'
  if (score >= 65) return '#0c1a3a'
  if (score >= 50) return '#1c1a07'
  return '#2d0a0a'
}

export default function AnalysisPanel({ session, onReset }: Props) {
  const [activeTab, setActiveTab] = useState<Tab>('interview')

  const score = session.match_score !== null ? Math.round(session.match_score) : null
  const color = scoreColor(session.match_score)
  const bg = scoreBg(session.match_score)

  return (
    <div style={{ flex: 1, overflowY: 'auto' }}>
      {/* Score card */}
      <div style={{
        background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
        borderBottom: '1px solid #334155',
        padding: '24px 32px',
      }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 24, flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
              <h2 style={{ color: '#f1f5f9', fontSize: 22, fontWeight: 700, margin: 0 }}>
                {session.job_title || 'Job Analysis'}
              </h2>
            </div>
            {session.company_name && session.company_name !== 'Unknown' && (
              <p style={{ color: '#60a5fa', fontSize: 14, margin: '0 0 10px', fontWeight: 500 }}>
                🏢 {session.company_name}
              </p>
            )}
            {session.summary && (
              <p style={{ color: '#94a3b8', fontSize: 14, margin: 0, lineHeight: 1.7, maxWidth: 640 }}>
                {session.summary}
              </p>
            )}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 20, flexShrink: 0 }}>
            {score !== null && (
              <div style={{
                background: bg,
                border: `2px solid ${color}`,
                borderRadius: 16,
                padding: '16px 24px',
                textAlign: 'center',
                minWidth: 120,
              }}>
                <div style={{ fontSize: 44, fontWeight: 800, color, lineHeight: 1 }}>{score}%</div>
                {session.match_label && (
                  <div style={{ color, fontSize: 12, fontWeight: 600, marginTop: 6 }}>
                    {session.match_label}
                  </div>
                )}
              </div>
            )}
            <button
              onClick={onReset}
              style={{
                background: 'transparent',
                color: '#94a3b8',
                border: '1px solid #334155',
                borderRadius: 8,
                padding: '8px 16px',
                fontSize: 13,
                cursor: 'pointer',
                whiteSpace: 'nowrap',
              }}
            >
              + New Analysis
            </button>
          </div>
        </div>

        {/* Quick wins */}
        {session.skill_match_keywords && session.skill_match_keywords.length > 0 && (
          <div style={{ marginTop: 16, paddingTop: 16, borderTop: '1px solid #1e293b' }}>
            <span style={{ color: '#facc15', fontSize: 12, fontWeight: 600, marginRight: 10 }}>⚡ Matched Skills:</span>
            <span style={{ display: 'inline-flex', flexWrap: 'wrap', gap: 6 }}>
              {session.skill_match_keywords.slice(0, 12).map(kw => (
                <span key={kw} style={{
                  background: '#1c1a07', color: '#facc15',
                  border: '1px solid #ca8a04', borderRadius: 20,
                  padding: '2px 10px', fontSize: 12,
                }}>{kw}</span>
              ))}
            </span>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div style={{
        display: 'flex', gap: 0,
        borderBottom: '1px solid #334155',
        background: '#0f172a',
        overflowX: 'auto',
        padding: '0 24px',
      }}>
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              background: 'none', border: 'none',
              borderBottom: activeTab === tab.id ? '2px solid #0284c7' : '2px solid transparent',
              color: activeTab === tab.id ? '#0284c7' : '#64748b',
              padding: '14px 18px',
              fontSize: 13,
              fontWeight: activeTab === tab.id ? 600 : 400,
              cursor: 'pointer',
              whiteSpace: 'nowrap',
              display: 'flex', alignItems: 'center', gap: 6,
              transition: 'color 0.15s',
            }}
          >
            <span>{tab.icon}</span>
            {tab.label}
            {tab.id === 'interview' && session.interview_questions && (
              <span style={{
                background: '#0284c7', color: '#fff',
                borderRadius: 10, padding: '1px 7px', fontSize: 11, fontWeight: 700,
              }}>
                {session.interview_questions.length}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div style={{ padding: '24px 32px' }}>
        {activeTab === 'gap' && (
          session.gap_analysis
            ? <GapAnalysis data={session.gap_analysis} matchedKeywords={session.skill_match_keywords || []} />
            : <p style={{ color: '#64748b' }}>No gap analysis available. Try adding your resume for personalized results.</p>
        )}

        {activeTab === 'interview' && (
          <div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
              <div>
                <h3 style={{ color: '#f1f5f9', fontSize: 16, fontWeight: 600, margin: '0 0 4px' }}>Interview Questions</h3>
                <p style={{ color: '#64748b', fontSize: 13, margin: 0 }}>
                  {session.interview_questions?.length || 0} questions predicted based on the job description
                </p>
              </div>
            </div>
            <InterviewPrep questions={session.interview_questions || []} />
          </div>
        )}

        {activeTab === 'roadmap' && (
          <StudyRoadmap roadmap={session.study_roadmap || []} />
        )}

        {activeTab === 'resume' && (
          <ResumeBooster bullets={session.resume_bullets || []} />
        )}

        {activeTab === 'score' && (
          <ScoreExplanation sessionId={session.id} />
        )}

        {activeTab === 'chat' && (
          <div style={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 12, overflow: 'hidden' }}>
            <ChatWindow sessionId={session.id} jobTitle={session.job_title} />
          </div>
        )}
      </div>
    </div>
  )
}
