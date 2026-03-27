# Phase 3: n8n Workflow Setup & Import

**Status:** Ready to import workflows into n8n

This document covers the final setup step: importing 5 pre-configured n8n workflows into your GCP instance.

## Quick Start (5 minutes)

### Step 1: SSH Tunnel (Keep Open)

```bash
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208
```

This tunnels n8n's web interface to your local machine.

### Step 2: Import Workflows

In a new terminal:

```bash
cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation
bash import_workflows.sh
```

Or use Python:

```bash
python3 import_workflows.py
```

### Step 3: Activate & Test

1. Open http://localhost:5678
2. Go to "Workflows" tab
3. For each workflow: toggle ON
4. Open "1. Job Ingestion" → click "Execute Workflow"
5. Watch it run through all nodes

**Done!** Workflows will now run on their schedules.

---

## System Architecture (For Reference)

```
┌─────────────────────────────────────────────────────────────┐
│                      GCP Instance                           │
│                  (ashour@34.141.75.208)                     │
│                                                             │
│  Docker Containers:                                        │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ n8n Orchestrator (port 5678)                        │  │
│  │ ├─ Workflow 1: Job Ingestion (9am, 6pm)             │  │
│  │ ├─ Workflow 2: Job Scoring (manual)                 │  │
│  │ ├─ Workflow 3: Daily Digest (8pm)                   │  │
│  │ ├─ Workflow 4: Approval Handler (manual)            │  │
│  │ └─ Workflow 5: Document Generation (every 5 min)    │  │
│  └─────────────────────────────────────────────────────┘  │
│                          ↓↑                                │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Python Services                                     │  │
│  │ ├─ Scraper (5001): Playwright + Flask              │  │
│  │ ├─ Parser (5002): BeautifulSoup + Flask            │  │
│  │ ├─ Scorer (5003): Claude Haiku + Flask             │  │
│  │ ├─ Generator (5004): Claude Opus + Flask           │  │
│  │ └─ Telegram Bot (5005): python-telegram-bot        │  │
│  └─────────────────────────────────────────────────────┘  │
│                          ↓↑                                │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ External Services                                   │  │
│  │ ├─ Supabase (PostgreSQL) - Job storage             │  │
│  │ ├─ Telegram API - Notifications & approvals        │  │
│  │ └─ Anthropic Claude API - Scoring & generation     │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
         ↑↓ (SSH Tunnel: localhost:5678)
    Your Mac Browser
```

---

## Workflow Execution Flow

### Job Discovery Loop

```
[9am / 6pm Trigger]
        ↓
[Scraper] → Fetch jobs from EnglishJobs.de, StepStone.de
        ↓
[Parser] → Extract title, company, requirements, salary
        ↓
[Scorer] → Claude Haiku scores fit (0-100)
        ↓
    ┌──────┴──────┬──────────┐
    ↓             ↓          ↓
  ≥85        70-84         <70
   ↓             ↓          ↓
[Auto-        [Telegram]  [Archive]
Shortlist]    Approval
   ↓             ↓
Saved to   [User replies]
Database        ↓
        [Workflow 5]
           ↓
    [Claude Opus]
    Generate cover
        letter
           ↓
    [Telegram]
    "Your cover
     letter is
     ready!"
```

---

## Pre-Import Checklist

Before running the import script, verify:

- [ ] GCP instance is running (`docker-compose ps` shows 6 services)
- [ ] All services are healthy (green "Up" status)
- [ ] SSH tunnel to n8n is open in another terminal
- [ ] You can access http://localhost:5678 in your browser
- [ ] .env file on GCP has required API keys (at least ANTHROPIC_API_KEY)

### Check Service Health

```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt
docker-compose ps

# Output should show:
# CONTAINER ID   IMAGE       STATUS      PORTS
# xxx            n8n:latest  Up 10 min   0.0.0.0:5678->5678/tcp
# xxx            python:...  Up 10 min   0.0.0.0:5001->5001/tcp
# [... etc for all 6 services ...]
```

If any service is not "Up", restart:

```bash
docker-compose restart
docker-compose logs -f  # Watch logs while it starts
```

---

## Workflow Import Methods

### Method 1: Bash Script (Recommended)

```bash
bash import_workflows.sh
```

✅ Works on macOS/Linux
✅ Automatic error handling
✅ Fastest

### Method 2: Python Script

```bash
python3 import_workflows.py
```

✅ Works on any platform with Python 3.8+
✅ Better error messages
✅ Can specify custom n8n URL

Example with custom URL:
```bash
python3 import_workflows.py http://34.141.75.208:5678
```

### Method 3: Manual Web UI

1. Open http://localhost:5678
2. Create an account
3. Click "+" → "Import from file"
4. Select each JSON from `workflows/n8n_workflows/`
5. Click "Save"

✅ Good for learning n8n
⚠️ Time-consuming (5 min per workflow)

---

## After Import: Activation & Testing

### Activate All Workflows

Each workflow has a toggle switch (top-right corner of the workflow editor).

1. Open each workflow (1 through 5)
2. Click the toggle → **ON**
3. Verify the toggle is blue/active
4. Close the editor

### Test Workflow 1: Job Ingestion

1. Open "1. Job Ingestion"
2. Click "Execute Workflow" (play icon, bottom-right)
3. Watch the execution log:

