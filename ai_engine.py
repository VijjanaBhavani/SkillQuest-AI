"""Google Gemini API integration with deterministic fallbacks for SkillQuest AI."""

from __future__ import annotations

import io
import json
import os
import re
import textwrap
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field

from jd_data import (
    ALL_CANONICAL_SKILLS,
    BEYOND_SKILLS_VAULT,
    COMPANY_METADATA,
    FALLBACK_INTERVIEW_BANK,
    GENERAL_COMPANY_MODE,
    ROLES,
    SKILL_CATALOG,
    get_weightages,
)

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None  # type: ignore[assignment]


def _load_env_file() -> None:
    """Load .env from project root without failing if python-dotenv is absent."""
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        return
    try:
        from dotenv import load_dotenv

        load_dotenv(dotenv_path=env_path, override=False)
        return
    except ImportError:
        pass

    for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, val = stripped.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def get_gemini_api_key() -> Optional[str]:
    """Return a usable GEMINI_API_KEY from environment/.env, or None if unset/placeholder."""
    _load_env_file()
    key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not key or key.lower() in {"your_api_key_here", "replace_me", "none", "null"}:
        return None
    return key


def is_gemini_configured() -> bool:
    """Check whether a non-placeholder Gemini API key and SDK are available."""
    if not get_gemini_api_key():
        return False
    try:
        from google import genai  # noqa: F401
        return True
    except ImportError:
        return False


def _get_client():
    """Instantiate Google GenAI client if configured."""
    api_key = get_gemini_api_key()
    if not api_key:
        return None
    try:
        from google import genai

        return genai.Client(api_key=api_key)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Pydantic Schemas for Gemini Structured Outputs
# ---------------------------------------------------------------------------


class SkillAssessmentItem(BaseModel):
    skill: str = Field(description="Canonical skill name from the provided list")
    proficiency: float = Field(
        ge=0.0,
        le=1.0,
        description="Estimated proficiency 0.0 to 1.0 based on project/work evidence",
    )


class ParsedResumeSchema(BaseModel):
    full_name: str = ""
    email: str = ""
    phone: str = ""
    github_url: str = ""
    linkedin_url: str = ""
    education_summary: str = ""
    projects_summary: str = ""
    skills: List[SkillAssessmentItem] = Field(default_factory=list)


class BossQuestionSchema(BaseModel):
    focus_skill: str
    question_type: str = Field(description="Technical or Behavioral+Technical")
    question: str
    hint: str
    model_answer: str
    key_concepts: List[str] = Field(default_factory=list)


class BossEvaluationSchema(BaseModel):
    score: int = Field(ge=0, le=10)
    what_was_good: str
    what_was_missing: str
    study_hint: str
    model_answer: str


# ---------------------------------------------------------------------------
# PDF Extraction & Resume Parsing
# ---------------------------------------------------------------------------


def extract_pdf_text(file_bytes: bytes) -> Tuple[str, Optional[str]]:
    """Extract text from uploaded PDF bytes using pypdf."""
    if PdfReader is None:
        return "", "pypdf is not installed. Run `pip install pypdf`."
    if not file_bytes:
        return "", "Uploaded PDF is empty."
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        if getattr(reader, "is_encrypted", False):
            try:
                reader.decrypt("")
            except Exception:
                return "", "PDF is password-protected. Please upload an unlocked PDF."
        pages = []
        for page in reader.pages:
            txt = page.extract_text() or ""
            if txt.strip():
                pages.append(txt.strip())
        combined = "\n\n".join(pages).strip()
        if not combined:
            return "", "Could not extract selectable text from this PDF (it may be a scanned image)."
        return combined, None
    except Exception as exc:
        return "", f"Could not read PDF: {exc}"


def _keyword_matches(text_lower: str, alias: str) -> bool:
    """Match an alias cleanly with non-alphanumeric boundaries (handles C++, C#, etc.)."""
    pattern = rf"(?:^|[^a-z0-9_]){re.escape(alias.lower())}(?:$|[^a-z0-9_])"
    return bool(re.search(pattern, text_lower))


