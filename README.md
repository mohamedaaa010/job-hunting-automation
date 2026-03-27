# 🎯 Job Hunting Automation System

**Automated job search, scoring, and cover letter generation using n8n orchestration + Claude AI**

A complete, production-ready system that automates your entire job hunting pipeline: scraping job listings from multiple sources, intelligently scoring them with Claude, routing to Telegram for approval, and generating personalized cover letters.

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Google Cloud Platform account (or any Linux VM)
- SSH access to your deployment server
- API keys: Anthropic Claude, Telegram Bot, Supabase

### 30-Second Setup

```bash
# 1. Clone repo
git clone https://github.com/yourusername/job-hunting-automation.git
cd job-hunting-automation

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Deploy to GCP
bash deploy_to_gcloud.sh

# 4. Import workflows
bash import_workflows.sh

# 5. Start using!
# Open http://localhost:5678 → Activate workflows → Done!
```

See [QUICK_START.md](./QUICK_START.md) for detailed steps.

---

## 📋 Features

### ✅ Fully Automated Job Discovery
- **Scrapes** EnglishJobs.de, StepStone.de, and more
- **Parses** job listings into structured data (title, company, requirements, salary)
- **Scores** each job 0-100 using Claude Haiku (custom AI scoring)
- **Routes** jobs to approval queue or auto-shortlist

### ✅ Intelligent Scoring & Routing
- **Score ≥ 85**: Auto-shortlist (save time!)
- **Score 70-84**: Send Telegram for your approval
- **Score < 70**: Archive (keep looking)

### ✅ Telegram Integration
- Receive job notifications with score
- Approve/reject via Telegram commands
- Daily digest at 8pm (top matches summary)

### ✅ AI-Powered Cover Letters
- Claude Opus generates personalized cover letters
- Matches your profile to job requirements
- Ready to copy-paste

### ✅ Scheduled Automation
- **9am & 6pm**: Auto-scrape jobs
- **8pm**: Daily digest
- **Every 5 min**: Generate cover letters for approved jobs

### ✅ Extensible Architecture
- Modular Python services (Flask APIs)
- n8n workflow orchestration (visual UI)
- Easy to customize scoring rules
- Can add more job sources easily

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    GCP VM (e2-medium)                   │
│                 ashour@34.141.75.208                    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Docker Compose Network (job_hunt_net)          │   │
│  │                                                 │   │
│  │  ┌──────────────────────────────────────────┐   │   │
│  │  │  n8n Orchestrator (port 5678)            │   │   │
│  │  │  • Workflow 1: Job Ingestion (9am, 6pm) │   │   │
│  │  │  • Workflow 2: Job Scoring (manual)      │   │   │
│  │  │  • Workflow 3: Daily Digest (8pm)        │   │   │
│  │  │  • Workflow 4: Approval Handler          │   │   │
│  │  │  • Workflow 5: Cover Letter Generation   │   │   │
│  │  └──────────────────────────────────────────┘   │   │
│  │                                                 │   │
│  │  ┌──────────────────────────────────────────┐   │   │
│  │  │  Python Services (Flask APIs)            │   │   │
│  │  │  ├─ Scraper (5001) - Playwright         │   │   │
│  │  │  ├─ Parser (5002) - BeautifulSoup       │   │   │
│  │  │  ├─ Scorer (5003) - Claude Haiku        │   │   │
│  │  │  ├─ Generator (5004) - Claude Opus      │   │   │
│  │  │  └─ Telegram Bot (5005) - Notifications │   │   │
│  │  └──────────────────────────────────────────┘   │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  External Services:                                    │
│  ├─ Supabase (PostgreSQL) - Job storage              │
│  ├─ Anthropic Claude API - AI scoring & generation   │
│  ├─ Telegram Bot API - User notifications            │
│  └─ Job websites - Data source                       │
└─────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
job-hunting-automation/
├── README.md                          # This file
├── QUICK_START.md                     # Fast setup guide
├── WORKFLOW_IMPORT_GUIDE.md           # How to import workflows
├── WEB_IMPORT_STEPS.md                # Step-by-step visual guide
├── PHASE_3_WORKFLOW_SETUP.md          # Architecture & execution flow
│
├── docker-compose.yml                 # All 6 services definition
├── .env.example                       # Environment variables template
├── .env                               # Your actual secrets (git-ignored)
│
├── docker/                            # Dockerfiles for each service
│   ├── Dockerfile.scraper
│   ├── Dockerfile.parser
│   ├── Dockerfile.scorer
│   ├── Dockerfile.generator
│   └── Dockerfile.telegram
│
├── src/                               # Python service source code
│   ├── models.py                      # Data models
│   └── services/
│       ├── scraper_service.py         # Job scraping (Playwright)
│       ├── parser_service.py          # HTML parsing
│       ├── scorer_service.py          # Job scoring (Claude Haiku)
│       ├── generator_service.py       # Cover letters (Claude Opus)
│       └── telegram_service.py        # Bot & notifications
│
├── workflows/                         # n8n workflow definitions
│   └── n8n_workflows/
│       ├── 1_job_ingestion.json       # Scrape → Parse → Score
│       ├── 2_job_scoring.json         # Score on demand
│       ├── 3_daily_digest.json        # Daily summary
│       ├── 4_approval_workflow.json    # Approval routing
│       └── 5_document_generation.json  # Cover letter generation
│
├── config/                            # Configuration files
│   ├── candidate_profile.json         # Your job preferences
│   ├── job_sources.yaml               # Job listing sources
│   └── cover_letter_style.md          # Cover letter preferences
│
├── deploy_to_gcloud.sh                # Automated GCP deployment
├── import_workflows.sh                # Import n8n workflows (bash)
├── import_workflows.py                # Import n8n workflows (python)
├── start_services.sh                  # Local development startup
├── run_test.sh                        # Test runner
└── requirements.txt                   # Python dependencies
```

---

## 🔧 Configuration

### Environment Variables (.env)

```bash
# API Keys
ANTHROPIC_API_KEY=sk-proj-your-key-here
TELEGRAM_BOT_TOKEN=123456:ABC-defGHIjklMNOpqrSTUvwxyz
TELEGRAM_CHAT_ID=987654321

