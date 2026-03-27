#!/bin/bash
# Test run - triggers the full pipeline manually
# Run: bash run_test.sh

API_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjFjNzA4OC1hMmUyLTQ4YjQtOTM5Yi1kODA1NTNiZDNhNGUiLCJpc3MiOiJuOG4iLCJhdWQiOiJwdWJsaWMtYXBpIiwianRpIjoiNWJiMzc5NWYtODY4Yi00ZmE1LWIwNzEtYmY5MjVmZWI3NTcwIiwiaWF0IjoxNzc0NTIyMzcyfQ.gzxqCJF6y6oNn-AZ8QbQM4tVXgRvEqmu3mzwhaE-ed8"
N8N="http://localhost:5678"

echo "🔍 Step 1: Finding workflow ID..."
WF=$(curl -s "$N8N/api/v1/workflows?limit=20" \
  -H "X-N8N-API-KEY: $API_KEY")
WF_ID=$(echo "$WF" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for w in data.get('data', []):
    if '1.' in w['name'] or 'Ingestion' in w['name']:
        print(w['id'])
        break
" 2>/dev/null)

if [ -z "$WF_ID" ]; then
  echo "❌ Could not find Job Ingestion workflow. Listing all workflows:"
  echo "$WF" | python3 -c "import sys,json; [print(f\"  - {w['name']} (id: {w['id']})\") for w in json.load(sys.stdin).get('data',[])]"
  exit 1
fi

echo "✅ Found workflow: $WF_ID"

echo ""
echo "▶️  Step 2: Activating workflow..."
curl -s -X PATCH "$N8N/api/v1/workflows/$WF_ID" \
  -H "X-N8N-API-KEY: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"active": true}' | python3 -c "import sys,json; d=json.load(sys.stdin); print('Active:', d.get('active'))" 2>/dev/null

echo ""
echo "▶️  Step 3: Executing workflow now..."
EXEC=$(curl -s -X POST "$N8N/api/v1/workflows/$WF_ID/run" \
  -H "X-N8N-API-KEY: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}')
EXEC_ID=$(echo "$EXEC" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('executionId') or d.get('id','?'))" 2>/dev/null)
echo "Execution ID: $EXEC_ID"
echo "Response: $EXEC"

echo ""
echo "⏳ Waiting 10 seconds then checking status..."
sleep 10

echo ""
echo "📊 Step 4: Checking execution status..."
STATUS=$(curl -s "$N8N/api/v1/executions/$EXEC_ID" \
  -H "X-N8N-API-KEY: $API_KEY")
echo "$STATUS" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print('Status:', d.get('status'))
print('Mode:', d.get('mode'))
print('Started:', d.get('startedAt'))
print('Finished:', d.get('stoppedAt'))
" 2>/dev/null || echo "$STATUS"

echo ""
echo "✅ Done! Check http://localhost:5678 for full execution details."
echo "📱 Check Telegram for any job match notifications."
