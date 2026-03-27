"""
Generator Service - Phase 2
Generates tailored cover letters using Claude Opus, following Ashour's style guide.
Also generates resume tailoring notes and recruiter outreach messages.

Runs as a Flask API; triggered after job approval.
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, request, jsonify
import anthropic

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("data/logs/generator.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("generator_service")

app = Flask(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

PROFILE_PATH = os.path.join(os.path.dirname(__file__), "../../config/candidate_profile.json")
STYLE_PATH = os.path.join(os.path.dirname(__file__), "../../config/cover_letter_style.md")
OUTPUT_PATH = "data/generated_documents"

def load_profile() -> Dict:
    with open(PROFILE_PATH, "r") as f:
        return json.load(f)

def load_style() -> str:
    with open(STYLE_PATH, "r") as f:
        return f.read()

def get_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not set")
    return anthropic.Anthropic(api_key=api_key)


# ── Cover Letter Generator ─────────────────────────────────────────────────────

COVER_LETTER_SYSTEM_PROMPT = """You are a professional cover letter writer for Mohamed Ashour Merei.
You write in his exact voice — warm, professional, results-focused, with quantified evidence.

STRICT RULES:
1. Length: 250–350 words MAXIMUM (4 short paragraphs)
2. Structure:
   - Para 1: Name the role + company + connect to 1 key achievement
   - Para 2: 2–3 quantified achievements with metrics
   - Para 3: Mirror 2–3 keywords from job description + state fit
   - Para 4 (closing): Forward-looking value statement
3. Sign-off: "Best regards,\nAshour Merei"

FORBIDDEN (never use):
- "I am passionate about", "I am excited to", "I would be thrilled"
- "synergy", "leverage", "think outside the box", "move the needle"
- "I am a team player", "I am a hard worker", "I am a quick learner"
- Exclamation marks
- Generic openers like "Dear Hiring Manager, I am writing to express my interest"

REQUIRED elements:
- At least 2 quantified metrics (e.g., "+15%", "5,000+ hours", "reduced by 50%")
- Mirror specific language from the job description
- Show the L&D → Finance transition as a strength, not a weakness
- Professional but warm tone (not robotic, not over-eager)

OUTPUT: Only the cover letter text. No preamble, no explanation."""


def build_cover_letter_prompt(job: Dict, profile: Dict, style: str) -> str:
    title = job.get("title", "the role")
    company = job.get("company", "your company")
    description = job.get("job_description", "")[:1500]
    keywords = ", ".join(job.get("keywords", [])[:15])
    sal_min = job.get("salary_min")
    sal_max = job.get("salary_max")
    location = job.get("location", "")
    remote = job.get("remote_type", "")

    salary_note = ""
    if sal_min:
        salary_note = f"Offered: €{sal_min:,}–€{sal_max or sal_min:,}. Target: €51,000."

    return f"""Write a tailored cover letter for this job application.

JOB:
Title: {title}
Company: {company}
Location: {location} ({remote})
{salary_note}
Keywords from JD: {keywords}
Job Description (excerpt):
{description}

CANDIDATE PROFILE:
- Name: Ashour Merei
- Background: 8 years in Learning & Development; transitioning to Investment/Financial Analysis
- Key metrics to use:
  * 5,000+ hours of training delivery
  * Reduced onboarding time by up to 50%
  * Improved service KPIs by 20%
  * Increased sales productivity by 15%
  * Managed cross-functional teams of 10–25 people
  * Built Excel & Power BI dashboards for L&D analytics
- Skills: SQL, Python, Power BI, Excel, Financial Analysis (CFA L1 in progress), Instructional Design
- Languages: English C1 (IELTS 8), Arabic native, German B1
- Location: Cottbus, Germany (remote/hybrid preferred)
- Unique value: Data-driven L&D professional with structured analytical thinking, now bringing financial modeling skills

WRITING STYLE GUIDE (key points):
- Opening: Name role + company + connect to a specific achievement in first sentence
- Evidence: Metrics-driven, concrete numbers, multiple short punchy sentences
- Alignment: Mirror the job description language (use their exact keywords back)
- Closing: Forward-looking statement with 2–3 specific strengths named
- Tone: Professional, warm, confident — show results, don't claim passion
- DO NOT use any forbidden phrases from the style guide
- 250–350 words max

