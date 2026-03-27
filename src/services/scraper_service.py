"""
Scraper Service - Phase 2
Scrapes jobs from EnglishJobs.de, StepStone.de, and LinkedIn using Playwright.
Runs as a Flask API; called by n8n workflows.
"""

import os
import json
import random
import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from flask import Flask, request, jsonify
from playwright.async_api import async_playwright, Page, Browser
import yaml

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("data/logs/scraper.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("scraper_service")

app = Flask(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "../../config/job_sources.yaml")

def load_config() -> Dict:
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)

USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]

# ── Helpers ────────────────────────────────────────────────────────────────────

def random_delay(base_ms: int) -> float:
    """Add ±20% jitter to delay to look more human."""
    jitter = base_ms * 0.2
    return (base_ms + random.uniform(-jitter, jitter)) / 1000


async def get_browser(playwright) -> Browser:
    return await playwright.chromium.launch(
        headless=True,
        args=["--no-sandbox", "--disable-setuid-sandbox"],
    )


async def new_page(browser: Browser) -> Page:
    context = await browser.new_context(
        user_agent=random.choice(USER_AGENTS),
        viewport={"width": 1280, "height": 720},
        locale="en-US",
    )
    page = await context.new_page()
    return page


def save_raw_payload(source: str, data: Any):
    """Save raw payload for debugging."""
    os.makedirs("data/raw_payloads", exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    path = f"data/raw_payloads/{source}_{ts}.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)
    logger.info(f"Raw payload saved: {path}")


# ── EnglishJobs Scraper ────────────────────────────────────────────────────────

async def scrape_englishjobs(keywords: List[str], max_pages: int = 5) -> List[Dict]:
    """Scrape EnglishJobs.de for job listings."""
    jobs = []
    config = load_config()
    delay_ms = config["sources"]["englishjobs"]["rate_limit"]["delay_between_requests_ms"]

    async with async_playwright() as p:
        browser = await get_browser(p)
        try:
            for keyword in keywords:
                logger.info(f"[EnglishJobs] Searching: '{keyword}'")
                page = await new_page(browser)

                search_url = f"https://www.englishjobs.de/search?q={keyword.replace(' ', '+')}&location=Germany"
                await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
                await asyncio.sleep(random_delay(delay_ms))

                for page_num in range(1, max_pages + 1):
                    logger.info(f"[EnglishJobs] Page {page_num} for '{keyword}'")
                    try:
                        # Wait for job listings to load
                        await page.wait_for_selector(".job-listing, .job-item, article", timeout=10000)
                    except Exception:
                        logger.warning(f"[EnglishJobs] No job listings found on page {page_num}")
                        break

                    # Extract all job cards
                    job_cards = await page.query_selector_all(".job-listing, .job-item, article.job")

                    if not job_cards:
                        logger.info(f"[EnglishJobs] No more jobs on page {page_num}")
                        break

                    for card in job_cards:
                        try:
                            title_el = await card.query_selector("h2, h3, .job-title, [class*='title']")
                            company_el = await card.query_selector(".company-name, .company, [class*='company']")
                            location_el = await card.query_selector(".job-location, .location, [class*='location']")
                            salary_el = await card.query_selector(".job-salary, .salary, [class*='salary']")
                            link_el = await card.query_selector("a[href]")
                            date_el = await card.query_selector(".date-posted, .date, time")

                            title = await title_el.inner_text() if title_el else ""
                            company = await company_el.inner_text() if company_el else ""
                            location = await location_el.inner_text() if location_el else ""
                            salary = await salary_el.inner_text() if salary_el else ""
                            link = await link_el.get_attribute("href") if link_el else ""
                            date_posted = await date_el.inner_text() if date_el else ""

                            if not link.startswith("http"):
                                link = "https://www.englishjobs.de" + link

                            if title and company:
                                jobs.append({
                                    "source": "englishjobs",
                                    "source_id": link.split("/")[-1] if link else "",
                                    "title": title.strip(),
                                    "company": company.strip(),
                                    "location": location.strip(),
                                    "salary_raw": salary.strip(),
                                    "application_url": link,
                                    "source_url": search_url,
                                    "date_posted_raw": date_posted.strip(),
                                    "search_keyword": keyword,
                                    "scraped_at": datetime.utcnow().isoformat(),
                                })
                        except Exception as e:
                            logger.warning(f"[EnglishJobs] Error parsing card: {e}")
                            continue

                    # Try to go to next page
                    next_btn = await page.query_selector("a.next-page, a[rel='next'], .pagination .next")
                    if next_btn:
                        await next_btn.click()
                        await asyncio.sleep(random_delay(delay_ms))
                    else:
                        break

                await page.close()
                await asyncio.sleep(random_delay(delay_ms))

        except Exception as e:
            logger.error(f"[EnglishJobs] Fatal error: {e}")
        finally:
            await browser.close()

    logger.info(f"[EnglishJobs] Total jobs scraped: {len(jobs)}")
    save_raw_payload("englishjobs", jobs)
    return jobs


# ── StepStone Scraper ──────────────────────────────────────────────────────────

async def scrape_stepstone(keywords: List[str], max_pages: int = 5) -> List[Dict]:
    """Scrape StepStone.de for job listings."""
    jobs = []
    config = load_config()
    delay_ms = config["sources"]["stepstone"]["rate_limit"]["delay_between_requests_ms"]

    async with async_playwright() as p:
        browser = await get_browser(p)
        try:
            for keyword in keywords:
                logger.info(f"[StepStone] Searching: '{keyword}'")
                page = await new_page(browser)

                # StepStone search URL
                search_url = (
                    f"https://www.stepstone.de/work/{keyword.replace(' ', '-')}"
                    f"?where=Deutschland&radius=50&language=2"  # language=2 = English jobs
                )
                await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
                await asyncio.sleep(random_delay(delay_ms))

                # Accept cookies if prompted
                try:
                    cookie_btn = await page.query_selector("button[id*='accept'], button[class*='accept-cookie']")
                    if cookie_btn:
                        await cookie_btn.click()
                        await asyncio.sleep(1)
                except Exception:
                    pass

                for page_num in range(1, max_pages + 1):
                    logger.info(f"[StepStone] Page {page_num} for '{keyword}'")
                    try:
                        await page.wait_for_selector("article.job-ad, [data-at='job-item'], .res-1r3r3po", timeout=10000)
                    except Exception:
                        logger.warning(f"[StepStone] No job listings found on page {page_num}")
                        break

                    job_cards = await page.query_selector_all(
                        "article.job-ad, [data-at='job-item'], [class*='JobCard']"
                    )

                    if not job_cards:
                        break

                    for card in job_cards:
                        try:
                            title_el = await card.query_selector("h2, [data-at='job-item-title'], [class*='title']")
                            company_el = await card.query_selector("[data-at='job-item-company-name'], [class*='company']")
                            location_el = await card.query_selector("[data-at='job-item-location'], [class*='location']")
                            salary_el = await card.query_selector("[data-at='job-item-salary'], [class*='salary']")
                            link_el = await card.query_selector("a[href]")

                            title = await title_el.inner_text() if title_el else ""
                            company = await company_el.inner_text() if company_el else ""
                            location = await location_el.inner_text() if location_el else ""
                            salary = await salary_el.inner_text() if salary_el else ""
                            link = await link_el.get_attribute("href") if link_el else ""

                            if not link.startswith("http"):
                                link = "https://www.stepstone.de" + link

                            if title and company:
                                jobs.append({
                                    "source": "stepstone",
                                    "source_id": link.split("-")[-1].split("?")[0] if link else "",
                                    "title": title.strip(),
                                    "company": company.strip(),
                                    "location": location.strip(),
                                    "salary_raw": salary.strip(),
                                    "application_url": link,
                                    "source_url": search_url,
                                    "date_posted_raw": "",
                                    "search_keyword": keyword,
                                    "scraped_at": datetime.utcnow().isoformat(),
                                })
                        except Exception as e:
                            logger.warning(f"[StepStone] Error parsing card: {e}")
                            continue

                    # Paginate
                    next_btn = await page.query_selector("a[rel='next'], [data-at='pagination-next']")
                    if next_btn:
                        await next_btn.click()
                        await asyncio.sleep(random_delay(delay_ms))
                    else:
                        break

                await page.close()
                await asyncio.sleep(random_delay(delay_ms))

        except Exception as e:
            logger.error(f"[StepStone] Fatal error: {e}")
        finally:
            await browser.close()

    logger.info(f"[StepStone] Total jobs scraped: {len(jobs)}")
    save_raw_payload("stepstone", jobs)
    return jobs


# ── Job Detail Fetcher ─────────────────────────────────────────────────────────

async def fetch_job_detail(url: str, source: str) -> str:
    """Fetch the full job description from a job's detail page."""
    async with async_playwright() as p:
        browser = await get_browser(p)
        try:
            page = await new_page(browser)
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)

            if source == "englishjobs":
                desc_el = await page.query_selector(".job-description, .description, [class*='description']")
            elif source == "stepstone":
                desc_el = await page.query_selector("[data-at='jobad-description'], .job-details, [class*='description']")
            else:
                desc_el = await page.query_selector(".description, [class*='description']")

            if desc_el:
                return await desc_el.inner_text()
            # Fallback: return body text
            return await page.inner_text("body")
        except Exception as e:
            logger.error(f"Failed to fetch job detail from {url}: {e}")
            return ""
        finally:
            await browser.close()