```
Node "Schedule (9am & 6pm)" - Skipped (manual execution)
Node "Scrape All Sources" - Running...
  [Calling http://localhost:5001/scrape/all]
  [Returns: 12 jobs found]
Node "Parse Jobs" - Running...
  [Calling http://localhost:5002/parse]
  [Returns: 12 parsed jobs]
Node "Score Jobs" - Running...
  [Calling http://localhost:5003/score/batch]
  [Returns: scores 45-92]
Node "Save to Database" - Running...
  [Saved 12 jobs to Supabase]
  [Routed 3 to approval queue (70-84 score)]
  [Auto-shortlisted 4 (≥85 score)]
Workflow Execution Completed Successfully ✅
```

### What Each Node Does

| Node | What It Calls | Expects | Returns |
|------|---------------|---------|---------|
| Schedule | n8n scheduler | Cron time | Trigger at specified time |
| Scrape | Scraper (5001) | Keywords, max_pages | Raw HTML job listings |
| Parse | Parser (5002) | HTML listings | Extracted JSON jobs |
| Score | Scorer (5003) | Jobs JSON | Jobs with score field |
| Save | Telegram (5005) | Jobs + scores | Routed to database/approval/archive |

---

## Common Issues & Fixes

### Import Script Fails: "Cannot reach n8n"

```bash
# Check SSH tunnel is open:
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208

# Keep this terminal open and run script in a new terminal
```

### Workflows Import but Don't Execute

**Cause:** Services (scraper, parser, scorer) not running

**Fix:**
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt
docker-compose ps  # Check status
docker-compose restart  # Restart all
```

### "ANTHROPIC_API_KEY not found" Error

**Cause:** Scorer or Generator service missing API key

**Fix:**
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
nano ~/job_hunt/.env

# Add or update:
ANTHROPIC_API_KEY=sk-proj-your-key-here

# Save: Ctrl+O, Enter, Ctrl+X
docker-compose restart scorer_service generator_service
```

### Telegram Service Fails

**Cause:** Missing or invalid Telegram credentials

**Fix:**
```bash
nano ~/job_hunt/.env

# Add:
TELEGRAM_BOT_TOKEN=123456:ABC-defGHIjklMNOpqrSTUvwxyz
TELEGRAM_CHAT_ID=987654321
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_SERVICE_KEY=eyJhb...

docker-compose restart telegram_service
```

---

## Next: Approval Flow

Once workflows are imported and activated:

### Day 1: First Ingestion Run

- 9am: Workflow 1 runs automatically
- Jobs are scored and routed:
  - **≥85:** Auto-shortlisted
  - **70-84:** Telegram approval request sent
  - **<70:** Archived

### Day 1: Approve Jobs via Telegram

1. You receive: "New job match: Investment Analyst @ Goldman Sachs (Score: 78/100)"
2. You reply: `/approve 42` or `/reject 42`
3. Workflow 4 captures your approval
4. Approved job → Workflow 5 (Cover Letter Generation)

### Day 1: Cover Letters Generated

- Workflow 5 runs every 5 minutes
- For each approved job: Claude Opus generates tailored cover letter
- Saved to `data/generated_documents/`
- Telegram notifies: "✅ Cover letter ready: Investment_Analyst_Goldman_Sachs.docx"

### Day 1: 8pm Daily Digest

- Workflow 3 sends summary:
  - Total jobs found: 12
  - Auto-shortlisted: 4
  - Approved by you: 2
  - Top match: Senior Analyst @ McKinsey (Score: 92)

---

## File Locations

```
~/job_hunt/
├── docker-compose.yml          # Docker services definition
├── .env                        # API keys & secrets
├── src/services/               # Python service source code
├── workflows/n8n_workflows/    # 5 workflow JSON files
├── config/                     # Job sources, profile, cover letter style
├── data/                       # Scraping output
│   ├── logs/                   # Service logs
│   ├── generated_documents/    # Cover letters (generated)
│   ├── screenshots/            # Job page screenshots
│   └── raw_payloads/           # Raw HTML responses
└── start_services.sh           # Quick start script
```

---

## Phase Completion

Phase 3 is complete when:

✅ All 5 workflows imported into n8n
✅ All workflows activated (toggles ON)
✅ Workflow 1 executes successfully
✅ Services log shows successful API calls

**Phase 4 (Next):** Build approval queue dashboard + resume tailoring
**Phase 5 (Later):** Playwright form-filling for auto-apply

---

## Support & Logs

### View n8n Web UI Logs

In the n8n editor, click the "?" icon → "Help" → "Logs"

### View Service Logs

```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt

# Watch all services:
docker-compose logs -f

# Watch specific service:
docker logs job_hunt_scraper -f
docker logs job_hunt_scorer -f
docker logs job_hunt_generator -f
docker logs job_hunt_telegram -f
```

### Check Database (Supabase)

1. Open https://supabase.com
2. Login with your Supabase account
3. Navigate to project
4. Go to "Table Editor"
5. View `jobs` and `approvals` tables

---

## You're All Set! 🎉

Your job hunting automation is ready to run. Once you activate the workflows, they'll:

- Scrape job sites every morning and evening
- Score each job with Claude
- Ask for your approval on borderline matches
- Generate personalized cover letters
- Send you Telegram notifications

Next: Sit back and watch cover letters generate automatically!
