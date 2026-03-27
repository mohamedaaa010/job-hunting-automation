# n8n Workflow Import Guide

## Overview

You have 5 pre-configured n8n workflows ready to import. These automate your entire job hunting pipeline: scraping, parsing, scoring, getting approvals, and generating cover letters.

## Prerequisites

- ✅ n8n running on GCP (docker-compose up -d)
- ✅ SSH tunnel to localhost:5678 (or direct access if using HTTPS)
- ✅ All 5 workflow JSON files in `workflows/n8n_workflows/`
- ✅ Python services running (scraper, parser, scorer, generator, telegram)

## Workflow Descriptions

| # | Name | Trigger | Purpose |
|---|------|---------|---------|
| 1 | Job Ingestion | 9am & 6pm daily | Scrape jobs → Parse → Score |
| 2 | Job Scoring | Manual | Score a batch of jobs |
| 3 | Daily Digest | 8pm daily | Send summary of top jobs to Telegram |
| 4 | Approval Handler | Manual | Route jobs to Telegram for approval |
| 5 | Document Generation | Every 5 min | Generate cover letters for approved jobs |

## Import Method A: Automated Script

**Fastest way to import all workflows at once.**

### Step 1: Start SSH Tunnel (if accessing from remote)

```bash
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208
# Keep this terminal open
```

### Step 2: Run Import Script

In a new terminal, from your project folder:

```bash
cd /Users/ashourmacbook/Documents/Claude/Projects/Job\ Hunting\ Automation
bash import_workflows.sh
```

**Expected output:**
```
🚀 Importing n8n workflows from ./workflows/n8n_workflows
   Target: http://localhost:5678

📡 Checking n8n connectivity...
✅ n8n is reachable

📥 Importing: 1_job_ingestion.json
   ✅ Success (ID: abc123def...)
📥 Importing: 2_job_scoring.json
   ✅ Success (ID: xyz789...)
[... and so on for all 5 workflows ...]

✅ Import complete!
```

## Import Method B: Manual (Web Interface)

**If the script fails or you prefer to import manually.**

### Step 1: Access n8n Web UI

Open your browser to:
- Via SSH tunnel: `http://localhost:5678`
- Via direct IP: `http://34.141.75.208:5678` (may require HTTPS workaround)

### Step 2: Create/Login to Account

On first visit, create an account:
- Email: your email
- Password: something secure
- Click "Sign up"

### Step 3: Import Each Workflow

1. Click the **"+"** button in the left sidebar
2. Select **"Import from file"**
3. Navigate to: `workflows/n8n_workflows/1_job_ingestion.json`
4. Click **"Import"**
5. Review the workflow (you should see nodes for scraping, parsing, scoring)
6. Click **"Save"** to save locally
7. Repeat for workflows 2-5

## Activation & Testing

### Activate Workflows

Each imported workflow has a toggle switch (top-right corner). **Turn it on** for workflows to run on schedule.

### Test Workflow 1 (Job Ingestion)

1. Open Workflow 1: Job Ingestion
2. Click **"Execute Workflow"** button (play icon)
3. Watch the execution:
   - Node 1: Schedule trigger (skips, since manual execution)
   - Node 2: Calls `http://localhost:5001/scrape/all` → returns job listings
   - Node 3: Calls `http://localhost:5002/parse` → parses HTML
   - Node 4: Calls `http://localhost:5003/score/batch` → scores with Claude
   - Watch for results or errors in the execution log

### Expected Results

If all services are running correctly:

✅ **Workflow completes successfully** = All services reachable

❌ **Error: "ECONNREFUSED localhost:5001"** = Scraper service not running
```bash
# Restart services on GCP:
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt && docker-compose restart
```

❌ **Error: "ANTHROPIC_API_KEY not set"** = Scorer/Generator need credentials
- Edit `.env` on GCP and add: `ANTHROPIC_API_KEY=sk-proj-...`
- Restart: `docker-compose restart scorer_service generator_service`

