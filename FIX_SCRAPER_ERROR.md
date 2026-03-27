# 🔧 Fix Scraper Error: Complete Guide

**Problem**: Workflow executes but fails at "Scrape All Sources" with connection refused error.

**Root Cause**: The workflows are using `http://localhost:5001` but inside Docker they should use the internal service names like `http://scraper_service:5001`.

**Solution**: Re-import the fixed workflows.

---

## ✅ What I Fixed

All 5 workflow files have been updated:
- ✅ `1_job_ingestion.json` → Using `http://scraper_service:5001`, etc.
- ✅ `2_job_scoring.json` → Updated
- ✅ `3_daily_digest.json` → Updated
- ✅ `4_approval_workflow.json` → Updated
- ✅ `5_document_generation.json` → Updated

The fix changes:
```
OLD: http://localhost:5001  →  NEW: http://scraper_service:5001
OLD: http://localhost:5002  →  NEW: http://parser_service:5002
OLD: http://localhost:5003  →  NEW: http://scorer_service:5003
OLD: http://localhost:5004  →  NEW: http://generator_service:5004
OLD: http://localhost:5005  →  NEW: http://telegram_service:5005
```

---

## 🎯 What You Need To Do

### Option 1: Delete & Re-Import (Recommended - 5 minutes)

1. **Open n8n**: http://localhost:5678

2. **Delete old workflows** (they have wrong URLs):
   - Click each workflow name in the list
   - **Menu** (three dots, top-right) → **Delete**
   - Click **"Yes, delete"**
   - Repeat for all 5 workflows

3. **Re-import fixed workflows**:
   - Click **"+"** button
   - Select **"Import from file"**
   - Choose each JSON from `workflows/n8n_workflows/` in order:
     1. `1_job_ingestion.json`
     2. `2_job_scoring.json`
     3. `3_daily_digest.json`
     4. `4_approval_workflow.json`
     5. `5_document_generation.json`
   - Click **"Save"** for each

4. **Activate workflows**:
   - For each workflow: Click toggle switch → ON (blue)
   - Click **"Save"**

5. **Test Workflow 1**:
   - Open "1. Job Ingestion"
   - Click "Execute Workflow"
   - Watch execution log
   - You should now see ✅ all nodes succeed!

---

### Option 2: Manual Edit in Web UI (Advanced - 10 minutes)

If you prefer not to delete and re-import:

1. Open each workflow in n8n
2. Click each HTTP Request node
3. Find the URL field
4. Change `localhost` to the service name:
   - `scraper_service` for port 5001
   - `parser_service` for port 5002
   - `scorer_service` for port 5003
   - `generator_service` for port 5004
   - `telegram_service` for port 5005
5. Save each workflow

---

## 📋 Step-by-Step: Option 1 (Easier)

### Step 1: Delete Old Workflows

```
1. Open n8n: http://localhost:5678
2. You see 5 workflows in the list
3. Click on "1. Job Ingestion"
4. Top-right corner: Three dots (⋮)
5. Click "Delete"
6. Confirm: "Yes, delete"
7. Back in list, workflow disappears
8. Repeat for workflows 2-5
```

**After deletion**: The list should be empty (or show "No workflows yet")

### Step 2: Import Fixed Workflows

```
1. Click "+" button (top-left)
2. Select "Import from file"
3. File picker opens
4. Navigate to: workflows/n8n_workflows/
5. Select: 1_job_ingestion.json
6. Click "Open"
7. Review the workflow (should show 5+ nodes)
8. Click "Save"

Repeat steps 2-8 for:
- 2_job_scoring.json
- 3_daily_digest.json
- 4_approval_workflow.json
- 5_document_generation.json
```

### Step 3: Activate Workflows

```
For EACH workflow:
1. Click the workflow name in the list
2. Top-right: You'll see a toggle switch (OFF/grey)
3. Click it → Toggle ON (blue)
4. Status shows: "This workflow is activated"
5. Click "Save" or close editor
```

### Step 4: Test

```
1. Open "1. Job Ingestion"
2. Bottom-right: Click "Execute Workflow" (play icon)
3. Watch execution log:
   ✅ Schedule trigger → Skipped (manual execution)
   ✅ Scrape All Sources → Success (calls scraper_service:5001)
   ✅ Parse Jobs → Success (calls parser_service:5002)
   ✅ Score Jobs → Success (calls scorer_service:5003)
   ✅ Workflow completed successfully!
```

If you see ✅ green checkmarks on all nodes → **Success!**

If you see ❌ red errors → Let me know the error message

---

## 🔍 Verification

### Verify Fixed Files

```bash
cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation/workflows/n8n_workflows

# Check Workflow 1 uses correct URLs
grep "scraper_service" 1_job_ingestion.json

# Output should show:
# "url": "http://scraper_service:5001/scrape/all",
```

All files in `workflows/n8n_workflows/` have been updated. You can verify the folder to see the changes.

---

## 💡 Why This Works

**The Problem**: n8n container tried to reach `localhost:5001`, but inside Docker:
- `localhost` refers to the n8n container itself (not other containers)
- Docker services communicate via service names

**The Solution**: Use service names:
- `scraper_service:5001` → Reaches the scraper container
- `parser_service:5002` → Reaches the parser container
- etc.

This is how containers in `docker-compose.yml` communicate.

---

## ⏱️ Time Estimate

- **Delete workflows**: 2 minutes
- **Import 5 workflows**: 5 minutes
- **Activate toggles**: 2 minutes
- **Test**: 2 minutes
- **Total**: ~10 minutes

---

## ✅ Success Checklist

After completing the steps above:

- [ ] n8n is accessible at http://localhost:5678
- [ ] All 5 workflows are in the list
- [ ] All 5 have blue toggles (activated)
- [ ] Workflow 1 executes without errors
- [ ] "Scrape All Sources" node shows ✅ Success
- [ ] "Parse Jobs" node shows ✅ Success
- [ ] "Score Jobs" node shows ✅ Success
- [ ] Execution completes with ✅ message

---

## 🚨 If It Still Fails

The error might be something different. Please check:

1. **Are all services running?**
   ```bash
   ssh -i ~/.ssh/gcp-key ashour@34.141.75.208
   cd ~/job_hunt && docker-compose ps
   ```
   All should show "Up"

2. **Check service logs**
   ```bash
   docker logs job_hunt_scraper -f
   docker logs job_hunt_parser -f
   docker logs job_hunt_scorer -f
   ```

3. **Test service directly**
   ```bash
   curl http://scraper_service:5001/health
   # Should return something, not refuse connection
   ```

4. **Share the exact error** from n8n and I'll debug further

---

## 📝 Next: GitHub

After this is working:

1. Update GitHub with fixed workflow files:
   ```bash
   cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation
   git add workflows/n8n_workflows/
   git commit -m "Fix: Update workflow URLs to use Docker service names"
   git push
   ```

2. Your GitHub repo will have the corrected workflows

---

**Ready to fix this? Start with Step 1 above (delete old workflows) and let me know when it's done!** 🚀
