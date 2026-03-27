#!/usr/bin/env python3
"""
Import all n8n workflows from JSON files via the n8n REST API.

Usage:
    python3 import_workflows.py [n8n_url]

Examples:
    python3 import_workflows.py                           # Uses http://localhost:5678
    python3 import_workflows.py http://34.141.75.208:5678 # Uses specific IP
"""

import os
import json
import sys
import glob
from pathlib import Path

try:
    import requests
except ImportError:
    print("ERROR: 'requests' module not found.")
    print("Install it with: pip install requests")
    sys.exit(1)


def main():
    # ── Configuration ───────────────────────────────────────────────────────────
    n8n_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5678"
    workflows_dir = Path("./workflows/n8n_workflows")

    print(f"🚀 Importing n8n workflows from {workflows_dir}")
    print(f"   Target: {n8n_url}")
    print()

    # ── Check n8n connectivity ──────────────────────────────────────────────────
    print("📡 Checking n8n connectivity...")
    try:
        response = requests.get(f"{n8n_url}/api/v1/workflows", timeout=5)
        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}")
        print("✅ n8n is reachable")
    except Exception as e:
        print(f"❌ ERROR: Cannot reach n8n at {n8n_url}")
        print(f"   Reason: {e}")
        print()
        print("   If using SSH tunnel, open a new terminal and run:")
        print("   ssh -i ~/.ssh/gcp-key -L 5678:localhost:5678 ashour@34.141.75.208")
        print()
        print("   Then run this script again.")
        sys.exit(1)

    print()

    # ── Find and import workflows ───────────────────────────────────────────────
    if not workflows_dir.exists():
        print(f"❌ ERROR: Workflows directory not found: {workflows_dir}")
        sys.exit(1)

    workflow_files = sorted(glob.glob(str(workflows_dir / "*.json")))
    if not workflow_files:
        print(f"❌ No workflow files found in {workflows_dir}")
        sys.exit(1)

    imported_count = 0
    failed_count = 0

    for workflow_file in workflow_files:
        workflow_name = Path(workflow_file).stem
        print(f"📥 Importing: {workflow_name}")

        try:
            with open(workflow_file, "r") as f:
                workflow_data = json.load(f)

            # POST to n8n API
            response = requests.post(
                f"{n8n_url}/api/v1/workflows",
                json=workflow_data,
                timeout=10,
            )

            if response.status_code in (200, 201):
                result = response.json()
                workflow_id = result.get("id", "?")
                print(f"   ✅ Success (ID: {workflow_id})")
                imported_count += 1
            else:
                print(f"   ⚠️  HTTP {response.status_code}")
                try:
                    error = response.json().get("message", response.text)[:100]
                except:
                    error = response.text[:100]
                print(f"   Error: {error}")
                failed_count += 1

        except FileNotFoundError:
            print(f"   ❌ File not found: {workflow_file}")
            failed_count += 1
        except json.JSONDecodeError as e:
            print(f"   ❌ Invalid JSON: {e}")
            failed_count += 1
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Network error: {e}")
            failed_count += 1
        except Exception as e:
            print(f"   ❌ Error: {e}")
            failed_count += 1

    # ── Summary ─────────────────────────────────────────────────────────────────
    print()
    print(f"✅ Import complete: {imported_count} succeeded, {failed_count} failed")
    print()
    print("Next steps:")
    print("1. Open n8n at http://localhost:5678")
    print("2. Go to 'Workflows' tab")
    print("3. For each workflow: Click the toggle to ACTIVATE")
    print("4. Test Workflow 1 by clicking 'Execute Workflow'")
    print()
    print("Note: Workflows will execute on their schedules:")
    print("  • Workflow 1 (Ingestion): 9am and 6pm daily")
    print("  • Workflow 2 (Scoring): Manual trigger")
    print("  • Workflow 3 (Digest): 8pm daily")
    print("  • Workflow 4 (Approval): Manual trigger")
    print("  • Workflow 5 (Generation): Every 5 minutes")


if __name__ == "__main__":
    main()
