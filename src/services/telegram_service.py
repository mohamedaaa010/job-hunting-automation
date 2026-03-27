"""
Telegram Service - Phase 2
Handles all Telegram interactions:
  - Sends job approval requests to Ashour
  - Handles /approve and /reject commands
  - Sends daily digests and alerts
  - Handles /status, /topjobs, /help commands

Runs as a standalone bot (polling) and as a Flask webhook API.
"""

import os
import json
import logging
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from flask import Flask, request, jsonify
from telegram import Update, Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
import httpx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("data/logs/telegram.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("telegram_service")

flask_app = Flask(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = int(os.environ.get("TELEGRAM_CHAT_ID", "0"))
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")

GENERATOR_SERVICE_URL = os.environ.get("GENERATOR_SERVICE_URL", "http://generator_service:5000")
SCORER_SERVICE_URL = os.environ.get("SCORER_SERVICE_URL", "http://scorer_service:5000")

# ── Supabase Helpers ───────────────────────────────────────────────────────────

async def supabase_get(table: str, filters_str: str = "") -> list:
    """Simple Supabase REST GET."""
    url = f"{SUPABASE_URL}/rest/v1/{table}?{filters_str}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=headers)
        resp.raise_for_status()
        return resp.json()


async def supabase_patch(table: str, row_id: str, data: Dict) -> Dict:
    """Simple Supabase REST PATCH."""
    url = f"{SUPABASE_URL}/rest/v1/{table}?id=eq.{row_id}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.patch(url, headers=headers, json=data)
        resp.raise_for_status()
        return resp.json()


# ── Message Formatters ─────────────────────────────────────────────────────────

def format_job_approval_message(job: Dict, score: Dict) -> str:
    """Format a job for the Telegram approval request message."""
    title = job.get("title", "Unknown Role")
    company = job.get("company", "Unknown Company")
    location = job.get("location", "Unknown")
    remote = job.get("remote_type", "")
    sal_min = job.get("salary_min")
    sal_max = job.get("salary_max")
    total_score = score.get("total_score", 0)
    explanation = score.get("explanation", "")
    red_flags = score.get("red_flags", [])
    job_url = job.get("application_url", "")
    job_id = job.get("source_id", job.get("id", ""))

    # Salary display
    if sal_min and sal_max:
        salary_str = f"€{sal_min:,} – €{sal_max:,}"
    elif sal_min:
        salary_str = f"€{sal_min:,}+"
    else:
        salary_str = "Not specified"

    # Score emoji
    if total_score >= 85:
        score_emoji = "🟢"
    elif total_score >= 70:
        score_emoji = "🟡"
    else:
        score_emoji = "🔴"

    # Red flags
    flags_text = ""
    if red_flags:
        flags_text = "\n⚠️ *Red Flags:*\n" + "\n".join(f"  • {f}" for f in red_flags[:3])

    msg = f"""
{score_emoji} *New Job Match — Your Approval Needed*

📋 *{title}*
🏢 {company}
📍 {location} {f'({remote})' if remote else ''}
💰 {salary_str}
📊 Fit Score: *{total_score}/100*

_{explanation[:200]}..._
{flags_text}

🔗 [View Job]({job_url})

Reply with:
✅ `/approve {job_id}` — Shortlist & generate cover letter
❌ `/reject {job_id}` — Archive this job
""".strip()

    return msg


def format_digest_message(stats: Dict, top_jobs: list) -> str:
    """Format a daily digest message."""
    today = datetime.utcnow().strftime("%A, %d %B %Y")
    msg = f"""
📰 *Daily Job Hunt Digest — {today}*

📊 *Today's Stats:*
• Jobs found: {stats.get('jobs_found', 0)}
• Auto-shortlisted: {stats.get('shortlisted', 0)}
• Awaiting your approval: {stats.get('pending_approval', 0)}
• Archived: {stats.get('archived', 0)}

🏆 *Top Matches:*
"""
    for i, job in enumerate(top_jobs[:5], 1):
        score = job.get("score", 0)
        msg += f"\n{i}. *{job.get('title')}* @ {job.get('company')} — {score}/100"

    if not top_jobs:
        msg += "\nNo strong matches found today."

    msg += "\n\nType /topjobs for details or /status for system health."
    return msg.strip()


# ── Bot Command Handlers ───────────────────────────────────────────────────────

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    await update.message.reply_text(
        "👋 *Job Hunt Bot Active*\n\n"
        "I'll notify you when I find matching jobs and ask for your approval before applying.\n\n"
        "*Commands:*\n"
        "• `/approve <job_id>` — Approve a job application\n"
        "• `/reject <job_id>` — Reject a job\n"
        "• `/topjobs` — Show top 5 current matches\n"
        "• `/status` — System health check\n"
        "• `/pending` — Show jobs awaiting approval\n"
        "• `/help` — Show this message",
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start_command(update, context)


async def approve_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /approve <job_id>."""
    if not context.args:
        await update.message.reply_text("Usage: `/approve <job_id>`", parse_mode="Markdown")
        return

    job_id = context.args[0]
    logger.info(f"Approval received for job_id: {job_id}")

    try:
        # Update approval status in Supabase
        await supabase_patch(
            "approvals",
            job_id,
            {
                "user_response": "approved",
                "user_response_at": datetime.utcnow().isoformat(),
            },
        )

        # Update application status
        apps = await supabase_get("applications", f"job_id=eq.{job_id}")
        if apps:
            app_id = apps[0].get("id")
            await supabase_patch(
                "applications",
                app_id,
                {"status": "shortlisted", "approval_status": "approved"},
            )

        await update.message.reply_text(
            f"✅ *Approved!*\n\nJob `{job_id}` has been shortlisted.\n"
            "I'll generate your cover letter now and notify you when it's ready.",
            parse_mode="Markdown",
        )

        # Trigger cover letter generation
        try:
            jobs = await supabase_get("jobs", f"source_id=eq.{job_id}")
            if jobs:
                async with httpx.AsyncClient() as client:
                    await client.post(
                        f"{GENERATOR_SERVICE_URL}/generate_cover_letter",
                        json={"job": jobs[0], "job_id": job_id},
                        timeout=60,
                    )
        except Exception as e:
            logger.warning(f"Failed to trigger cover letter generation: {e}")

    except Exception as e:
        logger.error(f"Approval failed for {job_id}: {e}")
        await update.message.reply_text(f"❌ Error approving job: {e}")


async def reject_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /reject <job_id>."""
    if not context.args:
        await update.message.reply_text("Usage: `/reject <job_id>`", parse_mode="Markdown")
        return

    job_id = context.args[0]
    logger.info(f"Rejection received for job_id: {job_id}")

    try:
        await supabase_patch(
            "approvals",
            job_id,
            {
                "user_response": "rejected",
                "user_response_at": datetime.utcnow().isoformat(),
            },
        )

        apps = await supabase_get("applications", f"job_id=eq.{job_id}")
        if apps:
            app_id = apps[0].get("id")
            await supabase_patch(
                "applications",
                app_id,
                {"status": "archived", "approval_status": "rejected"},
            )

        await update.message.reply_text(
            f"❌ *Rejected.*\n\nJob `{job_id}` has been archived.",
            parse_mode="Markdown",
        )
    except Exception as e:
        logger.error(f"Rejection failed for {job_id}: {e}")
        await update.message.reply_text(f"Error rejecting job: {e}")


async def topjobs_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /topjobs — show top scoring jobs."""
    try:
        scores = await supabase_get(
            "job_scores",
            "order=total_score.desc&limit=5&select=*,jobs(title,company,location,application_url)",
        )
        if not scores:
            await update.message.reply_text("No scored jobs yet. Check back after the next scrape run.")
            return

        msg = "🏆 *Top Job Matches:*\n\n"
        for i, s in enumerate(scores[:5], 1):
            job = s.get("jobs", {})
            score = s.get("total_score", 0)
            msg += (
                f"{i}. *{job.get('title', 'Unknown')}* @ {job.get('company', '?')}\n"
                f"   Score: {score}/100 | {job.get('location', '')}\n"
                f"   [Apply]({job.get('application_url', '#')})\n\n"
            )

        await update.message.reply_text(msg, parse_mode="Markdown", disable_web_page_preview=True)
    except Exception as e:
        await update.message.reply_text(f"Error fetching top jobs: {e}")


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status — show system health."""
    try:
        total_jobs = await supabase_get("jobs", "select=count")
        pending = await supabase_get("approvals", "user_response=eq.pending&select=count")
        applied = await supabase_get("applications", "status=eq.applied&select=count")

        msg = (
            "⚙️ *System Status*\n\n"
            f"• Total jobs in DB: {len(total_jobs)}\n"
            f"• Pending approvals: {len(pending)}\n"
            f"• Applications sent: {len(applied)}\n"
            f"• Last updated: {datetime.utcnow().strftime('%H:%M UTC')}"
        )
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Status check failed: {e}\n\nServices may be starting up.")


async def pending_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /pending — show jobs awaiting approval."""
    try:
        pending = await supabase_get(
            "approvals",
            "user_response=eq.pending&select=*,jobs(title,company,application_url)",
        )
        if not pending:
            await update.message.reply_text("✅ No jobs pending approval.")
            return

        msg = f"⏳ *{len(pending)} job(s) awaiting your decision:*\n\n"
        for p in pending[:5]:
            job = p.get("jobs", {})
            job_id = p.get("job_id", "")
            msg += (
                f"• *{job.get('title', '?')}* @ {job.get('company', '?')}\n"
                f"  `/approve {job_id}` | `/reject {job_id}`\n\n"
            )

        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"Error fetching pending jobs: {e}")


# ── Flask API (called by n8n) ──────────────────────────────────────────────────

@flask_app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "telegram", "timestamp": datetime.utcnow().isoformat()})


@flask_app.route("/send/approval", methods=["POST"])
def send_approval_route():
    """
    POST /send/approval
    Body: { "job": <job dict>, "score": <score dict> }
    Sends a Telegram approval request to Ashour.
    """
    body = request.get_json(force=True) or {}
    job = body.get("job", {})
    score = body.get("score", {})

    if not job or not score:
        return jsonify({"error": "job and score required"}), 400

    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        message = format_job_approval_message(job, score)

        async def _send():
            await bot.send_message(
                chat_id=TELEGRAM_CHAT_ID,
                text=message,
                parse_mode="Markdown",
                disable_web_page_preview=False,
            )

        asyncio.run(_send())
        logger.info(f"Approval request sent for: {job.get('title')}")
        return jsonify({"sent": True, "job_title": job.get("title")})
    except Exception as e:
        logger.error(f"Failed to send approval: {e}")
        return jsonify({"error": str(e)}), 500


@flask_app.route("/send/alert", methods=["POST"])
def send_alert_route():
    """
    POST /send/alert
    Body: { "message": "...", "parse_mode": "Markdown" }
    Send a plain alert message.
    """
    body = request.get_json(force=True) or {}
    message = body.get("message", "")

    if not message:
        return jsonify({"error": "message required"}), 400

    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)

        async def _send():
            await bot.send_message(
                chat_id=TELEGRAM_CHAT_ID,
                text=message,
                parse_mode=body.get("parse_mode", "Markdown"),
            )

        asyncio.run(_send())
        return jsonify({"sent": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@flask_app.route("/send/digest", methods=["POST"])
def send_digest_route():
    """
    POST /send/digest
    Body: { "stats": {...}, "top_jobs": [...] }
    """
    body = request.get_json(force=True) or {}
    stats = body.get("stats", {})
    top_jobs = body.get("top_jobs", [])

    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        message = format_digest_message(stats, top_jobs)

        async def _send():
            await bot.send_message(
                chat_id=TELEGRAM_CHAT_ID,
                text=message,
                parse_mode="Markdown",
            )

        asyncio.run(_send())
        return jsonify({"sent": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Bot Runner ─────────────────────────────────────────────────────────────────

def run_bot():
    """Run the Telegram bot in polling mode."""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set. Cannot start bot.")
        return

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("approve", approve_command))
    app.add_handler(CommandHandler("reject", reject_command))
    app.add_handler(CommandHandler("topjobs", topjobs_command))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(CommandHandler("pending", pending_command))

    logger.info("Telegram bot starting (polling mode)...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    import threading
    os.makedirs("data/logs", exist_ok=True)

    # Run Flask API in a thread, bot in main thread
    flask_thread = threading.Thread(
        target=lambda: flask_app.run(host="0.0.0.0", port=5005, debug=False),
        daemon=True,
    )
    flask_thread.start()
    run_bot()