# Database
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_SERVICE_KEY=eyJhb...

# Job Sources
JOB_KEYWORDS=["Investment Analyst", "Financial Analyst", "Data Analyst"]
MAX_PAGES=3

# n8n Configuration
N8N_SECURE_COOKIE=false
N8N_PROTOCOL=http
N8N_TIMEZONE=Europe/Berlin
```

Copy `.env.example` → `.env` and fill in your values.

### Customize Scoring

Edit `config/candidate_profile.json` to set:
- Years of experience
- Desired salary range
- Must-have skills
- Deal-breaker keywords
- Preferred locations

### Customize Job Sources

Edit `config/job_sources.yaml` to add/remove job websites:
```yaml
sources:
  - name: "EnglishJobs.de"
    url: "https://englishjobs.de"
    selectors:
      title: ".job-title"
      company: ".company-name"
```

---

## 📊 Workflow Details

### Workflow 1: Job Ingestion (Scheduled: 9am & 6pm)
```
[Schedule Trigger]
  → [Scraper Service] (Get jobs from websites)
  → [Parser Service] (Extract structured data)
  → [Scorer Service] (Score with Claude)
  → [Router] (Route to database/approval/archive)
  → [Notifications] (Telegram alerts)
```

### Workflow 2: Job Scoring (Manual Trigger)
Score a batch of jobs on-demand (for jobs you found manually).

### Workflow 3: Daily Digest (Scheduled: 8pm)
Send Telegram summary: total found, top 3 matches, awaiting approvals.

### Workflow 4: Approval Handler (Auto-triggered)
When you approve a job via Telegram, route to cover letter generation.

### Workflow 5: Document Generation (Scheduled: Every 5 min)
Poll approval queue → Generate cover letters for approved jobs.

---

## 🚢 Deployment

### Deploy to Google Cloud Platform

```bash
# Prerequisites:
# 1. GCP project created
# 2. VM instance created (e2-medium, Ubuntu 22.04)
# 3. SSH key configured

# Run deployment script:
bash deploy_to_gcloud.sh
```

The script will:
1. ✅ Create project directories on GCP
2. ✅ Upload source code & Dockerfiles
3. ✅ Upload docker-compose.yml & .env
4. ✅ Build and start all Docker containers
5. ✅ Verify services are running

### Deploy Locally (Development)

```bash
docker-compose up -d
```

Access n8n at: http://localhost:5678

---

## 🔌 API Endpoints

All Python services expose Flask REST APIs:

| Service | Port | Endpoint | Method |
|---------|------|----------|--------|
| Scraper | 5001 | `/scrape/all` | POST |
| Parser | 5002 | `/parse` | POST |
| Scorer | 5003 | `/score/batch` | POST |
| Generator | 5004 | `/generate_cover_letter` | POST |
| Telegram | 5005 | `/send/alert` | POST |

Example:
```bash
curl -X POST http://localhost:5003/score/batch \
  -H "Content-Type: application/json" \
  -d '{"jobs": [...]}'
