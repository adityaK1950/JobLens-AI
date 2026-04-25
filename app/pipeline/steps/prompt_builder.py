"""PromptBuilder: assemble the main LLM analysis prompt from JD, RAG context, and resume."""

from app.pipeline.resume_parser import ResumeStructure


class PromptBuilder:
    def build(
        self,
        jd_text: str,
        rag_chunks: dict,
        resume_structure: ResumeStructure | None,
        job_title: str | None,
        company_name: str | None,
    ) -> str:
        """Assemble the complete analysis prompt for the LLM.

        Includes top JD RAG chunks as context, resume structure if available,
        and instructs the LLM to return JSON matching AnalysisSchema.
        """
        jd_context = "\n\n".join(rag_chunks.get("jd_chunks", [])) or jd_text[:3000]

        resume_section = ""
        if resume_structure:
            skills = ", ".join(resume_structure.skills[:20]) if resume_structure.skills else "Not provided"
            experience_lines = (
                "\n".join(f"  - {e}" for e in resume_structure.experience[:5])
                if resume_structure.experience
                else "  Not provided"
            )
            education_lines = (
                "\n".join(f"  - {e}" for e in resume_structure.education[:3])
                if resume_structure.education
                else "  Not provided"
            )
            resume_section = f"""
CANDIDATE RESUME:
  Skills: {skills}
  Experience:
{experience_lines}
  Education:
{education_lines}
"""

        has_resume = resume_structure is not None
        title_hint = job_title or "extract from JD"
        company_hint = company_name or "extract from JD or use Unknown"

        return f"""You are JobLens AI, an expert career coach and interview preparation specialist.
Analyze the job description below{' and the candidate resume' if has_resume else ''} and return a comprehensive JSON prep kit.

JOB DESCRIPTION:
{jd_context}
{resume_section}
Return ONLY valid JSON (no markdown fences) matching this exact structure:
{{
  "job_title": "{title_hint}",
  "company_name": "{company_hint}",
  "jd_summary": "2-3 sentence summary of the role and key responsibilities",
  "llm_score": <float 0-100, null if no resume>,
  "match_score": null,
  "match_label": null,
  "key_requirements": ["requirement 1", "requirement 2", "requirement 3", "requirement 4", "requirement 5"],
  "quick_wins": ["action you can take today", "action for this week", "action before the interview"],
  "skill_match_keywords": ["keyword found in both JD and resume"],
  "gap_analysis": {{
    "skills_you_have": ["skill present in resume matching JD"],
    "skills_to_learn": ["skill required by JD but missing from resume"],
    "skills_to_highlight": ["skill in resume that is highly relevant to JD"]
  }},
  "interview_questions": [
    {{
      "question": "Tell me about your experience with X",
      "category": "technical",
      "difficulty": "medium",
      "ideal_answer_points": ["point 1", "point 2", "point 3"],
      "tip": "Focus on concrete examples with measurable outcomes"
    }},
    {{
      "question": "Describe a time you had to meet a tight deadline",
      "category": "behavioral",
      "difficulty": "medium",
      "ideal_answer_points": ["use STAR method", "quantify the outcome", "mention teamwork"],
      "tip": "Use the STAR method: Situation, Task, Action, Result"
    }},
    {{
      "question": "How would you handle a situation where requirements change mid-project?",
      "category": "situational",
      "difficulty": "medium",
      "ideal_answer_points": ["show adaptability", "communication approach", "prioritization"],
      "tip": "Demonstrate flexibility and stakeholder communication skills"
    }}
  ],
  "study_roadmap": [
    {{
      "week": 1,
      "focus": "Core technical skills — Day 1-2",
      "topics": [
        {{
          "topic": "Topic name",
          "priority": "high",
          "estimated_hours": 2.0,
          "resources": ["Resource 1", "Resource 2"],
          "why": "Why this topic matters for the role"
        }}
      ]
    }},
    {{
      "week": 2,
      "focus": "Domain skills — Day 3-4",
      "topics": [
        {{
          "topic": "Topic name",
          "priority": "medium",
          "estimated_hours": 1.5,
          "resources": ["Resource 1"],
          "why": "Why this topic matters"
        }}
      ]
    }},
    {{
      "week": 3,
      "focus": "Interview prep — Day 5-7",
      "topics": [
        {{
          "topic": "Mock interviews and practice",
          "priority": "high",
          "estimated_hours": 2.0,
          "resources": ["Glassdoor", "LeetCode"],
          "why": "Practice makes perfect"
        }}
      ]
    }}
  ],
  "resume_bullets": [
    {{
      "section": "Experience",
      "original": "Led a team project",
      "improved_bullet": "Led cross-functional team of 5 to deliver X project 2 weeks ahead of schedule, reducing costs by 15%",
      "why": "Quantified impact + action verb + relevant to JD requirement"
    }},
    {{
      "section": "Skills",
      "original": null,
      "improved_bullet": "Add keywords from JD that match your experience: e.g. 'Proficient in Power BI, SQL, and Advanced Excel for data analysis and reporting'",
      "why": "ATS systems scan for exact keyword matches from the job description"
    }},
    {{
      "section": "Summary",
      "original": null,
      "improved_bullet": "Data professional with X years of experience in [key JD skills], specializing in [role-specific area]",
      "why": "A tailored summary increases recruiter engagement in the first 6 seconds"
    }}
  ]
}}

Rules:
- difficulty must be exactly one of: "easy", "medium", "hard"
- priority must be exactly one of: "high", "medium", "low"
- llm_score is your assessment of how well the candidate matches (0-100), or null if no resume provided
- match_score and match_label must always be null (computed separately)
- interview_questions MUST contain at least 8 questions: minimum 3 technical, 3 behavioral, 2 situational — cover the most important topics from the JD
- study_roadmap MUST contain at least 3 entries using day ranges (e.g. "Day 1-2", "Day 3-4", "Day 5-7") — keep estimated_hours per topic under 3 hours so it's realistic for someone with a job
- resume_bullets: generate as many as needed based on the resume and JD — if resume provided, suggest improvements for each relevant experience bullet (minimum 3, maximum 8); if no resume, generate 3-5 generic but JD-specific suggestions covering Experience, Skills, and Summary sections
- Return ONLY the JSON object, no other text"""