# ── Flask Routes ───────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "scraper", "timestamp": datetime.utcnow().isoformat()})


@app.route("/scrape/englishjobs", methods=["POST"])
def scrape_englishjobs_route():
    """
    POST /scrape/englishjobs
    Body: { "keywords": ["Investment Analyst", ...], "max_pages": 3 }
    Returns: { "jobs": [...], "count": N, "source": "englishjobs" }
    """
    body = request.get_json(force=True) or {}
    keywords = body.get("keywords", ["Investment Analyst", "Financial Analyst", "Data Analyst"])
    max_pages = body.get("max_pages", 3)

    logger.info(f"Scraping EnglishJobs for: {keywords}")
    try:
        jobs = asyncio.run(scrape_englishjobs(keywords, max_pages))
        return jsonify({"jobs": jobs, "count": len(jobs), "source": "englishjobs"})
    except Exception as e:
        logger.error(f"EnglishJobs scrape failed: {e}")
        return jsonify({"error": str(e), "jobs": [], "count": 0}), 500


@app.route("/scrape/stepstone", methods=["POST"])
def scrape_stepstone_route():
    """
    POST /scrape/stepstone
    Body: { "keywords": ["Investment Analyst", ...], "max_pages": 3 }
    Returns: { "jobs": [...], "count": N, "source": "stepstone" }
    """
    body = request.get_json(force=True) or {}
    keywords = body.get("keywords", ["Investment Analyst", "Financial Analyst"])
    max_pages = body.get("max_pages", 3)

    logger.info(f"Scraping StepStone for: {keywords}")
    try:
        jobs = asyncio.run(scrape_stepstone(keywords, max_pages))
        return jsonify({"jobs": jobs, "count": len(jobs), "source": "stepstone"})
    except Exception as e:
        logger.error(f"StepStone scrape failed: {e}")
        return jsonify({"error": str(e), "jobs": [], "count": 0}), 500


