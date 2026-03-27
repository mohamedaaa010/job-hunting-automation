# 🎯 Action Plan: Fix Issues & Setup GitHub

**Current Status**: Workflows uploaded but not toggled ON. Scraper service error on execution.

This document outlines exactly what to do next, in priority order.

---

## 🔴 PRIORITY 1: Fix Scraper Service Error

### Problem
Executing Workflow 1 fails at Node 2 (Scrape All Sources):
```
Error: The service refused the connection - perhaps it is offline
```

### Solution: Restart Services on GCP

```bash
# Step 1: SSH into GCP instance
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208

# Step 2: Navigate to project
cd ~/job_hunt

# Step 3: Check service status
docker-compose ps

# Step 4: Look for any service that's NOT "Up"
# If all show "Up" → Jump to Step 5
# If any show "Exited" → Restart all

docker-compose restart

# Step 5: Watch logs (Ctrl+C to exit)
docker-compose logs -f

# Wait until you see all services showing healthy status
# You should see lines like:
# [n8n] N8N running on port 5678
# [scraper] Server running on port 5001
# [parser] Server running on port 5002
# etc.

# Step 6: Exit logs (Ctrl+C) and exit SSH
exit
```

### Verify It's Fixed

1. Open n8n: http://localhost:5678
2. Open Workflow 1 (Job Ingestion)
3. Click "Execute Workflow" (play icon)
4. You should see:
   - ✅ Scrape All Sources → Success
   - ✅ Parse Jobs → Success
   - ✅ Score Jobs → Success

---

## 🟡 PRIORITY 2: Toggle All 5 Workflows ON

### Problem
You uploaded workflows but they're not activated.

### Solution: Activate Via Web UI

1. **Open n8n**: http://localhost:5678
2. **Go to Workflows tab** (left sidebar)
3. **For each workflow** (1 through 5):
   - Click the workflow name
   - **Top-right corner**: You'll see a toggle switch
   - **Click it** to turn ON (should become blue)
   - **Status**: "This workflow is activated"
4. **Close** the editor and repeat for next workflow

**After activating all 5:**
- Workflow 1 will run at 9am & 6pm
- Workflow 3 will run at 8pm
- Workflows 2, 4, 5 will trigger on-demand/scheduled

---

## 🟢 PRIORITY 3: Setup GitHub Repository

This is very important for OpenAI Codex integration.

### Step-by-Step

1. **Open Terminal**

2. **Create GitHub repo** (choose one method):

   **Method A: Web UI (Easier)**
   - Go to https://github.com/new
   - Name: `job-hunting-automation`
   - Description: `Automated job search with n8n + Claude AI`
   - Click "Create repository"

   **Method B: GitHub CLI (Faster)**
   ```bash
   gh repo create job-hunting-automation --public --source=. --remote=origin --push
   ```

3. **Navigate to your project**
   ```bash
   cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation
   ```

4. **Initialize Git**
   ```bash
   git init
   git remote add origin https://github.com/YOUR_USERNAME/job-hunting-automation.git
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

5. **Add and commit all files**
   ```bash
   git add .
   git commit -m "Initial commit: Complete job hunting automation system

   - n8n orchestration with 5 workflows
   - 5 Python microservices (scraper, parser, scorer, generator, telegram)
   - Docker Compose configuration
   - Deployment scripts for GCP
   - Configuration and documentation"
   ```

6. **Push to GitHub**
   ```bash
   git branch -M main
   git push -u origin main
   ```

7. **Verify it worked**
   - Visit: https://github.com/YOUR_USERNAME/job-hunting-automation
   - You should see all your files!

---

## ✅ Verification Checklist

After completing all steps:

### Services
- [ ] SSH into GCP: `ssh -i ~/.ssh/gcp-key ashour@34.141.75.208`
- [ ] Check services: `docker-compose ps`
- [ ] All show "Up" status ✅

### Workflows
- [ ] Open n8n: http://localhost:5678
- [ ] Workflow 1: Toggle ON (blue) ✅
- [ ] Workflow 2: Toggle ON (blue) ✅
- [ ] Workflow 3: Toggle ON (blue) ✅
- [ ] Workflow 4: Toggle ON (blue) ✅
- [ ] Workflow 5: Toggle ON (blue) ✅
- [ ] Execute Workflow 1: All nodes succeed ✅

### GitHub
- [ ] Repository created: https://github.com/YOUR_USERNAME/job-hunting-automation
- [ ] All files visible in repo ✅
- [ ] README.md displays correctly ✅
- [ ] No API keys visible ✅
- [ ] .env file NOT in repo ✅

---

## 📋 Quick Command Reference

**GCP**
```bash
ssh -i ~/.ssh/gcp-key ashour@34.141.75.208  # SSH in
cd ~/job_hunt                                  # Navigate
docker-compose ps                              # Check status
docker-compose logs -f                         # View logs
```

**GitHub**
```bash
git add .                                      # Stage files
git commit -m "Your message"                   # Commit
git push                                       # Push
git status                                     # Check status
git log --oneline                              # View history
```

---

## 🚨 If Something Goes Wrong

### Scraper still failing?
```bash
# Restart just the scraper
docker-compose restart scraper_service
docker logs job_hunt_scraper -f