def deterministic_parse_resume(raw_text: str) -> Dict[str, Any]:
    """Rule-based extraction of contact info, summaries, and canonical skills."""
    text = (raw_text or "").strip()
    text_lower = text.lower()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    # Name heuristic: first clean line without email/url/numbers
    full_name = ""
    for ln in lines[:5]:
        if "@" not in ln and "http" not in ln.lower() and not re.search(r"\d{4,}", ln):
            cleaned = re.sub(r"[^A-Za-z .'-]", "", ln).strip()
            if 2 <= len(cleaned.split()) <= 5:
                full_name = cleaned.title() if cleaned.isupper() else cleaned
                break

    email_m = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    email = email_m.group(0) if email_m else ""

    # Extract 10-digit phone (handles +91 or spaces/dashes gracefully)
    phone_m = re.search(r"(?:\+?91[\s-]?)?([6-9]\d{9}|\d{10})\b", re.sub(r"[\s()-]", "", text))
    phone = phone_m.group(1) if phone_m else ""

    gh_m = re.search(r"https?://(?:www\.)?github\.com/[A-Za-z0-9_.-]+", text, re.IGNORECASE)
    github_url = gh_m.group(0) if gh_m else ""
    if github_url.startswith("http://"):
        github_url = "https://" + github_url[7:]

    li_m = re.search(
        r"https?://(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+/?",
        text,
        re.IGNORECASE,
    )
    linkedin_url = li_m.group(0) if li_m else ""
    if linkedin_url.startswith("http://"):
        linkedin_url = "https://" + linkedin_url[7:]

    edu_lines = [
        ln for ln in lines
        if any(k in ln.lower() for k in ("b.tech", "b.e", "b.sc", "m.tech", "mca", "bca", "university", "college", "cgpa", "gpa", "degree"))
    ]
    education_summary = " | ".join(edu_lines[:3])

    proj_lines = []
    in_proj = False
    for ln in lines:
        low = ln.lower()
        if any(h in low for h in ("project", "experience", "internship")):
            in_proj = True
        elif any(h in low for h in ("education", "achievement", "certification", "extracurricular")):
            in_proj = False
        if in_proj and not low.startswith(("projects", "experience")):
            proj_lines.append(ln)
    projects_summary = "\n".join(proj_lines[:8])

    # Skill matching with evidence-weighted proficiency
    matched_skills: List[str] = []
    skill_levels: Dict[str, float] = {}
    project_context_lower = projects_summary.lower()

    for skill, meta in SKILL_CATALOG.items():
        hits = 0
        for alias in meta["aliases"]:
            if _keyword_matches(text_lower, alias):
                hits += 1
        if hits > 0:
            in_projects = any(_keyword_matches(project_context_lower, a) for a in meta["aliases"])
            prof = 0.78
            if hits >= 2:
                prof += 0.06
            if in_projects:
                prof += 0.07
            skill_levels[skill] = round(min(0.95, prof), 2)
            matched_skills.append(skill)

    return {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "github_url": github_url,
        "linkedin_url": linkedin_url,
        "education_summary": education_summary,
        "projects_summary": projects_summary,
        "skills": matched_skills,
        "skill_levels": skill_levels,
        "ai_mode": "Deterministic Engine",
    }


def parse_resume_with_ai(raw_text: str) -> Dict[str, Any]:
    """Parse resume via Gemini structured JSON, with seamless deterministic fallback."""
    fallback = deterministic_parse_resume(raw_text)
    client = _get_client()
    if client is None or not raw_text.strip():
        return fallback

    try:
        from google.genai import types

        canonical_list = ", ".join(ALL_CANONICAL_SKILLS)
        prompt = (
            "You are an expert technical recruiter parsing a college student resume.\n"
            f"Map any detected technical skills ONLY to these canonical names: [{canonical_list}].\n"
            "Assign proficiency between 0.55 (basic/listed only) and 0.95 (strong project/internship evidence).\n"
            "Extract contact details, education_summary, and projects_summary accurately without inventing details.\n\n"
            f"RESUME TEXT:\n{raw_text[:12000]}"
        )
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ParsedResumeSchema,
                temperature=0.1,
            ),
        )
        parsed = ParsedResumeSchema.model_validate_json(response.text)

        valid_set = set(ALL_CANONICAL_SKILLS)
        skill_levels: Dict[str, float] = dict(fallback["skill_levels"])
        for item in parsed.skills:
            if item.skill in valid_set:
                skill_levels[item.skill] = round(
                    max(skill_levels.get(item.skill, 0.0), min(0.98, max(0.5, float(item.proficiency)))),
                    2,
                )

        skills = [s for s in ALL_CANONICAL_SKILLS if s in skill_levels]
        return {
            "full_name": parsed.full_name or fallback["full_name"],
            "email": parsed.email or fallback["email"],
            "phone": parsed.phone or fallback["phone"],
            "github_url": parsed.github_url or fallback["github_url"],
            "linkedin_url": parsed.linkedin_url or fallback["linkedin_url"],
            "education_summary": parsed.education_summary or fallback["education_summary"],
            "projects_summary": parsed.projects_summary or fallback["projects_summary"],
            "skills": skills,
            "skill_levels": skill_levels,
            "ai_mode": "Gemini AI",
        }
    except Exception:
        return fallback


