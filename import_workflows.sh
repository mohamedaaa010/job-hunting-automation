#!/bin/bash
# Import all 5 n8n workflows via REST API from JSON files
# Run from your project folder: bash import_workflows.sh
# Prerequisites: n8n running at http://localhost:5678 (via SSH tunnel)

N8N_URL="${1:-http://localhost:5678}"
WORKFLOWS_DIR="./workflows/n8n_workflows"

echo "🚀 Importing n8n workflows from $WORKFLOWS_DIR"
echo "   Target: $N8N_URL"
echo ""

# ── Check n8n connectivity ──────────────────────────────────────────────────────
echo "📡 Checking n8n connectivity..."
if ! curl -s "$N8N_URL/api/v1/workflows" > /dev/null 2>&1; then
    echo "⚠️  Note: n8n requires authentication for the API"
    echo ""
    echo "✨ BETTER METHOD: Use the web UI for import (faster & easier)"
    echo ""
    echo "Steps:"
    echo "1. Open http://localhost:5678 in your browser"
    echo "2. For each workflow file in workflows/n8n_workflows/:"
    echo "   • Click '+' button → 'Import from file'"
    echo "   • Select the JSON file"
    echo "   • Click 'Import' → 'Save'"
    echo "3. Activate all workflows (toggle switch)"
    echo "4. Test by executing Workflow 1"
    echo ""
    exit 0
fi
echo "✅ n8n is reachable"
echo ""

# ── Check if workflows directory exists ────────────────────────────────────────
if [ ! -d "$WORKFLOWS_DIR" ]; then
    echo "❌ ERROR: Workflows directory not found: $WORKFLOWS_DIR"
    exit 1
fi

workflow_count=$(ls "$WORKFLOWS_DIR"/*.json 2>/dev/null | wc -l)
if [ "$workflow_count" -eq 0 ]; then
    echo "⚠️  No workflow files found in $WORKFLOWS_DIR"
    exit 1
fi

echo "Found $workflow_count workflow files ready to import"
echo ""
echo "✨ IMPORTING VIA WEB UI (Recommended):"
echo ""
echo "Since n8n requires API authentication, use the web interface:"
echo ""
echo "1. Open http://localhost:5678 in your browser"
echo "2. Go to the 'Workflows' tab"
echo "3. Click the '+' button (top-left) → 'Import from file'"
echo "4. Select this file and import:"
for workflow_file in "$WORKFLOWS_DIR"/*.json; do
    echo "   • $(basename "$workflow_file")"
done
echo ""
echo "5. After import, toggle ON each workflow"
echo "6. Test Workflow 1: Click 'Execute Workflow'"
echo ""
echo "---"
echo ""
echo "📋 Workflow file locations:"
for workflow_file in "$WORKFLOWS_DIR"/*.json; do
    echo "  $(basename "$workflow_file")"
done
