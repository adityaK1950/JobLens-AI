import type {
  AnalyzeRequest, AnalyzeResponse, AnalysisSession,
  SessionSummary, ScoreExplanation, ChatRequest, ChatResponse
} from './types'

const BASE = import.meta.env.VITE_API_URL || ''
const TOKEN = import.meta.env.VITE_API_TOKEN || ''

function headers(): HeadersInit {
  const h: Record<string, string> = { 'Content-Type': 'application/json' }
  if (TOKEN) h['Authorization'] = `Bearer ${TOKEN}`
  return h
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { ...init, headers: headers() })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

export const api = {
  postAnalyze: (req: AnalyzeRequest) =>
    request<AnalyzeResponse>('/api/analysis/analyze', { method: 'POST', body: JSON.stringify(req) }),

  getSession: (id: string) =>
    request<AnalysisSession>(`/api/analysis/sessions/${id}`),

  getSessions: () =>
    request<SessionSummary[]>('/api/analysis/sessions'),

  getScoreExplanation: (id: string) =>
    request<ScoreExplanation>(`/api/analysis/sessions/${id}/score-explanation`),

  postChat: (req: ChatRequest) =>
    request<ChatResponse>('/api/analysis/chat', { method: 'POST', body: JSON.stringify(req) }),
}
