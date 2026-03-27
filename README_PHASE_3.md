# Phase 3: Workflow Import & Activation ✅ READY

**Status:** All files prepared. Ready for you to import workflows into n8n on GCP.

All your job hunting automation services are running on GCP. Now import the 5 n8n workflows and activate them.

---

## 📖 Documentation Files (Pick Your Style)

Choose the guide that matches your preference:

### **QUICK_START.md** ⭐ Start Here
- **Best for:** "Just tell me what to do"
- **Length:** 5 minutes
- **Includes:** One-liner command, step-by-step walkthrough, troubleshooting
- **Good if:** You want the fastest path to a working system

### **WORKFLOW_IMPORT_GUIDE.md** 🔧 Detailed Reference
- **Best for:** "I want to understand what's happening"
- **Length:** 15 minutes
- **Includes:** Two import methods (script vs manual), workflow descriptions, testing steps
- **Good if:** You like learning as you go

### **PHASE_3_WORKFLOW_SETUP.md** 🏗️ Complete Architecture
- **Best for:** "Show me the big picture"
- **Length:** 20 minutes
- **Includes:** System architecture, execution flow diagrams, Phase 4-5 roadmap
- **Good if:** You want context before executing

---

## 🚀 TL;DR (30 Seconds)

```bash
# Terminal 1: Open SSH tunnel (keep open)
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208

# Terminal 2: Import workflows
cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation
bash import_workflows.sh

# Then: Open http://localhost:5678 → Activate all workflows
```

---

## 🛠️ Import Tools (Two Options)

### **Bash Script** (Recommended)
```bash
bash import_workflows.sh
```
- ✅ Works on macOS/Linux
- ✅ Automatic error handling
- ✅ Uses curl (pre-installed)

### **Python Script** (Alternative)
```bash
python3 import_workflows.py
```
- ✅ Better error messages
- ✅ Cross-platform
- ✅ Works if bash fails

---

## 📋 What Gets Imported

Five pre-configured n8n workflows:

| # | Workflow | Trigger | What It Does |
|---|----------|---------|-------------|
| 1 | Job Ingestion | 9am & 6pm | Scrape jobs → Parse → Score → Route |
| 2 | Job Scoring | Manual | Score jobs on demand |
| 3 | Daily Digest | 8pm | Send Telegram summary |
| 4 | Approval Handler | Approval | Route approved jobs |
| 5 | Document Generation | Every 5 min | Generate cover letters |

---

## ✅ Pre-Import Checklist

Before you run the import script:

- [ ] SSH tunnel is open (Terminal 1): `ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208`
- [ ] You can see: `ashour@instance-20260327-... ~$`
- [ ] Services are running on GCP: `docker-compose ps` (all showing "Up")
- [ ] You can open http://localhost:5678 in browser

**If any of these fail:**
1. Open new SSH connection (Terminal 1)
2. Check service status: `cd ~/job_hunt && docker-compose ps`
3. Restart if needed: `docker-compose restart`

---

## 🎯 Recommended Next Steps (In Order)

1. **Read:** QUICK_START.md (5 min)
2. **Run:** `bash import_workflows.sh` (1 min)
3. **Activate:** Toggle all 5 workflows ON in n8n (2 min)
4. **Test:** Execute Workflow 1 manually (2 min)
5. **Configure:** Add missing .env values on GCP (ANTHROPIC_API_KEY, Telegram)
6. **Wait:** Let system run on schedule (9am/6pm tomorrow)
7. **Monitor:** Check Telegram for first notifications

---

## 🔧 If Something Goes Wrong

### Import script fails: "Cannot reach n8n"
→ Is SSH tunnel open? Use: `ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208`

### Workflows import but execution fails
→ Are services running? Use: `docker-compose ps` and `docker-compose restart`

### Scorer/Generator complains about missing ANTHROPIC_API_KEY
→ Edit .env on GCP: `nano ~/job_hunt/.env` and add your API key

### Still stuck?
→ Read the troubleshooting section in WORKFLOW_IMPORT_GUIDE.md or PHASE_3_WORKFLOW_SETUP.md

---

## 📁 File Manifest

```
Job Hunting Automation/
├── README_PHASE_3.md ⬅️ You are here
├── QUICK_START.md ⭐ Start here
├── WORKFLOW_IMPORT_GUIDE.md 🔧 Detailed guide
├── PHASE_3_WORKFLOW_SETUP.md 🏗️ Full architecture
├── import_workflows.sh ← Run this
├── import_workflows.py ← Or this
├── workflows/n8n_workflows/
│   ├── 1_job_ingestion.json
│   ├── 2_job_scoring.json
│   ├── 3_daily_digest.json
│   ├── 4_approval_workflow.json
│   └── 5_document_generation.json
└── [all other Phase 2 files: src/, config/, docker-compose.yml, etc.]
```

---

## 🎬 What Happens After Import

### Immediately After Activation
- All 5 workflows are now scheduled
- Workflow 1 & 3 will run on their cron schedules (9am, 6pm, 8pm)
- Workflows 2, 4, 5 wait for triggers

### First Scheduled Run (9am Tomorrow)
```
9:00 AM    Workflow 1 triggers
           ↓
           Calls Scraper (5001) → Gets jobs
           ↓
           Calls Parser (5002) → Parses HTML
           ↓
           Calls Scorer (5003) → Scores with Claude
           ↓
           Routes to Telegram, Database, Approval Queue
           ↓
9:05 AM    You get Telegram message: "🔥 New matches found!"
```

### First Approval (When You Respond)
```
You reply:  "/approve 42"
            ↓
Workflow 4: Captures approval
            ↓
Workflow 5: Checks every 5 minutes
            ↓
            Calls Generator (5004) → Cover letter generated
            ↓
Telegram:   "✅ Cover letter ready: Investment_Analyst_Goldman.pdf"
```

---

## 💡 Pro Tips

1. **Keep SSH tunnel open** while using n8n
2. **Test before sleeping** — run Workflow 1 manually to verify everything works
3. **Check Telegram first** — notifications come there, not email
4. **Add API keys early** — scorer and generator need ANTHROPIC_API_KEY
5. **Monitor logs** — `docker-compose logs -f` while testing

---

## 🚦 Current Status

- ✅ GCP instance deployed
- ✅ Docker services running (6 containers)
- ✅ All Python APIs responding
- ✅ n8n orchestrator online
- ✅ Workflow JSONs prepared
- ✅ Import scripts ready
- ⏳ **Awaiting:** You to run import script & activate workflows

---

## 📞 One Question Away

**Before you start:**
- Do you have your ANTHROPIC_API_KEY ready? (You'll need it for scorer/generator)
- Do you have your Telegram bot token? (For notifications)

If not:
1. Get ANTHROPIC_API_KEY from https://console.anthropic.com
2. Get Telegram bot token from @BotFather on Telegram
3. Then fill in .env on GCP: `nano ~/job_hunt/.env`

---

## 🎯 Your Immediate Task

1. **Pick a guide** (QUICK_START.md recommended)
2. **Follow the steps**
3. **Run the import script**
4. **Activate workflows**
5. **Test Workflow 1**

That's it! Your automation will run on schedule after that.

---

**You're almost there!** Your job hunting automation is ready to go live. 🚀
