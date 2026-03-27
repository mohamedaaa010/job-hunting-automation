# Quick Start: Import Workflows & Run System

**Estimated time: 10 minutes**

## The One-Liner (Just Do This)

```bash
# Terminal 1: Keep open (SSH tunnel to n8n)
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208

# Terminal 2: Import workflows
cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation
bash import_workflows.sh
```

Then:
1. Open http://localhost:5678
2. Go to "Workflows" tab
3. Toggle ON all 5 workflows
4. Click "1. Job Ingestion" → "Execute Workflow"

**Done!** ✅ Your automation is live.

---

## Step-by-Step

### Step 1: SSH Tunnel (Keep Open)

```bash
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208
```

You'll see:
```
Last login: Fri Mar 27 12:00:00 2026 from xxx.xxx.xxx.xxx
ashour@instance-20260327-165615:~$
```

**Keep this terminal open.** Don't close it.

### Step 2: Open New Terminal & Import

```bash
# Navigate to project folder
cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation

# Import all workflows
bash import_workflows.sh
```

You'll see:
```
🚀 Importing n8n workflows from ./workflows/n8n_workflows
   Target: http://localhost:5678

📡 Checking n8n connectivity...
✅ n8n is reachable

📥 Importing: 1_job_ingestion.json
   ✅ Success (ID: abc123...)
📥 Importing: 2_job_scoring.json
   ✅ Success (ID: xyz789...)
[... etc ...]

✅ Import complete!
```

### Step 3: Activate Workflows

1. Open browser: http://localhost:5678
2. You'll see n8n login screen
3. Create account (email, password)
4. Click "Workflows" in left sidebar
5. You should see 5 workflows:
   - 1. Job Ingestion
   - 2. Job Scoring & Routing
   - 3. Daily Digest
   - 4. Approval Handler
   - 5. Document Generation

6. For EACH workflow:
   - Click the workflow name
   - Top-right: toggle switch should be OFF (grey)
   - Click it → toggle ON (blue)
   - Click "Save"

### Step 4: Test Workflow 1

1. Click "1. Job Ingestion"
2. Bottom-right: Click "Execute Workflow" (play icon)
3. Watch the execution log:
   - Node 1: Schedule trigger (skips, manual execution)
   - Node 2: Scrape All Sources (calling scraper service...)
   - Node 3: Parse Jobs (calling parser service...)
   - Node 4: Score Jobs (calling scorer service...)
   - Node 5: Should complete with ✅

If you see errors like "ECONNREFUSED localhost:5001", restart services on GCP:

```bash
# In the SSH tunnel terminal (Terminal 1), or open new SSH connection:
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt && docker-compose restart
```

Then try executing the workflow again.

---

## What Happens Next

### First Run (When You Activate)

When you toggle Workflow 1 ON, it's now scheduled to run at:
- 9:00 AM (Europe/Berlin timezone)
- 6:00 PM (Europe/Berlin timezone)

Every day, automatically.

### What Each Workflow Does

| Workflow | When | What | Output |
|----------|------|------|--------|
| 1. Ingestion | 9am, 6pm | Scrapes jobs → Scores them | Telegram notifications |
| 2. Scoring | You click "Execute" | Scores a batch of jobs | Sends approval requests |
| 3. Digest | 8pm | Summarizes today's jobs | Telegram message: "Top 3 matches today" |
| 4. Approval | Auto (when you approve) | Routes approved jobs | Cover letter generation triggered |
| 5. Generation | Every 5 min | Generates cover letters | Sends "Your cover letter is ready" to Telegram |

### First Day Example Timeline

```
9:00 AM    → Workflow 1 runs
            • Scrapes EnglishJobs.de & StepStone.de
            • Finds 12 jobs
            • Scores them (45-92)
            • Routes to database & Telegram

9:05 AM    → You get Telegram message:
            "🔥 New match: Senior Analyst @ McKinsey (92/100)"
            "📌 Borderline: Investment Analyst @ Goldman (78/100) [/approve 5]"

9:06 AM    → Workflow 5 starts generating cover letters
            for auto-shortlisted jobs (92, 88, 87)

12:00 PM   → You reply to Telegram: "/approve 5"

12:01 PM   → Workflow 4 captures approval
            → Workflow 5 triggers for job #5
            → Cover letter generated

8:00 PM    → Workflow 3 runs (daily digest)
            "📊 Today's Summary:
            • Found: 12 jobs
            • Auto-shortlisted: 4
            • You approved: 1
            • Cover letters: 5 generated
            • Top match: Senior Analyst @ McKinsey (92)"
```

---

## Troubleshooting in 30 Seconds

### "Cannot reach n8n at http://localhost:5678"

```bash
# Check if SSH tunnel is open:
# You should see a terminal with "ashour@instance-20260327..." prompt

# If not, open it:
ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208
```

### "Workflow executes but nodes show red error"

Likely cause: Python services not running

```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt
docker-compose ps  # Check status
docker-compose restart  # Restart all
```

### "ANTHROPIC_API_KEY not found"

Scorer or Generator service needs the API key:

```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
nano ~/job_hunt/.env

# Add this line:
ANTHROPIC_API_KEY=sk-proj-your-actual-key

# Save: Ctrl+O → Enter → Ctrl+X
docker-compose restart scorer_service generator_service
```

---

## Key Commands (Save These!)

```bash
# SSH into GCP instance
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208

# View all running services
docker-compose ps

# View logs for a service
docker logs job_hunt_scraper -f
docker logs job_hunt_scorer -f
docker logs job_hunt_generator -f

# Restart all services
docker-compose restart

# View .env file
nano ~/job_hunt/.env

# Access n8n web UI
http://localhost:5678  # (via SSH tunnel)
```

---

## Done! 🎉

Your job hunting automation is now:
- ✅ Deployed on GCP
- ✅ Running all services (n8n + 5 Python microservices)
- ✅ Workflows imported and activated
- ✅ Ready to scrape jobs every morning and evening
- ✅ Ready to score and send Telegram approvals
- ✅ Ready to generate cover letters automatically

**Next:** Check Telegram tomorrow morning at 9:05 AM for your first automated job matches!

---

## File Locations (For Reference)

```
On Your Mac:
~/Documents/Claude/Projects/Job\ Hunting\ Automation/
├── import_workflows.sh       ← Run this to import
├── import_workflows.py       ← Or this
├── WORKFLOW_IMPORT_GUIDE.md  ← Full guide
├── QUICK_START.md            ← This file
└── workflows/n8n_workflows/
    ├── 1_job_ingestion.json
    ├── 2_job_scoring.json
    ├── 3_daily_digest.json
    ├── 4_approval_workflow.json
    └── 5_document_generation.json

On GCP Server (ashour@34.141.75.208):
~/job_hunt/
├── docker-compose.yml
├── .env
├── src/services/
├── workflows/n8n_workflows/
├── config/
└── data/
```

---

## Support

If something breaks or doesn't work, check:

1. **Is SSH tunnel open?** (Terminal 1)
   - You should see: `ashour@instance-... ~$`
   - If not, open it: `ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208`

2. **Are services running?**
   ```bash
   docker-compose ps
   # All should show "Up" in STATUS column
   ```

3. **Can you reach n8n?**
   - Open browser: http://localhost:5678
   - Should show n8n login screen

4. **Are workflows imported?**
   - Go to "Workflows" tab
   - Should see 5 workflows listed

5. **Are toggles ON?**
   - Click each workflow
   - Top-right toggle should be blue (ON)

If still stuck, check logs:
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt && docker-compose logs -f
```

This will show what services are doing in real-time.

---

**You've got this!** 💪