@app.route("/scrape/job_detail", methods=["POST"])
def fetch_job_detail_route():
    """
    POST /scrape/job_detail
    Body: { "url": "...", "source": "englishjobs" }
    Returns: { "description": "..." }
    """
    body = request.get_json(force=True) or {}
    url = body.get("url", "")
    source = body.get("source", "unknown")

    if not url:
        return jsonify({"error": "url is required"}), 400

    try:
        description = asyncio.run(fetch_job_detail(url, source))
        return jsonify({"description": description, "url": url})
    except Exception as e:
        logger.error(f"Job detail fetch failed: {e}")
        return jsonify({"error": str(e), "description": ""}), 500


@app.route("/scrape/all", methods=["POST"])
def scrape_all_route():
    """
    POST /scrape/all
    Scrapes all enabled sources and returns combined results.
    Body: { "keywords": [...], "max_pages": 3 }
    """
    body = request.get_json(force=True) or {}
    keywords = body.get("keywords", ["Investment Analyst", "Financial Analyst", "Data Analyst", "Credit Analyst"])
    max_pages = body.get("max_pages", 3)

    all_jobs = []
    errors = []

    # EnglishJobs
    try:
        ej_jobs = asyncio.run(scrape_englishjobs(keywords, max_pages))
        all_jobs.extend(ej_jobs)
    except Exception as e:
        errors.append(f"englishjobs: {str(e)}")

    # StepStone
    try:
        ss_jobs = asyncio.run(scrape_stepstone(keywords, max_pages))
        all_jobs.extend(ss_jobs)
    except Exception as e:
        errors.append(f"stepstone: {str(e)}")

    return jsonify({
        "jobs": all_jobs,
        "count": len(all_jobs),
        "errors": errors,
        "scraped_at": datetime.utcnow().isoformat(),
    })


if __name__ == "__main__":
    os.makedirs("data/logs", exist_ok=True)
    os.makedirs("data/raw_payloads", exist_ok=True)
    app.run(host="0.0.0.0", port=5001, debug=False)