```

---

## 📱 Telegram Integration

### Setup

1. Create a Telegram bot via @BotFather
2. Get your Chat ID via @userinfobot
3. Add to `.env`:
   ```bash
   TELEGRAM_BOT_TOKEN=your_bot_token
   TELEGRAM_CHAT_ID=your_chat_id
   ```

### Usage

Workflows send you messages:
```
🔥 New Match: Senior Analyst @ McKinsey (92/100)
📌 Approval Needed: Investment Analyst @ Goldman (78/100) [/approve 5]
✅ Cover letter ready: Investment_Analyst_Goldman.pdf
📊 Daily Summary: Found 12 jobs today, top match: 92/100
```

Reply with:
```
/approve 5     # Approve job ID 5
/reject 5      # Reject job ID 5
```

---

## 🧪 Testing

### Run Tests

```bash
bash run_test.sh
```

### Manual Testing

1. Open n8n: http://localhost:5678
2. Open Workflow 1 (Job Ingestion)
3. Click "Execute Workflow" (play icon)
4. Watch execution log

Expected output:
```
✅ Scrape All Sources → 12 jobs found
✅ Parse Jobs → 12 parsed
✅ Score Jobs → scores 45-92
✅ Workflow completed successfully
```

---

## 🛠️ Troubleshooting

### Services Not Running

```bash
docker-compose ps              # Check status
docker-compose logs -f         # View logs
docker-compose restart         # Restart all
```

### Service Connection Errors

```bash
# Check if service is responding:
curl http://localhost:5001/health

# If not, restart:
docker-compose restart scraper_service
```

### API Key Issues

```bash
# Edit .env:
nano .env

# Add/update:
ANTHROPIC_API_KEY=sk-proj-your-key

# Restart services:
docker-compose restart scorer_service generator_service
```

### n8n Web UI Not Accessible

```bash
# Ensure SSH tunnel is open:
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208

# Then try: http://localhost:5678
```

---

## 📚 Documentation

- **[QUICK_START.md](./QUICK_START.md)** — Fast 10-minute setup
- **[WORKFLOW_IMPORT_GUIDE.md](./WORKFLOW_IMPORT_GUIDE.md)** — Detailed import methods
- **[WEB_IMPORT_STEPS.md](./WEB_IMPORT_STEPS.md)** — Step-by-step visual guide
- **[PHASE_3_WORKFLOW_SETUP.md](./PHASE_3_WORKFLOW_SETUP.md)** — Architecture & execution flow

---

## 🤝 Contributing

This project is designed to be extended. You can:

- **Add new job sources** — Edit `config/job_sources.yaml`
- **Customize scoring** — Modify scoring rules in `scorer_service.py`
- **Extend workflows** — Add new nodes/workflows in n8n UI or edit JSON
- **Integrate other services** — Add webhook endpoints, Slack notifications, etc.

---

## 🔐 Security

- ✅ Secrets stored in `.env` (git-ignored)
- ✅ API keys not in version control
- ✅ SSH key-based GCP authentication
- ✅ Docker isolation between services
- ✅ Telegram bot token secured

**Never commit `.env` or private keys to GitHub!**

---

## 📈 What's Next?

### Phase 4: Dashboard
Build a web dashboard to view:
- Job history
- Approval queue
- Generated cover letters
- Scoring statistics

### Phase 5: Auto-Apply
Integrate with LinkedIn/Indeed APIs to auto-apply to shortlisted jobs.

### Phase 6: Resume Matching
Dynamically tailor resume to each job's requirements.

---

## 📊 Tech Stack

| Component | Technology |
|-----------|-----------|
| Orchestration | n8n (visual workflow engine) |
| Scraping | Playwright (headless browser) |
| Parsing | BeautifulSoup + lxml |
| Scoring | Claude Haiku (Anthropic API) |
| Generation | Claude Opus (Anthropic API) |
| Backend | Flask (Python 3.11) |
| Database | Supabase (PostgreSQL) |
| Notifications | Telegram Bot API |
| Deployment | Docker + GCP |

---

## 📝 License

MIT License - See LICENSE file for details

---

## 👤 Author

Ashour — AI-powered job hunting automation
- Email: mohamedaaa010@gmail.com
- Website: ashourmindset.com

---

## 🙏 Acknowledgments

- **n8n** — Amazing workflow orchestration platform
- **Anthropic Claude** — Powerful AI for scoring and generation
- **Playwright** — Reliable web scraping
- **Supabase** — Excellent PostgreSQL backend

---

## 📞 Support

- 📖 Check documentation files above
- 🐛 Check logs: `docker-compose logs -f`
- 💬 Debug with: `docker-compose ps` and `curl` commands

---

**Your automated job search is ready! 🚀**

Start with [QUICK_START.md](./QUICK_START.md) for a complete setup guide.