Now write the cover letter:"""


def save_document(content: str, job_id: str, doc_type: str) -> str:
    """Save generated document to file system."""
    os.makedirs(OUTPUT_PATH, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{doc_type}_{job_id}_{ts}.txt"
    path = os.path.join(OUTPUT_PATH, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info(f"Saved {doc_type} to: {path}")
    return path


def generate_cover_letter(job: Dict) -> Dict[str, Any]:
    """Generate a tailored cover letter for a job."""
    profile = load_profile()
    style = load_style()
    client = get_client()

    job_id = job.get("source_id", job.get("id", "unknown"))
    logger.info(f"Generating cover letter for: {job.get('title')} @ {job.get('company')}")

    prompt = build_cover_letter_prompt(job, profile, style)

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=800,
        messages=[{"role": "user", "content": prompt}],
        system=COVER_LETTER_SYSTEM_PROMPT,
    )

    letter = response.content[0].text.strip()

    # Cost estimation (claude-opus: ~$15/M input, $75/M output tokens)
    input_tokens = response.usage.input_tokens
    output_tokens = response.usage.output_tokens
    cost_usd = (input_tokens * 15 + output_tokens * 75) / 1_000_000

    # Save to file
    file_path = save_document(letter, job_id, "cover_letter")

    return {
        "cover_letter": letter,
        "file_path": file_path,
        "job_id": job_id,
        "job_title": job.get("title"),
        "company": job.get("company"),
        "generation_model": "claude-opus-4-6",
        "generation_cost_usd": round(cost_usd, 4),
        "word_count": len(letter.split()),
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Resume Tailoring ───────────────────────────────────────────────────────────

def generate_resume_notes(job: Dict) -> Dict[str, Any]:
    """Generate resume tailoring suggestions for a specific job."""
    client = get_client()
    job_id = job.get("source_id", "unknown")
    keywords = job.get("keywords", [])
    title = job.get("title", "")
    description = job.get("job_description", "")[:1000]

    prompt = f"""Given this job and Ashour's profile, provide 5 specific resume tailoring suggestions.
Focus on: which sections to emphasize, which keywords to add, which metrics to highlight.

Job: {title} at {job.get('company')}
Keywords: {', '.join(keywords[:15])}
Description excerpt: {description}

Candidate background:
- 8 years L&D: training delivery, performance improvement, stakeholder management
- Analytical: SQL, Python, Power BI, Excel, financial modeling
- Currently: Transitioning to Finance/Investment Analysis
- CFA Level 1 (June 2026)

Provide exactly 5 numbered tailoring tips. Be specific and actionable."""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )

    notes = response.content[0].text.strip()
    file_path = save_document(notes, job_id, "resume_notes")

    return {
        "resume_notes": notes,
        "file_path": file_path,
        "job_id": job_id,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Outreach Message Generator ─────────────────────────────────────────────────

def generate_outreach(job: Dict, recruiter_name: Optional[str] = None) -> Dict[str, Any]:
    """Generate a short LinkedIn/email outreach message."""
    client = get_client()
    job_id = job.get("source_id", "unknown")
    title = job.get("title", "")
    company = job.get("company", "")
    name = recruiter_name or "the hiring team"

    prompt = f"""Write a short, professional LinkedIn connection message or email for Ashour Merei.
He is reaching out about: {title} role at {company}.
Recipient: {name}

Requirements:
- 3–4 sentences maximum
- Lead with specific value (not "I saw your job posting")
- Mention 1 key achievement with a metric
- End with a specific ask (30-min call, review of application)
- Professional but warm tone
- No forbidden phrases (no "passionate", "excited", "synergy")

Output only the message text."""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}],
    )

    outreach = response.content[0].text.strip()
    file_path = save_document(outreach, job_id, "outreach")

    return {
        "outreach_message": outreach,
        "file_path": file_path,
        "job_id": job_id,
        "generated_at": datetime.utcnow().isoformat(),
    }


# ── Flask Routes ───────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "generator", "timestamp": datetime.utcnow().isoformat()})


@app.route("/generate_cover_letter", methods=["POST"])
def generate_cover_letter_route():
    """
    POST /generate_cover_letter
    Body: { "job": <parsed job dict> }
    Returns: { "cover_letter": "...", "file_path": "...", "cost_usd": ... }
    """
    body = request.get_json(force=True) or {}
    job = body.get("job", {})

    if not job:
        return jsonify({"error": "job is required"}), 400

    try:
        result = generate_cover_letter(job)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Cover letter generation failed: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/generate_resume_notes", methods=["POST"])
def generate_resume_notes_route():
    """
    POST /generate_resume_notes
    Body: { "job": <parsed job dict> }
    """
    body = request.get_json(force=True) or {}
    job = body.get("job", {})

    if not job:
        return jsonify({"error": "job is required"}), 400

    try:
        result = generate_resume_notes(job)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/generate_outreach", methods=["POST"])
def generate_outreach_route():
    """
    POST /generate_outreach
    Body: { "job": <parsed job dict>, "recruiter_name": "John Smith" }
    """
    body = request.get_json(force=True) or {}
    job = body.get("job", {})
    recruiter_name = body.get("recruiter_name")

    if not job:
        return jsonify({"error": "job is required"}), 400

    try:
        result = generate_outreach(job, recruiter_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/generate_all", methods=["POST"])
def generate_all_route():
    """
    POST /generate_all
    Generates cover letter + resume notes for an approved job.
    Body: { "job": <parsed job dict> }
    """
    body = request.get_json(force=True) or {}
    job = body.get("job", {})

    if not job:
        return jsonify({"error": "job is required"}), 400

    results = {}
    errors = []

    try:
        results["cover_letter"] = generate_cover_letter(job)
    except Exception as e:
        errors.append(f"cover_letter: {str(e)}")

    try:
        results["resume_notes"] = generate_resume_notes(job)
    except Exception as e:
        errors.append(f"resume_notes: {str(e)}")

    return jsonify({
        "results": results,
        "errors": errors,
        "job_title": job.get("title"),
        "company": job.get("company"),
    })


if __name__ == "__main__":
    os.makedirs("data/logs", exist_ok=True)
    os.makedirs(OUTPUT_PATH, exist_ok=True)
    app.run(host="0.0.0.0", port=5004, debug=False)
