"""
Parser Service - Phase 2
Normalizes raw job data from scrapers into structured Job objects.
Extracts salary ranges, detects ATS type, remote type, and keywords.
Runs as a Flask API; called by n8n after scraper.
"""

import os
import re
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from flask import Flask, request, jsonify

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("data/logs/parser.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("parser_service")

app = Flask(__name__)

# ── ATS Detection ──────────────────────────────────────────────────────────────

ATS_MARKERS = {
    "workday": ["workday", "myworkdayjobs", "wd3.myworkdayjobs", "wd1.myworkdayjobs"],
    "greenhouse": ["greenhouse.io", "boards.greenhouse.io"],
    "lever": ["lever.co", "jobs.lever.co"],
    "smartrecruiters": ["smartrecruiters.com"],
    "taleo": ["taleo.net", "oracle.taleo"],
    "successfactors": ["successfactors.com", "sap.com/careers"],
    "icims": ["icims.com"],
    "bamboohr": ["bamboohr.com"],
    "personio": ["personio.de", "personio.com"],
    "easy_apply": ["easy apply", "quick apply", "1-click apply", "einfach bewerben"],
}

def detect_ats(url: str, description: str) -> Tuple[Optional[str], bool]:
    """
    Returns (ats_type, is_easy_apply).
    ats_type: 'workday', 'greenhouse', etc. or None
    is_easy_apply: True if platform has quick apply
    """
    url_lower = url.lower()
    desc_lower = description.lower() if description else ""

    for ats, markers in ATS_MARKERS.items():
        if ats == "easy_apply":
            for marker in markers:
                if marker in url_lower or marker in desc_lower:
                    return None, True
        else:
            for marker in markers:
                if marker in url_lower or marker in desc_lower:
                    return ats, False

    return None, False


# ── Remote Type Detection ──────────────────────────────────────────────────────

REMOTE_SIGNALS = {
    "remote": ["remote", "fully remote", "100% remote", "work from home", "wfh", "remote-first"],
    "hybrid": ["hybrid", "teilweise remote", "2 days remote", "3 days office"],
    "onsite": ["on-site", "onsite", "in-office", "vor ort", "präsenz"],
}

def detect_remote_type(title: str, location: str, description: str) -> str:
    text = f"{title} {location} {description}".lower()
    for remote_type, signals in REMOTE_SIGNALS.items():
        for signal in signals:
            if signal in text:
                return remote_type
    return "onsite"  # Default assumption


# ── Salary Parsing ─────────────────────────────────────────────────────────────

SALARY_PATTERNS = [
    # "€45,000 - €55,000" or "45.000 - 55.000 EUR"
    r"€\s?(\d{2,3}[.,]?\d{3})\s*[-–]\s*€?\s?(\d{2,3}[.,]?\d{3})",
    # "45000 to 55000 EUR"
    r"(\d{2,3}[.,]?\d{3})\s*(?:to|bis|-|–)\s*(\d{2,3}[.,]?\d{3})\s*(?:EUR|€)",
    # "EUR 45,000" or "45.000 €"
    r"(?:EUR|€)\s?(\d{2,3}[.,]?\d{3})",
    # "from 45000"
    r"(?:from|ab|von)\s*€?\s?(\d{2,3}[.,]?\d{3})",
]

def parse_salary(salary_raw: str, description: str = "") -> Tuple[Optional[int], Optional[int]]:
    """Extract salary_min and salary_max from raw salary text."""
    text = f"{salary_raw} {description}"

    for pattern in SALARY_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            groups = match.groups()
            def clean_num(s):
                return int(re.sub(r"[.,]", "", s))
            try:
                if len(groups) >= 2 and groups[1]:
                    return clean_num(groups[0]), clean_num(groups[1])
                elif len(groups) >= 1:
                    val = clean_num(groups[0])
                    return val, None
            except Exception:
                continue

    return None, None


# ── Keyword Extraction ─────────────────────────────────────────────────────────

FINANCE_KEYWORDS = [
    "investment analysis", "financial modeling", "equity research", "portfolio management",
    "credit analysis", "risk management", "valuation", "dcf", "bloomberg", "excel",
    "python", "sql", "power bi", "tableau", "cfa", "financial reporting", "ifrs",
    "budgeting", "forecasting", "m&a", "fixed income", "derivatives", "esg",
]

LD_KEYWORDS = [
    "learning & development", "l&d", "training", "instructional design", "lms",
    "onboarding", "leadership development", "coaching", "facilitation",
    "performance management", "talent development",
]

GENERAL_KEYWORDS = [
    "data analysis", "stakeholder management", "project management", "communication",
    "cross-functional", "agile", "reporting", "dashboard", "kpi", "b2b",
]

ALL_KEYWORDS = FINANCE_KEYWORDS + LD_KEYWORDS + GENERAL_KEYWORDS

def extract_keywords(title: str, description: str) -> List[str]:
    """Extract matching keywords from job text."""
    text = f"{title} {description}".lower()
    found = []
    for kw in ALL_KEYWORDS:
        if kw.lower() in text:
            found.append(kw)
    return list(set(found))


# ── Language Requirement Detection ────────────────────────────────────────────

def detect_language_requirement(description: str) -> Optional[str]:
    desc_lower = description.lower()
    if "english required" in desc_lower or "english is a must" in desc_lower or "fluent in english" in desc_lower:
        return "english"
    if "deutsch" in desc_lower or "german required" in desc_lower or "c1 german" in desc_lower:
        return "german"
    if "bilingual" in desc_lower:
        return "bilingual"
    # Most English-facing sites imply English
    return "english"


# ── Employment Type Detection ──────────────────────────────────────────────────

def detect_employment_type(title: str, description: str) -> str:
    text = f"{title} {description}".lower()
    if any(x in text for x in ["freelance", "freiberuflich"]):
        return "freelance"
    if any(x in text for x in ["contract", "befristet", "temporary", "temp "]):
        return "contract"
    return "full-time"


# ── Date Parsing ───────────────────────────────────────────────────────────────

def parse_date(date_raw: str) -> Optional[str]:
    """Try to parse a date from various formats."""
    if not date_raw:
        return None
    try:
        # "3 days ago", "1 week ago", "today", "yesterday"
        date_raw_lower = date_raw.lower().strip()
        if "today" in date_raw_lower:
            return datetime.utcnow().date().isoformat()
        if "yesterday" in date_raw_lower:
            from datetime import timedelta
            return (datetime.utcnow() - timedelta(days=1)).date().isoformat()
        match = re.search(r"(\d+)\s*(day|week|month)", date_raw_lower)
        if match:
            n, unit = int(match.group(1)), match.group(2)
            from datetime import timedelta
            if unit == "day":
                delta = timedelta(days=n)
            elif unit == "week":
                delta = timedelta(weeks=n)
            else:
                delta = timedelta(days=n * 30)
            return (datetime.utcnow() - delta).date().isoformat()
        # Try direct parse
        for fmt in ["%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%B %d, %Y"]:
            try:
                return datetime.strptime(date_raw.strip(), fmt).date().isoformat()
            except Exception:
                continue
    except Exception:
        pass
    return None


# ── Main Parsing Function ──────────────────────────────────────────────────────

def parse_job(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize a raw scraped job into a structured Job dict.
    Input: raw dict from scraper
    Output: structured dict matching Job schema
    """
    title = raw.get("title", "").strip()
    company = raw.get("company", "").strip()
    location = raw.get("location", "").strip()
    salary_raw = raw.get("salary_raw", "")
    description = raw.get("description", raw.get("job_description", ""))
    application_url = raw.get("application_url", "")
    source = raw.get("source", "unknown")
    source_id = raw.get("source_id", "")
    date_raw = raw.get("date_posted_raw", "")

    # Parse salary
    salary_min, salary_max = parse_salary(salary_raw, description)

    # Detect ATS and easy apply
    ats_type, easy_apply = detect_ats(application_url, description)

    # Detect remote type
    remote_type = detect_remote_type(title, location, description)

    # Extract keywords
    keywords = extract_keywords(title, description)

    # Detect language
    language_req = detect_language_requirement(description)

    # Employment type
    employment_type = detect_employment_type(title, description)

    # Parse date
    date_posted = parse_date(date_raw)

    # Dedup key
    dedup_key = f"{source}_{source_id}" if source_id else application_url

    parsed = {
        "source": source,
        "source_id": source_id or application_url.split("/")[-1],
        "dedup_key": dedup_key,
        "title": title,
        "company": company,
        "location": location,
        "remote_type": remote_type,
        "salary_min": salary_min,
        "salary_max": salary_max,
        "salary_currency": "EUR",
        "job_description": description,
        "employment_type": employment_type,
        "application_url": application_url,
        "source_url": raw.get("source_url", ""),
        "date_posted": date_posted,
        "language_requirement": language_req,
        "keywords": keywords,
        "ats_type": ats_type,
        "easy_apply": easy_apply,
        "raw_payload": raw,
        "parsed_at": datetime.utcnow().isoformat(),
    }

    return parsed


def parse_jobs_batch(raw_jobs: List[Dict]) -> List[Dict]:
    """Parse a batch of raw jobs. Skips empty titles/companies."""
    parsed = []
    seen_keys = set()

    for raw in raw_jobs:
        try:
            job = parse_job(raw)

            # Skip empty jobs
            if not job["title"] or not job["company"]:
                continue

            # Deduplicate within batch
            key = job["dedup_key"]
            if key in seen_keys:
                continue
            seen_keys.add(key)

            parsed.append(job)
        except Exception as e:
            logger.warning(f"Failed to parse job: {e} | raw: {raw}")

    return parsed


# ── Flask Routes ───────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "parser", "timestamp": datetime.utcnow().isoformat()})


@app.route("/parse", methods=["POST"])
def parse_route():
    """
    POST /parse
    Body: { "jobs": [ <raw job dict>, ... ] }
    Returns: { "parsed_jobs": [...], "count": N, "skipped": M }
    """
    body = request.get_json(force=True) or {}
    raw_jobs = body.get("jobs", [])

    if not raw_jobs:
        return jsonify({"error": "No jobs provided"}), 400

    logger.info(f"Parsing {len(raw_jobs)} raw jobs")
    parsed = parse_jobs_batch(raw_jobs)
    skipped = len(raw_jobs) - len(parsed)

    logger.info(f"Parsed: {len(parsed)}, Skipped: {skipped}")
    return jsonify({
        "parsed_jobs": parsed,
        "count": len(parsed),
        "skipped": skipped,
        "parsed_at": datetime.utcnow().isoformat(),
    })


@app.route("/parse/single", methods=["POST"])
def parse_single_route():
    """
    POST /parse/single
    Body: <single raw job dict>
    Returns: <parsed job dict>
    """
    raw = request.get_json(force=True) or {}
    try:
        parsed = parse_job(raw)
        return jsonify(parsed)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    os.makedirs("data/logs", exist_ok=True)
    app.run(host="0.0.0.0", port=5002, debug=False)
