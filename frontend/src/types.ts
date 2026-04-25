// JobLens AI TypeScript types

export interface AnalyzeRequest {
  jd_text: string
  resume_text?: string | null
  job_title?: string | null
  company_name?: string | null
}

export interface AnalyzeResponse {
  session_id: string
  status: string
}

export interface SessionSummary {
  id: string
  job_title: string | null
  company_name: string | null
  match_score: number | null
  match_label: string | null
  status: string
  created_at: string
}

export interface GapAnalysisResult {
  skills_you_have: string[]
  skills_to_learn: string[]
  skills_to_highlight: string[]
}

export interface InterviewQuestion {
  question: string
  category: string
  difficulty: 'easy' | 'medium' | 'hard'
  ideal_answer_points: string[]
  tip: string
}

export interface TopicItem {
  topic: string
  priority: 'high' | 'medium' | 'low'
  estimated_hours: number
  resources: string[]
  why: string
}

export interface WeekItem {
  week: number
  focus: string
  topics: TopicItem[]
}

export interface ResumeBullet {
  section: string
  original: string | null
  improved_bullet: string
  why: string
}

export interface AnalysisSession {
  id: string
  created_at: string
  job_title: string | null
  company_name: string | null
  jd_text: string
  resume_text: string | null
  match_score: number | null
  match_label: string | null
  status: string
  error_message: string | null
  summary: string | null
  keyword_score: number | null
  embedding_score: number | null
  llm_score: number | null
  gap_analysis: GapAnalysisResult | null
  interview_questions: InterviewQuestion[] | null
  study_roadmap: WeekItem[] | null
  resume_bullets: ResumeBullet[] | null
  skill_match_keywords: string[]
}

export interface ScoreExplanation {
  session_id: string
  final_score: number
  keyword_score: number
  keyword_score_weight: number
  embedding_score: number
  embedding_score_weight: number
  llm_score: number
  llm_score_weight: number
  matched_keywords: string[]
  missing_keywords: string[]
  explanation: string
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ChatRequest {
  session_id: string
  question: string
}

export interface ChatResponse {
  answer: string
  session_id: string
}