# Check if it's responding
curl http://localhost:5001/health
```

### Can't push to GitHub?
```bash
# Make sure you're in the right directory
pwd  # Should show: /Users/ashourmacbook/Documents/Claude/Projects/Job\ Hunting\ Automation

# Check remote is set correctly
git remote -v

# If missing:
git remote add origin https://github.com/YOUR_USERNAME/job-hunting-automation.git
```

### Workflows toggling back OFF?
```bash
# This shouldn't happen, but if it does:
# 1. Save the workflow (Cmd+S)
# 2. Close and reopen n8n
# 3. Toggle ON again
# 4. Wait 5 seconds before closing
```

---

## 🎯 Next Steps After Everything Works

1. **Wait for tomorrow morning** → Workflow 1 runs at 9am automatically
2. **Check Telegram** → You'll get notifications about jobs found
3. **Approve jobs** → Reply via Telegram (`/approve 5`)
4. **Watch cover letters** → Workflow 5 generates them automatically
5. **Share GitHub repo** → With OpenAI Codex or your team

---

## 📊 Expected Timeline

| Task | Time | Status |
|------|------|--------|
| Fix scraper service | 5 min | 🔴 TODO |
| Activate workflows | 5 min | 🟡 TODO |
| GitHub setup | 10 min | 🟡 TODO |
| Test Workflow 1 | 5 min | ⏳ After fixes |
| **Total** | **~25 min** | |

---

## 💡 Pro Tips

1. **Keep SSH tunnel open** in a dedicated terminal while working
2. **Test services before workflows**: `curl http://localhost:5001/health`
3. **Check logs before debugging**: `docker-compose logs -f`
4. **Commit frequently** to GitHub: Makes it easier to track changes
5. **Use descriptive commit messages**: Helps Codex understand changes

---

## 🎉 Success Indicators

You'll know everything is working when:

1. ✅ All services show "Up" in `docker-compose ps`
2. ✅ All 5 workflows have blue toggles in n8n
3. ✅ Workflow 1 executes without red errors
4. ✅ GitHub repo is live with all files
5. ✅ Tomorrow morning, you get Telegram notifications about jobs

---

## 📞 Questions?

- **Service error?** Check logs: `docker-compose logs -f`
- **Workflow not saving?** Reload n8n: http://localhost:5678
- **GitHub not working?** Check remote: `git remote -v`
- **Can't remember password?** All in your `.env` file (locally)

---

## ⏱️ Time Estimate

From where you are now to "everything working":
- **Service restart**: 5-10 minutes
- **Activate workflows**: 5 minutes
- **GitHub setup**: 10 minutes
- **Testing**: 5 minutes
- **Total**: ~30 minutes

**Then you're done!** Your automation runs automatically from there.

---

**Let's do this! 🚀**

Start with fixing the scraper service, then activate workflows, then push to GitHub.

Report back when you've completed each step, and I'll help if anything gets stuck!
