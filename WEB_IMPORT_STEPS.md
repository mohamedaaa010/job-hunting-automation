# Web UI Import: Step-by-Step Guide

Since n8n requires API authentication, we'll import workflows via the web interface. **This is actually faster!**

## 🎯 What You'll Do

Import 5 workflow JSON files one by one through the n8n web UI, activate them, and test.

**Estimated time: 10 minutes**

---

## ✅ Prerequisites

- [ ] SSH tunnel is open: `ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208`
- [ ] You can open http://localhost:5678 in your browser
- [ ] You've logged in to n8n (created an account on first visit)

---

## 📋 Workflow Files to Import

These 5 files are in your local folder:

```
workflows/n8n_workflows/
├── 1_job_ingestion.json
├── 2_job_scoring.json
├── 3_daily_digest.json
├── 4_approval_workflow.json
└── 5_document_generation.json
```

---

## 🚀 Import Process

### Step 1: Open n8n

Open your browser to: **http://localhost:5678**

You should see the n8n interface with:
- Left sidebar showing "Workflows"
- Main area with workflow list (might be empty)

### Step 2: Import First Workflow

**Click the "+" button** (top-left, above the workflow list)

You'll see a menu:
```
+ New
├─ New Workflow
└─ Import from file ← Click this
```

Click **"Import from file"**

### Step 3: Select Workflow File

A file picker opens. Navigate to:
```
~/Documents/Claude/Projects/Job\ Hunting\ Automation/workflows/n8n_workflows/
```

Select: **1_job_ingestion.json**

Click **"Open"**

### Step 4: Review & Save

You'll see:
- The workflow appears with all its nodes
- Title: "1. Job Ingestion"
- Nodes: Schedule, Scrape, Parse, Score, etc.

**Click "Save"** (top-right, or Cmd+S)

The workflow is now imported!

### Step 5: Repeat for Workflows 2-5

Repeat Steps 2-4 for:
- `2_job_scoring.json`
- `3_daily_digest.json`
- `4_approval_workflow.json`
- `5_document_generation.json`

After each import, you'll see it in the "Workflows" list.

---

## ⚡ Activate All Workflows

Now that all 5 are imported, activate them:

### For Each Workflow:

1. **Click the workflow name** in the list
2. The editor opens
3. **Top-right corner:** You'll see a toggle switch
   - **OFF** = grey/white
   - **ON** = blue
4. **Click the toggle** to turn it ON
5. **Close the editor** or click "Workflows" to go back to the list

**Repeat for all 5 workflows.**

After activation:
- ✅ Workflow 1 will run at 9am and 6pm (automatically)
- ✅ Workflow 3 will run at 8pm (automatically)
- ✅ Workflows 2, 4, 5 are ready for manual/automatic triggers

---

## 🧪 Test Workflow 1

To verify everything works:

1. **Open Workflow 1** (1. Job Ingestion) from the list
2. **Bottom-right:** Click **"Execute Workflow"** (play icon)
3. **Watch the execution:**
   - Each node will show: "Running..."
   - Then show the result/status
   - Green checkmark = success
   - Red X = error

### Expected Output

You should see:
```
Node: Schedule (9am & 6pm)
  Status: Skipped (we triggered manually)

Node: Scrape All Sources
  Status: ✅ Success
  Returns: {"jobs": [12 job objects]}

Node: Parse Jobs
  Status: ✅ Success
  Returns: {"parsed_jobs": [12 parsed objects]}

Node: Score Jobs
  Status: ✅ Success
  Returns: {"scored_jobs": [12 scored objects]}

Workflow Execution Completed ✅
```

---

## ⚠️ If You See Errors

### Error: "ECONNREFUSED localhost:5001"

**Cause:** Scraper service not running on GCP

**Fix:**
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
cd ~/job_hunt
docker-compose ps  # Check status
docker-compose restart  # Restart all services
```

Wait 30 seconds, then try executing the workflow again.

### Error: "ANTHROPIC_API_KEY not found"

**Cause:** Scorer or Generator service needs the API key

**Fix:**
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
nano ~/job_hunt/.env

# Add this line:
ANTHROPIC_API_KEY=sk-proj-your-key-here

# Save: Ctrl+O → Enter → Ctrl+X
docker-compose restart scorer_service generator_service
```

### Error: "Workflow toggle is greyed out"

**Cause:** Workflow not saved properly

**Fix:**
1. Click the workflow
2. Press Cmd+S (or click Save)
3. Close and re-open the workflow
4. Try toggling ON again

---

## ✅ You're Done When:

- ✅ All 5 workflows appear in the Workflows list
- ✅ All 5 have the toggle switched ON
- ✅ Workflow 1 executed successfully (green checkmarks on all nodes)

---

## 📋 Quick Reference: What Each Workflow Does

| # | Name | Trigger | Action |
|---|------|---------|--------|
| 1 | Job Ingestion | 9am & 6pm (auto) | Scrape jobs, parse, score, route |
| 2 | Job Scoring | Manual | Score a batch of jobs |
| 3 | Daily Digest | 8pm (auto) | Send Telegram summary |
| 4 | Approval Handler | Manual | Handle user approvals |
| 5 | Document Generation | Every 5 min (auto) | Generate cover letters |

---

## 🎉 Next Steps

Once all workflows are imported and activated:

1. **Wait for 9am or 6pm** → Workflow 1 will run automatically
2. **Check Telegram** → You'll get notifications about jobs found
3. **Approve jobs** → Reply via Telegram
4. **Watch cover letters generate** → Workflow 5 will generate them automatically

Your job hunting automation is now live! 🚀

---

## 💾 Pro Tip: Save These Files

The workflow JSON files are in:
```
~/Documents/Claude/Projects/Job\ Hunting\ Automation/workflows/n8n_workflows/
```

After importing, n8n stores them in its own database. But keeping the JSON files around is good for:
- Backup
- Version control
- Re-importing if needed
- Sharing with others

---

## 🆘 Need Help?

If something doesn't work:

1. **Check SSH tunnel** is open: `ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208`
2. **Check services** are running: `docker-compose ps` (all should say "Up")
3. **Check API keys** in .env on GCP: `nano ~/job_hunt/.env`
4. **Check logs** if execution fails: `docker-compose logs -f`

Feel free to run this as many times as needed — importing the same workflow multiple times is fine (you'll just have duplicates to delete later if needed).
