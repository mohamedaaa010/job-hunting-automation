#!/bin/bash
# deploy_to_oracle.sh
# Deploys all Python services to the Oracle Cloud server.
# Run from your LOCAL MACHINE (Mac Terminal) inside the "Job Hunting Automation" folder.
# Prerequisites: SSH key already set up for ubuntu@158.180.26.88

SERVER="ashour@34.141.75.208"
SSH_KEY="/Users/ashourmacbook/.ssh/gcp-key"
REMOTE_BASE="/home/ashour/job_hunt"

# SSH/SCP wrappers that always use the key
SSH() { ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no "$@"; }
SCP() { scp -i "$SSH_KEY" -o StrictHostKeyChecking=no "$@"; }

echo "🚀 Deploying Job Hunting Automation services to Oracle Cloud..."

# ── 1. Create remote directory structure ───────────────────────────────────────
# Services expect config at ../../config/ relative to src/services/
# So we mirror the same layout on the server:
#   ~/job_hunt/
#     src/services/    <-- service .py files run from here
#     config/          <-- yaml, json, md config files
#     data/logs/       <-- log output
#     data/generated_documents/
#     data/screenshots/
#     data/raw_payloads/
echo ""
echo "📁 Creating directory structure on server..."
SSH "$SERVER" "mkdir -p $REMOTE_BASE/src/services $REMOTE_BASE/config $REMOTE_BASE/data/logs $REMOTE_BASE/data/generated_documents $REMOTE_BASE/data/screenshots $REMOTE_BASE/data/raw_payloads"

# ── 2. Upload .env file ────────────────────────────────────────────────────────
echo ""
echo "🔑 Uploading .env..."
SCP .env "$SERVER:$REMOTE_BASE/.env"

# ── 2b. Upload docker-compose.yml ─────────────────────────────────────────────
echo ""
echo "🐳 Uploading docker-compose.yml..."
SCP docker-compose.yml "$SERVER:$REMOTE_BASE/docker-compose.yml"

# ── 2c. Upload Dockerfiles ─────────────────────────────────────────────────────
echo ""
echo "🐳 Uploading Dockerfiles..."
SSH "$SERVER" "mkdir -p $REMOTE_BASE/docker"
SCP docker/Dockerfile.scraper   "$SERVER:$REMOTE_BASE/docker/Dockerfile.scraper"
SCP docker/Dockerfile.parser    "$SERVER:$REMOTE_BASE/docker/Dockerfile.parser"
SCP docker/Dockerfile.scorer    "$SERVER:$REMOTE_BASE/docker/Dockerfile.scorer"
SCP docker/Dockerfile.generator "$SERVER:$REMOTE_BASE/docker/Dockerfile.generator"
SCP docker/Dockerfile.telegram  "$SERVER:$REMOTE_BASE/docker/Dockerfile.telegram"

# ── 3. Upload service files ────────────────────────────────────────────────────
echo ""
echo "🐍 Uploading Python services..."
SCP src/services/scraper_service.py   "$SERVER:$REMOTE_BASE/src/services/scraper_service.py"
SCP src/services/parser_service.py    "$SERVER:$REMOTE_BASE/src/services/parser_service.py"
SCP src/services/scorer_service.py    "$SERVER:$REMOTE_BASE/src/services/scorer_service.py"
SCP src/services/generator_service.py "$SERVER:$REMOTE_BASE/src/services/generator_service.py"
SCP src/services/telegram_service.py  "$SERVER:$REMOTE_BASE/src/services/telegram_service.py"

# ── 4. Upload config files ─────────────────────────────────────────────────────
echo ""
echo "⚙️  Uploading config files..."
SCP config/job_sources.yaml         "$SERVER:$REMOTE_BASE/config/job_sources.yaml"
SCP config/candidate_profile.json   "$SERVER:$REMOTE_BASE/config/candidate_profile.json"
SCP config/cover_letter_style.md    "$SERVER:$REMOTE_BASE/config/cover_letter_style.md"

# ── 5. Upload start script ─────────────────────────────────────────────────────
echo ""
echo "📜 Uploading start_services.sh..."
SCP start_services.sh "$SERVER:$REMOTE_BASE/start_services.sh"
SSH "$SERVER" "chmod +x $REMOTE_BASE/start_services.sh"

echo ""
echo "✅ All files uploaded!"
echo ""
echo "Now run on the Oracle server:"
echo "   ssh $SERVER"
echo "   cd ~/job_hunt && bash start_services.sh"
echo ""
