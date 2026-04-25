from typing import Literal
from pydantic import BaseModel
from datetime import datetime


class TopicItem(BaseModel):
    topic: str
    priority: Literal["high", "medium", "low"]
    estimated_hours: float
    resources: list[str]
    why: str


class WeekItem(BaseModel):
    week: int
    focus: str
    topics: list[TopicItem]


class InterviewQuestion(BaseModel):
    question: str
    category: str
    difficulty: Literal["easy", "medium", "hard"]
    ideal_answer_points: list[str]
    tip: str


class ResumeBullet(BaseModel):
    section: str
    original: str | None = None   # for before/after diff view
    improved_bullet: str
    why: str


class GapAnalysisResult(BaseModel):
    skills_you_have: list[str]
    skills_to_learn: list[str]
    skills_to_highlight: list[str]


class AnalysisSchema(BaseModel):
    job_title: str
    company_name: str
    jd_summary: str
    match_score: float | None = None
    match_label: str | None = None
    llm_score: float | None = None
    key_requirements: list[str]
    quick_wins: list[str]
    gap_analysis: GapAnalysisResult
    interview_questions: list[InterviewQuestion]
    study_roadmap: list[WeekItem]
    resume_bullets: list[ResumeBullet]
    skill_match_keywords: list[str] = []


class ScoreExplanation(BaseModel):
    session_id: str
    final_score: float
    keyword_score: float
    keyword_score_weight: float = 0.4
    embedding_score: float
    embedding_score_weight: float = 0.3
    llm_score: float
    llm_score_weight: float = 0.3
    matched_keywords: list[str]
    missing_keywords: list[str]
    explanation: str


class AnalyzeRequest(BaseModel):
    jd_text: str
    resume_text: str | None = None
    job_title: str | None = None
    company_name: str | None = None


class AnalyzeResponse(BaseModel):
    session_id: str
    status: str


class SessionSummary(BaseModel):
    id: str
    job_title: str | None
    company_name: str | None
    match_score: float | None
    match_label: str | None
    status: str
    created_at: datetime


class ChatRequest(BaseModel):
    session_id: str
    question: str


class ChatResponse(BaseModel):
    answer: str
    session_id: str