# ---------------------------------------------------------------------------
# Deterministic Role & Company Scoring Engine
# ---------------------------------------------------------------------------


def score_role_readiness(
    skill_levels: Dict[str, float],
    role: str,
    company: str,
    completed_quest_skills: Optional[List[str]] = None,
    boss_defeats: int = 0,
) -> Dict[str, Any]:
    """Calculate exact JD-weighted readiness score and per-skill gap breakdown."""
    weights = get_weightages(role, company)
    completed_set = set(completed_quest_skills or [])

    breakdown: List[Dict[str, Any]] = []
    earned_total = 0.0
    missing_skills: List[str] = []
    weak_skills: List[str] = []
    strong_skills: List[str] = []

    for skill, jd_weight in sorted(weights.items(), key=lambda x: (-x[1], x[0])):
        base_prof = float(skill_levels.get(skill, 0.0))
        if skill in completed_set:
            proficiency = 1.0
        else:
            proficiency = max(0.0, min(1.0, base_prof))

        earned = round(jd_weight * proficiency, 2)
        earned_total += earned

        if proficiency >= 0.85:
            status = "Mastered"
            strong_skills.append(skill)
        elif proficiency > 0.0:
            status = "Developing"
            weak_skills.append(skill)
        else:
            status = "Missing"
            missing_skills.append(skill)

        breakdown.append(
            {
                "skill": skill,
                "jd_weight": jd_weight,
                "proficiency_pct": int(round(proficiency * 100)),
                "earned_weight": round(earned, 1),
                "gap_weight": round(jd_weight - earned, 1),
                "status": status,
                "quest_completed": skill in completed_set,
            }
        )

    boss_bonus = min(15.0, float(max(0, boss_defeats)) * 5.0)
    total_readiness = round(min(100.0, earned_total + boss_bonus), 1)

    return {
        "role": role,
        "company": company,
        "readiness_score": total_readiness,
        "base_readiness": round(earned_total, 1),
        "boss_bonus": boss_bonus,
        "skill_breakdown": breakdown,
        "missing_skills": missing_skills,
        "weak_skills": weak_skills,
        "strong_skills": strong_skills,
    }


def rank_best_fit_roles(
    skill_levels: Dict[str, float],
    company: str = GENERAL_COMPANY_MODE,
    completed_quest_skills: Optional[List[str]] = None,
    boss_defeats: int = 0,
) -> List[Dict[str, Any]]:
    """Rank all roles by match score against current student skills."""
    ranked: List[Dict[str, Any]] = []
    for role in ROLES:
        res = score_role_readiness(
            skill_levels=skill_levels,
            role=role,
            company=company,
            completed_quest_skills=completed_quest_skills,
            boss_defeats=boss_defeats,
        )
        matched_count = sum(1 for item in res["skill_breakdown"] if item["proficiency_pct"] > 0)
        total_req = len(res["skill_breakdown"])
        ranked.append(
            {
                "role": role,
                "fit_score": res["readiness_score"],
                "matched_count": matched_count,
                "total_required": total_req,
                "top_gaps": [
                    item["skill"]
                    for item in res["skill_breakdown"]
                    if item["status"] != "Mastered"
                ][:2],
            }
        )
    ranked.sort(key=lambda r: (-r["fit_score"], -r["matched_count"], r["role"]))
    return ranked


def get_interview_probability_badge(readiness_score: float) -> Tuple[str, str]:
    """Return honest interview-chance badge vs industry student baseline (42%)."""
    delta = int(round(readiness_score - 42.0))
    if delta >= 15:
        return f"Interview Chances: +{delta}% above baseline", "#10B981"
    if delta >= 0:
        return f"Interview Chances: +{delta}% above baseline", "#F59E0B"
    return f"Interview Chances: {delta}% vs baseline (Build Quests)", "#EF4444"


