"""
Scorer Service - Phase 2
Scores jobs against Ashour's candidate profile using:
  1. Deterministic scoring (rules-based: skills, salary, location, language)
  2. Semantic scoring (Claude Haiku LLM reasoning)
  3. Hybrid (weighted combination)

Runs as a Flask API; called by n8n after parsing.
"""

import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from flask import Flask, request, jsonify
import anthropic

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("data/logs/scorer.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("scorer_service")

app = Flask(__name__)

# ── Load Candidate Profile ─────────────────────────────────────────────────────

PROFILE_PATH = os.path.join(os.path.dirname(__file__), "../../config/candidate_profile.json")

def load_profile() -> Dict:
    with open(PROFILE_PATH, "r") as f:
        return json.load(f)

# ── Scoring Weights ────────────────────────────────────────────────────────────

WEIGHTS = {
    "skills_match": 0.35,
    "role_alignment": 0.20,
    "salary_match": 0.20,
    "location_match": 0.10,
    "seniority_match": 0.10,
    "language_match": 0.05,
}

THRESHOLDS = {
    "auto_shortlist": 85,   # Score >= 85: auto shortlist
    "approval_needed": 70,  # Score 70–84: send Telegram approval
    "archive": 70,          # Score < 70: archive
}

# ── Deterministic Scoring ──────────────────────────────────────────────────────

def score_skills(job: Dict, profile: Dict) -> Tuple[float, List[str]]:
    """Score based on skills overlap. Returns (score 0–100, matched_skills)."""
    candidate_skills = [s.lower() for s in profile.get("skills", {}).get("analytical", [])
                        + profile.get("skills", {}).get("core", [])]
    job_keywords = [k.lower() for k in job.get("keywords", [])]
    job_description = (job.get("job_description", "") + " " + job.get("title", "")).lower()

    matched = []
    for skill in candidate_skills:
        if skill in job_description or skill in job_keywords:
            matched.append(skill)

    # Score: % of candidate skills that appear in job
    if not candidate_skills:
        return 50.0, []
    score = min(100, (len(matched) / max(len(candidate_skills), 1)) * 100 * 1.5)
    return round(score, 1), matched


def score_salary(job: Dict, profile: Dict) -> float:
    """Score salary match. Returns 0–100."""
    sal_min = job.get("salary_min")
    sal_max = job.get("salary_max")
    target = profile.get("compensation", {}).get("salary_target_eur", 51000)
    min_acceptable = profile.get("compensation", {}).get("salary_min_eur", 45000)

    if not sal_min and not sal_max:
        return 60.0  # Unknown salary: neutral score

    salary = sal_max or sal_min

    if salary < min_acceptable:
        return 10.0  # Below floor
    if salary < target * 0.9:
        return 50.0  # Below target but acceptable
    if salary >= target:
        return 100.0  # At or above target
    # Between min and target
    ratio = (salary - min_acceptable) / (target - min_acceptable)
    return round(50 + ratio * 50, 1)


def score_location(job: Dict, profile: Dict) -> float:
    """Score location match. Returns 0–100."""
    job_location = (job.get("location", "") + " " + job.get("remote_type", "")).lower()
    preference = profile.get("job_search", {}).get("remote_preference", "remote_preferred")
    relocation = profile.get("job_search", {}).get("relocation_preference", "stay_in_germany")

    # Remote / hybrid = great
    if "remote" in job_location or "hybrid" in job_location:
        return 100.0

    # Germany-based is fine
    if "germany" in job_location or "deutschland" in job_location:
        return 80.0

    # Berlin is good (reachable from Cottbus)
    if "berlin" in job_location or "cottbus" in job_location:
        return 90.0

    # DACH region
    if any(c in job_location for c in ["austria", "switzerland", "österreich", "schweiz"]):
        return 70.0

    # Europe but not DACH
    if "europe" in job_location:
        return 50.0

    return 40.0  # Unknown / other


def score_language(job: Dict, profile: Dict) -> float:
    """Score language match. Returns 0–100."""
    lang_req = (job.get("language_requirement") or "").lower()
    candidate_langs = profile.get("languages", {})

    if not lang_req or lang_req == "english":
        # English jobs: candidate has C1 → perfect
        return 100.0

    if lang_req == "german":
        german = candidate_langs.get("german", {})
        level = german.get("level", "A2")
        # B1 is OK for many roles, B2 is better
        level_scores = {"A1": 10, "A2": 20, "B1": 60, "B2": 80, "C1": 100, "C2": 100}
        return level_scores.get(level, 50)

    return 70.0  # Other language requirements: assume neutral


def score_seniority(job: Dict, profile: Dict) -> float:
    """Score seniority match. Returns 0–100."""
    job_seniority = (job.get("seniority") or job.get("title", "")).lower()
    target_seniority = profile.get("job_search", {}).get("seniority", "mid-level")

    # Entry-level keywords
    if any(x in job_seniority for x in ["junior", "entry", "graduate", "student"]):
        return 30.0 if target_seniority == "mid-level" else 60.0

    # Senior keywords
    if any(x in job_seniority for x in ["senior", "lead", "principal", "head", "director", "vp"]):
        return 60.0  # May be slightly above current level but aspirational

    # Mid-level match
    if any(x in job_seniority for x in ["analyst", "associate", "specialist", "manager"]):
        return 100.0

    return 70.0  # Unknown seniority: neutral-positive


def score_role_alignment(job: Dict, profile: Dict) -> float:
    """Score role title alignment. Returns 0–100."""
    target_roles = [r.lower() for r in profile.get("job_search", {}).get("target_roles", [])]
    job_title = job.get("title", "").lower()
    excluded_kw = [k.lower() for k in profile.get("excluded_keywords", [])]

    # Check excluded keywords
    for kw in excluded_kw:
        if kw in job_title:
            return 0.0

    # Perfect match
    for role in target_roles:
        if role in job_title or job_title in role:
            return 100.0

    # Partial match (e.g., "Financial" in "Financial Analyst Intern")
    for role in target_roles:
        words = role.split()
        if any(word in job_title for word in words if len(word) > 4):
            return 70.0

    return 30.0  # No match


def compute_red_flags(job: Dict, profile: Dict, scores: Dict) -> List[str]:
    """Identify red flags about this job."""
    flags = []
    excluded_companies = [c.lower() for c in profile.get("excluded_companies", [])]
    excluded_keywords = [k.lower() for k in profile.get("excluded_keywords", [])]

    company = job.get("company", "").lower()
    title = job.get("title", "").lower()
    description = job.get("job_description", "").lower()

    if company in excluded_companies:
        flags.append(f"Excluded company: {job.get('company')}")

    for kw in excluded_keywords:
        if kw in title or kw in description:
            flags.append(f"Excluded keyword in job: '{kw}'")

    sal_min = job.get("salary_min")
    if sal_min and sal_min < profile.get("compensation", {}).get("salary_min_eur", 45000):
        flags.append(f"Salary below minimum: €{sal_min:,} < €{profile['compensation']['salary_min_eur']:,}")

    lang_req = job.get("language_requirement", "")
    if lang_req == "german":
        flags.append("German language required (candidate is B1 only)")

    if scores.get("role_alignment", 100) == 0:
        flags.append("Job title contains excluded keyword")

    return flags


def deterministic_score(job: Dict, profile: Dict) -> Dict:
    """Run full deterministic scoring. Returns score dict."""
    skills_score, matched_skills = score_skills(job, profile)
    salary_score = score_salary(job, profile)
    location_score = score_location(job, profile)
    language_score = score_language(job, profile)
    seniority_score = score_seniority(job, profile)
    role_score = score_role_alignment(job, profile)

    component_scores = {
        "skills_match": skills_score,
        "salary_match": salary_score,
        "location_match": location_score,
        "language_match": language_score,
        "seniority_match": seniority_score,
        "role_alignment": role_score,
    }

    # Weighted total
    total = sum(component_scores[k] * WEIGHTS[k] for k in WEIGHTS)
    total = round(total, 1)

    red_flags = compute_red_flags(job, profile, component_scores)

    # If there's an excluded company/keyword, cap score at 20
    if any("Excluded company" in f or "excluded keyword" in f.lower() for f in red_flags):
        total = min(total, 20.0)

    should_apply = total >= THRESHOLDS["archive"] and len(red_flags) == 0

    explanation = (
        f"Score {total}/100. "
        f"Skills: {skills_score} (matched: {', '.join(matched_skills[:5]) if matched_skills else 'none'}). "
        f"Role alignment: {role_score}. Salary: {salary_score}. "
        f"Location: {location_score}. Language: {language_score}."
    )

    return {
        "total_score": total,
        "skills_match": skills_score,
        "salary_match": salary_score,
        "location_match": location_score,
        "language_match": language_score,
        "seniority_match": seniority_score,
        "role_alignment": role_score,
        "red_flags": red_flags,
        "should_apply": should_apply,
        "explanation": explanation,
        "scoring_method": "deterministic",
        "confidence": 0.7,
    }


# ── Semantic Scoring (LLM) ─────────────────────────────────────────────────────

def semantic_score(job: Dict, profile: Dict, deterministic: Dict) -> Dict:
    """
    Use Claude Haiku to provide a semantic assessment of job fit.
    Augments deterministic scores with LLM reasoning.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        logger.warning("ANTHROPIC_API_KEY not set. Skipping semantic scoring.")
        return deterministic

    client = anthropic.Anthropic(api_key=api_key)

    system_prompt = """You are a job fit analyst. Given a candidate profile and job description,
assess the fit and provide a score from 0–100. Be concise and factual. Focus on:
- Role alignment (is this the right career trajectory?)
- Skills match (technical + soft skills)
- Career transition suitability (L&D → Finance is in progress)
- Red flags or concerns

Respond in JSON only:
{
  "semantic_score": <number 0-100>,
  "confidence": <0.0-1.0>,
  "key_strengths": ["<strength1>", "<strength2>"],
  "key_concerns": ["<concern1>"],
  "overall_assessment": "<2-3 sentence summary>",
  "should_apply": <true/false>
}"""

    user_prompt = f"""
CANDIDATE: Ashour Merei
- Target roles: {', '.join(profile.get('job_search', {}).get('target_roles', []))}
- Experience: 8 years (L&D, transitioning to Finance/Investment Analysis)
- Skills: SQL, Python, Power BI, Excel, Financial Analysis, Training
- Languages: English C1 (IELTS 8), Arabic native, German B1
- Salary target: €51,000 (Blue Card threshold)
- CFA Level 1: preparing for June 2026
- Location: Cottbus, Germany (prefers remote/hybrid)

JOB:
Title: {job.get('title')}
Company: {job.get('company')}
Location: {job.get('location')} ({job.get('remote_type')})
Salary: €{job.get('salary_min', 'N/A')} – €{job.get('salary_max', 'N/A')}
Keywords: {', '.join(job.get('keywords', [])[:15])}
Description (first 800 chars): {job.get('job_description', '')[:800]}

DETERMINISTIC SCORE: {deterministic.get('total_score')}/100
"""

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=500,
            messages=[{"role": "user", "content": user_prompt}],
            system=system_prompt,
        )
        result_text = response.content[0].text.strip()
        # Extract JSON if wrapped
        import re
        json_match = re.search(r"\{.*\}", result_text, re.DOTALL)
        if json_match:
            llm_result = json.loads(json_match.group())
        else:
            llm_result = json.loads(result_text)

        # Blend scores: 60% deterministic, 40% semantic
        blended = round(
            deterministic["total_score"] * 0.6 + llm_result.get("semantic_score", deterministic["total_score"]) * 0.4,
            1,
        )

        return {
            **deterministic,
            "total_score": blended,
            "semantic_score": llm_result.get("semantic_score"),
            "key_strengths": llm_result.get("key_strengths", []),
            "key_concerns": llm_result.get("key_concerns", []),
            "overall_assessment": llm_result.get("overall_assessment", ""),
            "red_flags": deterministic["red_flags"] + llm_result.get("key_concerns", []),
            "should_apply": llm_result.get("should_apply", deterministic["should_apply"]),
            "confidence": llm_result.get("confidence", 0.7),
            "scoring_method": "hybrid",
            "explanation": (
                deterministic["explanation"] + " | LLM: " + llm_result.get("overall_assessment", "")
            ),
        }

    except Exception as e:
        logger.warning(f"Semantic scoring failed: {e}. Falling back to deterministic.")
        return deterministic


# ── Routing Logic ──────────────────────────────────────────────────────────────

def get_routing(score: float, red_flags: List[str]) -> Dict:
    """Determine what to do with this job based on score."""
    if red_flags and any("Excluded" in f for f in red_flags):
        return {"action": "archive", "reason": "Excluded company or keyword"}

    if score >= THRESHOLDS["auto_shortlist"]:
        return {"action": "auto_shortlist", "reason": f"High fit score: {score}"}
    elif score >= THRESHOLDS["approval_needed"]:
        return {"action": "telegram_approval", "reason": f"Medium fit score: {score} — awaiting your approval"}
    else:
        return {"action": "archive", "reason": f"Low fit score: {score}"}


# ── Flask Routes ───────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "scorer", "timestamp": datetime.utcnow().isoformat()})


@app.route("/score", methods=["POST"])
def score_route():
    """
    POST /score
    Body: { "job": <parsed job dict>, "method": "hybrid" | "deterministic" }
    Returns: { "score": <score dict>, "routing": <routing dict> }
    """
    body = request.get_json(force=True) or {}
    job = body.get("job", {})
    method = body.get("method", "hybrid")

    if not job:
        return jsonify({"error": "No job provided"}), 400

    profile = load_profile()

    logger.info(f"Scoring: '{job.get('title')}' at '{job.get('company')}'")

    # Step 1: Deterministic score
    det_score = deterministic_score(job, profile)

    # Step 2: Semantic (LLM) score if requested
    if method == "hybrid" and os.environ.get("ANTHROPIC_API_KEY"):
        final_score = semantic_score(job, profile, det_score)
    else:
        final_score = det_score

    # Routing decision
    routing = get_routing(final_score["total_score"], final_score["red_flags"])

    final_score["scored_at"] = datetime.utcnow().isoformat()
    final_score["job_id"] = job.get("source_id", "")

    logger.info(f"Score: {final_score['total_score']} | Action: {routing['action']}")

    return jsonify({
        "score": final_score,
        "routing": routing,
        "job_title": job.get("title"),
        "company": job.get("company"),
    })


@app.route("/score/batch", methods=["POST"])
def score_batch_route():
    """
    POST /score/batch
    Body: { "jobs": [<parsed job dicts>], "method": "deterministic" }
    Returns: { "results": [{ "score": ..., "routing": ... }], "summary": {...} }
    """
    body = request.get_json(force=True) or {}
    jobs = body.get("jobs", [])
    method = body.get("method", "deterministic")  # Default to deterministic for batch (cost)

    if not jobs:
        return jsonify({"error": "No jobs provided"}), 400

    profile = load_profile()
    results = []
    summary = {"auto_shortlist": 0, "telegram_approval": 0, "archive": 0, "total": len(jobs)}

    for job in jobs:
        try:
            det = deterministic_score(job, profile)
            if method == "hybrid" and os.environ.get("ANTHROPIC_API_KEY"):
                score = semantic_score(job, profile, det)
            else:
                score = det

            routing = get_routing(score["total_score"], score["red_flags"])
            summary[routing["action"]] = summary.get(routing["action"], 0) + 1

            results.append({
                "score": score,
                "routing": routing,
                "job_title": job.get("title"),
                "company": job.get("company"),
                "application_url": job.get("application_url"),
            })
        except Exception as e:
            logger.error(f"Failed to score job '{job.get('title')}': {e}")

    results.sort(key=lambda x: x["score"]["total_score"], reverse=True)

    return jsonify({
        "results": results,
        "summary": summary,
        "scored_at": datetime.utcnow().isoformat(),
    })


if __name__ == "__main__":
    os.makedirs("data/logs", exist_ok=True)
    app.run(host="0.0.0.0", port=5003, debug=False)
