#!/usr/bin/env python3
"""Generate Phase 11 Summary and Manifest"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

# Load artifacts
with open("/workspace/orchestrator/execution_log.json") as f:
    dag_log = json.load(f)

with open("/workspace/orchestrator/capsules/example_capsule.json") as f:
    capsule = json.load(f)

with open("/workspace/orchestrator/reproducibility_report.json") as f:
    repro_report = json.load(f)

# Create manifest
manifest = {
    "phase": "11",
    "name": "ORCHESTRATION AND REPRODUCIBILITY",
    "timestamp": datetime.now().isoformat(),
    "status": "COMPLETE",
    "components": {
        "dag_orchestrator": {
            "status": "deployed",
            "dag_executed": dag_log["dag_id"],
            "tasks_completed": len(dag_log["task_results"]),
            "execution_hash": dag_log["execution_hash"]
        },
        "methods_capsule": {
            "status": "deployed",
            "capsule_id": capsule["run_id"],
            "capsule_hash": capsule["capsule_hash"],
            "artifacts": len(capsule["artifacts"]),
            "configs": len(capsule["configs"])
        },
        "rerun_infrastructure": {
            "status": "deployed",
            "one_click_rerun": "enabled"
        },
        "reproducibility_validation": {
            "status": repro_report["summary"]["status"],
            "runs_compared": repro_report["total_runs"],
            "reproducible": repro_report["reproducible"],
            "message": repro_report["summary"]["message"]
        }
    },
    "artifacts": [
        {"file": "orchestrator/dag_schema.json", "description": "DAG schema definition"},
        {"file": "orchestrator/dags/thesis_analysis.json", "description": "Example DAG"},
        {"file": "orchestrator/execution_log.json", "hash": dag_log["execution_hash"]},
        {"file": "orchestrator/capsules/example_capsule.json", "hash": capsule["capsule_hash"]},
        {"file": "orchestrator/reproducibility_report.json", "description": "3-run validation"}
    ],
    "gate_status": {
        "G5_reproducibility": repro_report["summary"]["status"]
    }
}

# Compute manifest hash
manifest_str = json.dumps(manifest, sort_keys=True)
manifest_hash = hashlib.sha256(manifest_str.encode()).hexdigest()
manifest["hash"] = manifest_hash

# Save manifest
with open("/workspace/orchestrator/phase_11_manifest.json", 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"✅ Phase 11 manifest created")
print(f"📊 Manifest hash: {manifest_hash}")
print(f"🎯 Reproducibility status: {repro_report['summary']['status']}")
print(f"🎯 Tasks executed: {len(dag_log['task_results'])}")