## Workflow Details

### Workflow 1: Job Ingestion (Scheduled at 9am & 6pm)

```
Schedule (cron: 0 9,18)
  ↓
Scrape All Sources (POST http://localhost:5001/scrape/all)
  ↓
Parse Jobs (POST http://localhost:5002/parse)
  ↓
Score Jobs (POST http://localhost:5003/score/batch)
  ↓
Save to Database (upsert to Supabase)
  ↓
[If score >= 85] Auto-shortlist
[If score 70-84] Route to Workflow 4 (Approval)
[If score < 70] Archive
```

### Workflow 2: Job Scoring & Routing (Manual)

Useful for scoring jobs you've found manually (not via scraper).

Input format:
```json
{
  "jobs": [
    {
      "title": "Investment Analyst",
      "company": "Goldman Sachs",
      "description": "Looking for...",
      "url": "..."
    }
  ]
}
```

### Workflow 3: Daily Digest (8pm)

Sends a Telegram message summarizing:
- Total jobs found today
- Top 3 matches (highest scores)
- Jobs awaiting approval

### Workflow 4: Approval Handler (Manual)

Routes a job to Telegram for your approval:
- Shows job title, company, score
- Inline buttons: `/approve <job_id>` or `/reject <job_id>`
- User responds via Telegram
- Approved jobs → Workflow 5 (Cover Letter Generation)

### Workflow 5: Document Generation (Every 5 min)

Checks approval queue and generates cover letters:
- Triggers every 5 minutes
- Fetches pending approvals from Telegram service
- For each approved job: calls `http://localhost:5004/generate_cover_letter`
- Claude Opus generates tailored cover letter
- Saves to `data/generated_documents/`
- Notifies user via Telegram

## Troubleshooting

### Workflows appear but execute_workflow button is greyed out

**Cause:** Workflows not activated
**Fix:** Click the toggle switch (top-right) to activate

### "Execution timed out"

**Cause:** Services responding slowly (especially Claude API)
**Fix:** Check service logs:
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt
docker logs job_hunt_scorer -f  # Watch scorer logs
docker logs job_hunt_generator -f  # Watch generator logs
```

### "Authentication failed" on Telegram service

**Cause:** Missing or invalid `TELEGRAM_BOT_TOKEN` in .env
**Fix:**
```bash
# On GCP server
nano .env
# Add: TELEGRAM_BOT_TOKEN=123456:ABC-def...
docker-compose restart telegram_service
```

### Workflows don't run on schedule

**Cause:** Workflows not activated
**Fix:** Go to each workflow → click toggle to ON

## Next Steps

1. ✅ Import workflows (use script or manual method)
2. ✅ Activate all 5 workflows (toggle switch)
3. ✅ Test Workflow 1 (Job Ingestion) manually
4. ✅ Fill in missing `.env` vars (ANTHROPIC_API_KEY, Telegram details)
5. ⏳ Wait for first scheduled run (9am or 6pm)
6. ✅ Check Telegram for first digest message (8pm)
7. 🎉 Approve jobs via Telegram → watch cover letters generate

## Quick Reference: Service Ports

- **n8n**: 5678 (orchestration & UI)
- **Scraper**: 5001 (Playwright-based web scraping)
- **Parser**: 5002 (HTML parsing)
- **Scorer**: 5003 (Claude Haiku scoring)
- **Generator**: 5004 (Claude Opus cover letter generation)
- **Telegram Bot**: 5005 (notifications & approvals)

## Support

If something breaks:

1. Check service health: `docker-compose ps` (all should be "Up")
2. View logs: `docker-compose logs -f <service_name>`
3. Restart services: `docker-compose restart`
4. Check n8n logs: Click the "?" icon → "Help" → "About" to see n8n version
5. Re-read the error in the workflow execution log (top-right)
