import re
from dataclasses import dataclass, field
from app.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ResumeStructure:
    skills: list[str] = field(default_factory=list)
    experience: list[str] = field(default_factory=list)
    education: list[str] = field(default_factory=list)
    raw_chunks: list[str] = field(default_factory=list)
    extraction_method: str = "raw_fallback"


class ResumeParser:
    def __init__(self, llm_provider=None):
        self._llm = llm_provider  # optional, used for LLM fallback

    async def parse(self, resume_text: str, session_id: str) -> ResumeStructure:
        logger.info("Starting resume parsing", extra={"session_id": session_id})

        # Tier 1: rule-based
        result = self._rule_based(resume_text)
        if len(result.skills) >= 3 or result.experience:
            result.extraction_method = "rule_based"
            logger.info("Resume parsed via rule-based extraction", extra={"session_id": session_id})
            return result

        # Tier 2: LLM fallback
        if self._llm:
            try:
                result = await self._llm_extract(resume_text, session_id)
                result.extraction_method = "llm"
                logger.info("Resume parsed via LLM extraction", extra={"session_id": session_id})
                return result
            except Exception as exc:
                logger.warning(
                    "LLM resume extraction failed, using raw fallback: %s",
                    exc,
                    extra={"session_id": session_id},
                )

        # Tier 3: raw fallback
        result.extraction_method = "raw_fallback"
        logger.warning("Using raw text fallback for resume", extra={"session_id": session_id})
        return result

    def _rule_based(self, text: str) -> ResumeStructure:
        result = ResumeStructure()
        lines = text.split("\n")
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue
            lower = line.lower()
            if re.match(r"^(skills?|technical skills?|core competencies)[:\s]*$", lower):
                current_section = "skills"
            elif re.match(r"^(experience|work experience|employment)[:\s]*$", lower):
                current_section = "experience"
            elif re.match(r"^(education|academic background)[:\s]*$", lower):
                current_section = "education"
            elif current_section == "skills" and line.startswith(("-", "•", "*")):
                result.skills.extend(
                    [s.strip() for s in re.split(r"[,|]", line.lstrip("-•* ")) if s.strip()]
                )
            elif current_section == "skills" and "," in line:
                result.skills.extend([s.strip() for s in line.split(",") if s.strip()])
            elif current_section == "experience" and line.startswith(("-", "•", "*")):
                result.experience.append(line.lstrip("-•* "))
            elif current_section == "education":
                result.education.append(line)

        return result

    async def _llm_extract(self, resume_text: str, session_id: str) -> ResumeStructure:
        import json

        prompt = f"""Extract structured information from this resume. Return ONLY valid JSON:
{{"skills": ["skill1", "skill2"], "experience": ["job1 description", "job2 description"], "education": ["degree1"]}}

Resume:
{resume_text[:3000]}"""

        response = await self._llm.complete([{"role": "user", "content": prompt}])
        data = json.loads(response)
        return ResumeStructure(
            skills=data.get("skills", []),
            experience=data.get("experience", []),
            education=data.get("education", []),
        )
