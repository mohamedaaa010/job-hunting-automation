# GitHub Repository Setup Guide

This guide will help you create a GitHub repository and push all your project files so OpenAI Codex and other AI tools can access and work with your code.

---

## 🎯 Why GitHub?

- ✅ OpenAI Codex can read and understand your codebase
- ✅ Version control for your project
- ✅ Easy to share with team members
- ✅ Automated CI/CD pipelines (future)
- ✅ Backup of your source code

---

## 📋 Prerequisites

Before you start, you need:

1. **GitHub account** — Create one at https://github.com (if you don't have one)
2. **Git installed** — Check with `git --version`
3. **GitHub CLI (optional but recommended)** — For easy authentication

If you don't have git, install it:
```bash
# macOS
brew install git

# Linux
sudo apt-get install git

# Windows
# Download from https://git-scm.com/download/win
```

---

## 🚀 Step-by-Step Setup

### Step 1: Create GitHub Repository

#### Option A: Using GitHub Web UI (Easier)

1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `job-hunting-automation`
   - **Description**: `Automated job search, scoring, and cover letter generation with n8n + Claude AI`
   - **Visibility**: Public (if you want OpenAI Codex to see it)
   - **Initialize with**: Leave blank (we'll push existing code)
3. Click **"Create repository"**

#### Option B: Using GitHub CLI (Faster)

```bash
gh repo create job-hunting-automation --public --source=. --remote=origin --push
```

---

### Step 2: Initialize Git in Your Local Project

Navigate to your project directory and initialize git:

```bash
cd ~/Documents/Claude/Projects/Job\ Hunting\ Automation

# Initialize git repository
git init

# Add GitHub as remote
git remote add origin https://github.com/YOUR_USERNAME/job-hunting-automation.git

# Verify remote
git remote -v
```

Replace `YOUR_USERNAME` with your actual GitHub username.

---

### Step 3: Configure Git (First Time Only)

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

Example:
```bash
git config --global user.name "Ashour"
git config --global user.email "mohamedaaa010@gmail.com"
```

---

### Step 4: Add All Files

```bash
# Check what will be added
git status

# Add all files (except those in .gitignore)
git add .

# Verify files are staged
git status
```

You should see all files listed as "new file" in green.

**Important**: Make sure `.env` is NOT in the staging area (it should be ignored).

---

### Step 5: Create First Commit

```bash
git commit -m "Initial commit: Complete job hunting automation system

- n8n orchestration with 5 workflows
- 5 Python microservices (scraper, parser, scorer, generator, telegram)
- Docker Compose configuration
- Deployment scripts for GCP
- Configuration files and documentation"
```

---

### Step 6: Push to GitHub

```bash
# Push to main branch
git branch -M main
git push -u origin main

# Verify
git log --oneline
```

---

### Step 7: Verify Everything is on GitHub

Visit your repository URL:
```
https://github.com/YOUR_USERNAME/job-hunting-automation
```

You should see:
- ✅ All your Python files
- ✅ All your workflow JSONs
- ✅ Configuration files
- ✅ Docker files
- ✅ Documentation (README.md, etc.)
- ✅ `.gitignore` (secrets not visible)

---

## 🔄 Ongoing Workflow

After initial setup, whenever you make changes:

### Quick Push (3 commands)

```bash
git add .
git commit -m "Your commit message describing changes"
git push
```

### Example: After Fixing Service

```bash
git add src/services/scorer_service.py
git commit -m "Fix: Handle timeout errors in scorer service"
git push
```

---

## 🤖 OpenAI Codex Integration

Once your repo is on GitHub, Codex can access it in several ways:

### 1. **GitHub Copilot** (Built into VS Code)
- Install GitHub Copilot extension
- Connect to GitHub
- It will read your entire repo context
- Ask it questions about your code

### 2. **OpenAI API + GitHub**
- Reference your repo in API requests
- Codex can understand your entire codebase

### 3. **Direct Upload to Codex**
- Visit https://beta.openai.com/codex
- Paste your repo URL or code
- Ask it to generate code or fix issues

---

## 📝 Useful Git Commands

```bash
# Check status
git status

# View recent commits
git log --oneline -5

# See what changed
git diff

# View a specific file's history
git log -p src/services/scorer_service.py

# Undo last commit (keep changes)
git reset --soft HEAD~1

# See branches
git branch -a

# Create a new branch for features
git checkout -b feature/add-linkedin-scraper

# Switch back to main
git checkout main

# Delete a branch
git branch -d feature/old-feature
```

---

## 🛡️ Security Checklist

Before pushing to GitHub:

- ✅ `.env` file is in `.gitignore` (should NOT be in repo)
- ✅ No hardcoded API keys in Python files
- ✅ No passwords in configuration files
- ✅ SSH keys are NOT in the repo

Check what will be pushed:

```bash
git diff --cached --name-only
```

This shows all files that will be committed. Make sure no secrets are included.

---

## 🚨 Oops! I Pushed a Secret!

If you accidentally pushed an API key or password:

1. **Immediately revoke** the key/password in your service (e.g., Anthropic, Telegram)
2. **Remove from git history**:
   ```bash
   # Remove file from history (advanced)
   git filter-branch --tree-filter 'rm -f .env' HEAD
   ```
3. **Force push** (use carefully):
   ```bash
   git push --force origin main
   ```
4. **Generate a new API key** and update `.env` locally

---

## 📚 GitHub Features to Use

### 1. **README.md** (Already Created)
Your README is the first thing people see. It's already comprehensive!

### 2. **Create Issues** (Track Work)
```
https://github.com/YOUR_USERNAME/job-hunting-automation/issues/new
```

Examples:
- "Add LinkedIn job scraper"
- "Fix Telegram notification delay"
- "Create dashboard UI"

### 3. **Discussions** (Ask Questions)
```
https://github.com/YOUR_USERNAME/job-hunting-automation/discussions
```

### 4. **Wiki** (Documentation)
- Go to repo → Wiki tab
- Create additional documentation pages

### 5. **Releases** (Version Tags)
```bash
git tag -a v1.0.0 -m "First release"
git push origin v1.0.0
```

---

## 🔗 Share Your Repository

Once live, you can share the link:

- **With Codex**: `https://github.com/YOUR_USERNAME/job-hunting-automation`
- **With team**: Same URL
- **In terminal**: `gh repo view --web`

---

## 📊 Repository Structure (After Push)

Your GitHub repo will look like:

```
job-hunting-automation/
├── README.md                    ← This is shown on GitHub
├── .gitignore
├── docker-compose.yml
├── docker/
│   ├── Dockerfile.scraper
│   ├── Dockerfile.parser
│   └── ...
├── src/
│   └── services/
│       ├── scraper_service.py
│       ├── parser_service.py
│       └── ...
├── workflows/
│   └── n8n_workflows/
│       ├── 1_job_ingestion.json
│       └── ...
├── config/
│   ├── candidate_profile.json
│   ├── job_sources.yaml
│   └── ...
└── [All your documentation files]
```

---

## 🎯 Next: Codex Integration

Once your repo is on GitHub:

### Use with OpenAI Codex

```python
# Example: Ask Codex to review your code

# Codex can now:
1. Understand your entire architecture
2. Review specific functions
3. Suggest improvements
4. Generate new features
5. Fix bugs in context of your codebase
```

### Share Code Snippets with Codex

```
"Here's my GitHub repo: https://github.com/YOUR_USERNAME/job-hunting-automation
Can you review the scorer_service.py and suggest improvements for performance?"
```

Codex will read your repo and provide targeted feedback!

---

## 🆘 Troubleshooting

### Problem: "fatal: remote origin already exists"

```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/job-hunting-automation.git
```

### Problem: "Permission denied (publickey)"

You need to set up SSH keys:

```bash
# Generate SSH key (if you don't have one)
ssh-keygen -t ed25519 -C "your.email@example.com"

# Add to GitHub:
# 1. Copy key: cat ~/.ssh/id_ed25519.pub
# 2. Go to GitHub Settings → SSH Keys
# 3. Click "New SSH key" and paste

# Or use HTTPS instead of SSH
git remote set-url origin https://github.com/YOUR_USERNAME/job-hunting-automation.git
```

### Problem: ".env appearing in staged files"

```bash
# Remove from staging
git restore --staged .env

# Make sure it's in .gitignore
echo ".env" >> .gitignore
git add .gitignore
git commit -m "Add .env to gitignore"
```

---

## ✅ Verification Checklist

After pushing to GitHub:

- [ ] Repository exists at https://github.com/YOUR_USERNAME/job-hunting-automation
- [ ] All source files are visible (docker/, src/, workflows/)
- [ ] README.md displays correctly
- [ ] .env is NOT in repository (check `.gitignore`)
- [ ] No API keys visible in any files
- [ ] All 31+ files are present
- [ ] Commit history shows your changes

---

## 🎉 You're Ready!

Your project is now on GitHub and ready for:
- ✅ OpenAI Codex integration
- ✅ Team collaboration
- ✅ Version control
- ✅ AI-powered code review

**Next steps:**
1. Go to your repo: https://github.com/YOUR_USERNAME/job-hunting-automation
2. Add the link to your bio/portfolio
3. Share with OpenAI Codex for code review/improvements
4. Continue development with git workflow

---

## 📞 Help & Resources

- **GitHub Docs**: https://docs.github.com
- **Git Tutorial**: https://git-scm.com/book/en/v2
- **GitHub CLI**: https://cli.github.com
- **Markdown Guide**: https://www.markdownguide.org

---

**Your project is now in the cloud! 🚀**