# ---------------------------------------------------------------------------
# Time-Aware Roadmap Generator (Quest Map)
# ---------------------------------------------------------------------------


def generate_quest_roadmap(
    skill_levels: Dict[str, float],
    role: str,
    company: str,
    prep_time: str,
    completed_quest_skills: Optional[List[str]] = None,
) -> Tuple[str, List[Dict[str, Any]]]:
    """Generate a prioritized, time-aware quest list ready for SQLite persistence."""
    analysis = score_role_readiness(
        skill_levels=skill_levels,
        role=role,
        company=company,
        completed_quest_skills=completed_quest_skills,
    )
    is_sprint = prep_time in {"3 Months", "6 Months"}
    prep_mode = "Survival Sprint Mode" if is_sprint else "Legend Mastery Mode"

    # Prioritize missing skills first (highest JD weightage first), then developing skills
    candidates = [
        item
        for item in analysis["skill_breakdown"]
        if item["proficiency_pct"] < 95
    ]
    candidates.sort(key=lambda x: (0 if x["proficiency_pct"] == 0 else 1, -x["jd_weight"], x["proficiency_pct"]))

    quests: List[Dict[str, Any]] = []
    if is_sprint:
        # Survival Sprint Mode: Filter strictly to High-Weightage Core Skills + Quick-Win Projects
        core_filtered = [
            c for c in candidates
            if c["jd_weight"] >= 10 or SKILL_CATALOG[c["skill"]]["mode_tag"] == "sprint"
        ]
        selected = (core_filtered or candidates)[:5]
        for item in selected:
            skill = item["skill"]
            meta = SKILL_CATALOG[skill]
            status_tag = "Unlock Gap" if item["proficiency_pct"] == 0 else "Sharpen Core"
            quests.append(
                {
                    "skill_name": skill,
                    "jd_weight": item["jd_weight"],
                    "xp_reward": 100,
                    "quest_title": f"[Sprint • {status_tag}] {skill}",
                    "quest_description": (
                        f"Quick-Win Mission (~{max(8, meta['estimated_hours'] // 2)}h): "
                        f"{meta['quick_win_project']}"
                    ),
                    "resource_title": meta["resource_title"],
                    "resource_url": meta["resource_url"],
                }
            )
    else:
        # Legend Mastery Mode: All missing/developing skills + Deep Mastery + Open Source + Hackathons + System Design
        for item in candidates:
            skill = item["skill"]
            meta = SKILL_CATALOG[skill]
            quests.append(
                {
                    "skill_name": skill,
                    "jd_weight": item["jd_weight"],
                    "xp_reward": meta.get("xp_reward", 100),
                    "quest_title": f"[Deep Mastery] {skill}",
                    "quest_description": (
                        f"Mastery Track (~{meta['estimated_hours']}h): {meta['deep_mastery_task']}"
                    ),
                    "resource_title": meta["resource_title"],
                    "resource_url": meta["resource_url"],
                }
            )

        # Ensure Legend Mastery Mode explicitly includes System Design, Open Source, & Hackathon quests
        existing_skills = {q["skill_name"] for q in quests}
        if "System Design & Architecture" not in existing_skills:
            sd_meta = SKILL_CATALOG["System Design & Architecture"]
            quests.append(
                {
                    "skill_name": "System Design & Architecture",
                    "jd_weight": analysis["skill_breakdown"][0]["jd_weight"] if role == ROLES[0] else 12,
                    "xp_reward": 120,
                    "quest_title": "[Legend Track] System Design & Scalability Architecture",
                    "quest_description": sd_meta["deep_mastery_task"],
                    "resource_title": sd_meta["resource_title"],
                    "resource_url": sd_meta["resource_url"],
                }
            )

        vault_items = BEYOND_SKILLS_VAULT.get(role, BEYOND_SKILLS_VAULT[ROLES[0]])
        top_hack = vault_items[0]
        quests.append(
            {
                "skill_name": f"Hackathon & Open Source ({role.split()[0]})",
                "jd_weight": 10,
                "xp_reward": 150,
                "quest_title": f"[Legend Milestone] {top_hack['title']} + Open Source PR",
                "quest_description": (
                    f"Ship a competitive team project at {top_hack['title']} and merge 2+ meaningful GitHub Open Source PRs."
                ),
                "resource_title": top_hack["title"],
                "resource_url": top_hack["url"],
            }
        )

    # Guarantee at least 1 capstone quest if student already mastered 100% of JD skills
    if not quests:
        top_skill = analysis["skill_breakdown"][0]["skill"]
        meta = SKILL_CATALOG[top_skill]
        quests.append(
            {
                "skill_name": top_skill,
                "jd_weight": analysis["skill_breakdown"][0]["jd_weight"],
                "xp_reward": 120,
                "quest_title": f"[Capstone Boss Prep] {top_skill} Production Project",
                "quest_description": meta["deep_mastery_task"],
                "resource_title": meta["resource_title"],
                "resource_url": meta["resource_url"],
            }
        )

    return prep_mode, quests


# ---------------------------------------------------------------------------
# Boss Arena AI Interview Engine
# ---------------------------------------------------------------------------


def generate_boss_question(
    role: str,
    company: str,
    weak_or_missing_skills: List[str],
    asked_questions: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Generate a tailored mock interview question via Gemini or curated fallback bank."""
    asked_set = {q.strip() for q in (asked_questions or [])}
    target_skill = weak_or_missing_skills[0] if weak_or_missing_skills else list(get_weightages(role, company).keys())[0]
    company_focus = (COMPANY_METADATA.get(company) or COMPANY_METADATA[GENERAL_COMPANY_MODE])["focus"]

    client = _get_client()
    if client is not None:
        try:
            from google.genai import types

            avoid_clause = ""
            if asked_set:
                avoid_clause = "Do NOT repeat these prior questions:\n- " + "\n- ".join(list(asked_set)[:5])

            prompt = (
                f"You are an interviewing Boss ({company}) assessing a college student applying for '{role}'.\n"
                f"Company focus: {company_focus}\n"
                f"Priority weak/missing skills to probe: {', '.join(weak_or_missing_skills[:3]) or target_skill}.\n"
                f"{avoid_clause}\n\n"
                "Generate ONE crisp, realistic interview question (technical or technical+behavioral scenario) "
                "testing their weakest skill. Include a concise study hint, 6-10 key_concepts expected in a strong answer, "
                "and a clear ideal model_answer (4-6 sentences)."
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BossQuestionSchema,
                    temperature=0.6,
                ),
            )
            q_obj = BossQuestionSchema.model_validate_json(response.text)
            return {
                "focus_skill": q_obj.focus_skill or target_skill,
                "question_type": q_obj.question_type,
                "question": q_obj.question,
                "hint": q_obj.hint,
                "model_answer": q_obj.model_answer,
                "key_concepts": q_obj.key_concepts,
                "ai_mode": "Gemini AI",
            }
        except Exception:
            pass

    # Deterministic smart matching from 25-question curated bank
    scored_pool: List[Tuple[int, Dict[str, Any]]] = []
    weak_set = set(weak_or_missing_skills)
    for item in FALLBACK_INTERVIEW_BANK:
        if item["question"].strip() in asked_set:
            continue
        priority = 0
        if item["role"] == role:
            priority += 10
        if item["skill"] in weak_set:
            priority += 8
        if item["skill"] == target_skill:
            priority += 4
        if item["company"] == company:
            priority += 3
        scored_pool.append((priority, item))

    if not scored_pool:
        scored_pool = [(1, item) for item in FALLBACK_INTERVIEW_BANK if item["role"] == role] or [
            (1, FALLBACK_INTERVIEW_BANK[0])
        ]

    scored_pool.sort(key=lambda x: -x[0])
    chosen = scored_pool[0][1]
    return {
        "focus_skill": chosen["skill"],
        "question_type": f"{chosen['company']} Style Technical Probe",
        "question": chosen["question"],
        "hint": chosen["hint"],
        "model_answer": chosen["model_answer"],
        "key_concepts": chosen["key_concepts"],
        "ai_mode": "Deterministic Engine",
    }


def _compute_damage(score: int) -> int:
    """Map 0-10 interview score to Boss HP damage (8/10 -> 40 HP; <5 -> low damage)."""
    score = max(0, min(10, int(score)))
    if score >= 5:
        return score * 5
    return score * 2


def evaluate_boss_answer(
    role: str,
    company: str,
    focus_skill: str,
    question: str,
    student_answer: str,
    model_answer: str = "",
    key_concepts: Optional[List[str]] = None,
    hint: str = "",
) -> Dict[str, Any]:
    """Evaluate student interview response via Gemini or deterministic concept rubric."""
    clean_answer = (student_answer or "").strip()

    # Immediate guard for empty / ultra-short answers
    if len(clean_answer) < 15:
        return {
            "score": 1,
            "damage_dealt": _compute_damage(1),
            "what_was_good": "You stepped into the arena and attempted a response.",
            "what_was_missing": "Your answer is too brief to demonstrate technical depth, tradeoffs, or architecture.",
            "study_hint": hint or f"Review core principles of {focus_skill} and explain how, why, and edge cases.",
            "feedback": (
                "**Strengths:** Attempted response.\n\n"
                "**Missing:** Answer was too short to evaluate technical reasoning.\n\n"
                f"**Study Hint:** {hint or f'Break your answer into core mechanism, complexity/tradeoffs, and an example for {focus_skill}.'}"
            ),
            "model_answer": model_answer or f"A strong {company} {role} answer clearly states the mechanism, tradeoffs, and edge cases.",
            "ai_mode": "Deterministic Engine",
        }

    client = _get_client()
    if client is not None:
        try:
            from google.genai import types

            prompt = (
                f"You are an honest, constructive technical interviewer at {company} evaluating a {role} candidate.\n"
                f"Skill tested: {focus_skill}\n"
                f"Question: {question}\n"
                f"Candidate Answer: {clean_answer}\n"
                f"Reference Model Answer: {model_answer}\n\n"
                "Grade strictly but fairly on a 0-10 integer scale:\n"
                "- 8-10: Accurate, structured, covers key mechanisms & edge cases/tradeoffs.\n"
                "- 5-7: Directionally correct, missing important depth, edge cases, or scaling/validation detail.\n"
                "- 0-4: Incorrect, vague, or off-topic.\n"
                "Provide concrete what_was_good, what_was_missing, an actionable study_hint, and a crisp ideal model_answer."
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BossEvaluationSchema,
                    temperature=0.2,
                ),
            )
            ev = BossEvaluationSchema.model_validate_json(response.text)
            score = max(0, min(10, int(ev.score)))
            damage = _compute_damage(score)
            feedback = (
                f"**What Was Good:** {ev.what_was_good}\n\n"
                f"**What Was Missing:** {ev.what_was_missing}"
            )
            if score < 5:
                feedback += f"\n\n**Study Hint:** {ev.study_hint}"
            return {
                "score": score,
                "damage_dealt": damage,
                "what_was_good": ev.what_was_good,
                "what_was_missing": ev.what_was_missing,
                "study_hint": ev.study_hint,
                "feedback": feedback,
                "model_answer": ev.model_answer or model_answer,
                "ai_mode": "Gemini AI",
            }
        except Exception:
            pass

    # Deterministic fallback rubric scoring
    ans_lower = clean_answer.lower()
    concepts = [c.lower() for c in (key_concepts or []) if c.strip()]
    if not concepts and model_answer:
        concepts = list({
            w.lower()
            for w in re.findall(r"[A-Za-z][A-Za-z0-9+/.-]{3,}", model_answer)
            if w.lower() not in {"that", "this", "with", "from", "when", "where", "which", "have", "they", "your"}
        })[:10]

    matched = [c for c in concepts if c in ans_lower]
    missing = [c for c in concepts if c not in ans_lower]
    coverage = (len(matched) / max(1, len(concepts))) if concepts else 0.5

    word_count = len(clean_answer.split())
    depth_bonus = 2.0 if word_count >= 45 else (1.0 if word_count >= 22 else 0.0)
    tradeoff_bonus = 1.0 if any(
        k in ans_lower for k in ("o(", "latency", "edge case", "tradeoff", "trade-off", "complexity", "because", "example", "scale")
    ) else 0.0

    raw_score = int(round(min(10.0, max(1.0, coverage * 7.5 + depth_bonus + tradeoff_bonus))))
    damage = _compute_damage(raw_score)

    good_str = (
        f"You correctly addressed key concepts: {', '.join(matched[:5])}."
        if matched
        else "You provided a structured attempt around the topic."
    )
    missing_str = (
        f"Consider explicitly covering: {', '.join(missing[:4])} and concrete edge cases/complexity."
        if missing
        else "Sharpen with quantifiable benchmarks or production edge cases to hit a 10/10."
    )
    hint_text = hint or f"Structure your explanation around core mechanism -> tradeoffs -> edge cases for {focus_skill}."

    feedback = f"**What Was Good:** {good_str}\n\n**What Was Missing:** {missing_str}"
    if raw_score < 5:
        feedback += f"\n\n**Study Hint:** {hint_text}"

    return {
        "score": raw_score,
        "damage_dealt": damage,
        "what_was_good": good_str,
        "what_was_missing": missing_str,
        "study_hint": hint_text,
        "feedback": feedback,
        "model_answer": model_answer or f"Focus on core mechanics, edge cases, and real-world tradeoffs in {focus_skill}.",
        "ai_mode": "Deterministic Engine",
    }


# ---------------------------------------------------------------------------
# Pure-Python ATS PDF Resume Generator
# ---------------------------------------------------------------------------


def _pdf_clean_text(text: str) -> str:
    """Normalize text to PDF WinAnsi/Latin-1 safe characters and escape literals."""
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2022": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2192": "->",
        "\u2265": ">=",
        "\u2264": "<=",
    }
    out = text or ""
    for src, dst in replacements.items():
        out = out.replace(src, dst)
    out = out.encode("latin-1", errors="ignore").decode("latin-1")
    return out.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generate_resume_pdf(
    full_name: str,
    phone: str,
    email: str,
    github_url: str,
    linkedin_url: str,
    education_summary: str,
    skills: List[str],
    quest_skills: List[str],
    projects_summary: str,
    role: str,
    company: str,
    readiness_score: float,
    completed_quests: Optional[List[Dict[str, Any]]] = None,
    is_draft: bool = False,
) -> bytes:
    """Generate a clean, ATS-readable multi-section Resume PDF with zero extra dependencies."""
    page_w, page_h = 612, 792
    margin_x = 46
    usable_w = page_w - 2 * margin_x

    pages_cmds: List[List[str]] = [[]]
    y = page_h - 52

    def new_page() -> None:
        nonlocal y
        pages_cmds.append([])
        y = page_h - 52

    def ensure_space(needed: int) -> None:
        if y - needed < 54:
            new_page()

    def draw_text(
        txt: str,
        x: int,
        y_pos: int,
        font: str = "F1",
        size: int = 10,
        rgb: Tuple[float, float, float] = (0.12, 0.16, 0.24),
    ) -> None:
        r, g, b = rgb
        cleaned = _pdf_clean_text(txt)
        pages_cmds[-1].append(
            f"BT /{font} {size} Tf {r:.3f} {g:.3f} {b:.3f} rg 1 0 0 1 {x} {y_pos} Tm ({cleaned}) Tj ET"
        )

    def draw_line(x1: int, y1: int, x2: int, y2: int, width: float = 0.7, rgb: Tuple[float, float, float] = (0.78, 0.82, 0.88)) -> None:
        r, g, b = rgb
        pages_cmds[-1].append(
            f"{r:.3f} {g:.3f} {b:.3f} RG {width:.2f} w {x1} {y1} m {x2} {y2} l S"
        )

    def draw_wrapped(
        txt: str,
        x: int = margin_x,
        font: str = "F1",
        size: int = 10,
        leading: int = 14,
        max_chars: int = 92,
        rgb: Tuple[float, float, float] = (0.15, 0.20, 0.29),
    ) -> None:
        nonlocal y
        for raw_line in (txt or "").splitlines():
            line = raw_line.strip()
            if not line:
                y -= leading // 2
                continue
            for wrapped in textwrap.wrap(line, width=max_chars) or [line]:
                ensure_space(leading + 4)
                draw_text(wrapped, x, y, font=font, size=size, rgb=rgb)
                y -= leading

    def draw_section(title: str) -> None:
        nonlocal y
        ensure_space(34)
        y -= 8
        draw_text(title.upper(), margin_x, y, font="F2", size=11, rgb=(0.24, 0.27, 0.78))
        y -= 5
        draw_line(margin_x, y, page_w - margin_x, y, width=0.8, rgb=(0.39, 0.40, 0.95))
        y -= 15

    # Header Block
    display_name = (full_name or "SkillQuest Student").strip()
    draw_text(display_name, margin_x, y, font="F2", size=19, rgb=(0.06, 0.09, 0.16))
    y -= 18

    status_tag = "DRAFT RESUME" if is_draft else "FINAL INTERVIEW-READY RESUME"
    draw_text(
        f"Target Role: {role} | {company} | Readiness Score: {readiness_score:.0f}% ({status_tag})",
        margin_x,
        y,
        font="F2",
        size=10,
        rgb=(0.06, 0.52, 0.37) if readiness_score >= 80 else (0.31, 0.27, 0.85),
    )
    y -= 15

    contact_line_1 = f"Phone: {phone or 'Not provided'}   |   Email: {email or 'Not provided'}"
    contact_line_2 = f"GitHub: {github_url or 'Not provided'}   |   LinkedIn: {linkedin_url or 'Not provided'}"
    draw_wrapped(contact_line_1, font="F1", size=9, leading=13, max_chars=96, rgb=(0.25, 0.30, 0.39))
    draw_wrapped(contact_line_2, font="F1", size=9, leading=13, max_chars=96, rgb=(0.25, 0.30, 0.39))
    draw_line(margin_x, y + 3, page_w - margin_x, y + 3, width=1.1, rgb=(0.06, 0.09, 0.16))
    y -= 8

    # Education
    draw_section("Education")
    draw_wrapped(education_summary or "Undergraduate Computer Science & Engineering Student", max_chars=90)

    # Skills (including auto-added Quest skills)
    draw_section("Technical Skills & Verified Competencies")
    quest_set = set(quest_skills or [])
    all_skills = list(dict.fromkeys(list(skills or []) + list(quest_skills or [])))
    if all_skills:
        formatted_skills = [
            f"{sk} [Quest Verified]" if sk in quest_set else sk
            for sk in all_skills
        ]
        draw_wrapped("Core & Verified Skills: " + ", ".join(formatted_skills), max_chars=88)
        if quest_skills:
            draw_wrapped(
                "Skills Completed via Quests: " + ", ".join(quest_skills),
                font="F2",
                size=9,
                leading=13,
                max_chars=92,
                rgb=(0.04, 0.48, 0.34),
            )
    else:
        draw_wrapped("No skills recorded yet.")

    # Projects & Completed Quest Capstones
    draw_section("Projects & Applied Quest Capstones")
    if projects_summary and projects_summary.strip():
        draw_wrapped(projects_summary.strip(), max_chars=90)
    else:
        draw_wrapped("Hands-on technical capstones built across SkillQuest AI missions.", max_chars=90)

    if completed_quests:
        y -= 4
        draw_wrapped("Verified Quest Deliverables:", font="F2", size=9.5, leading=14, max_chars=90)
        for q in completed_quests[:8]:
            q_line = f"- {q.get('skill_name', '')}: {q.get('quest_description', '')}"
            draw_wrapped(q_line, x=margin_x + 8, font="F1", size=9.5, leading=13, max_chars=86)

    # Readiness Summary
    draw_section("Career Readiness Verification (SkillQuest AI)")
    draw_wrapped(
        f"Selected Role: {role}\n"
        f"Target Company Mode: {company}\n"
        f"Verified Readiness Score: {readiness_score:.1f}%",
        font="F2",
        size=9.5,
        leading=14,
        max_chars=90,
        rgb=(0.10, 0.14, 0.22),
    )

    # Assemble valid PDF 1.4 object stream
    objects: List[bytes] = []
    page_count = len(pages_cmds)
    # 1: Catalog, 2: Pages, 3: F1 Helvetica, 4: F2 Helvetica-Bold
    page_obj_ids = [5 + i * 2 for i in range(page_count)]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)

    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [ {kids_str} ] /Count {page_count} >>\nendobj\n".encode("latin-1"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    objects.append(b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n")

    for i, cmds in enumerate(pages_cmds):
        page_id = 5 + i * 2
        content_id = page_id + 1
        stream_bytes = "\n".join(cmds).encode("latin-1")
        page_obj = (
            f"{page_id} 0 obj\n"
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w} {page_h}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>\n"
            f"endobj\n"
        ).encode("latin-1")
        content_obj = (
            f"{content_id} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )
        objects.append(page_obj)
        objects.append(content_obj)

    buffer = io.BytesIO()
    buffer.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: List[int] = [0]
    for obj in objects:
        offsets.append(buffer.tell())
        buffer.write(obj)

    xref_pos = buffer.tell()
    total_objs = len(objects) + 1
    buffer.write(f"xref\n0 {total_objs}\n".encode("latin-1"))
    buffer.write(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buffer.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    buffer.write(
        f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )
    return buffer.getvalue()
