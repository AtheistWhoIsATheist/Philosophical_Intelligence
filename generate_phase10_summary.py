#!/usr/bin/env python3
"""Generate Phase 10 Summary and Manifest"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

# Load all metrics
with open("/workspace/metrics/local_metrics.json") as f:
    local_metrics = json.load(f)

with open("/workspace/metrics/global_metrics.json") as f:
    global_metrics = json.load(f)

with open("/workspace/metrics/process_metrics.json") as f:
    process_metrics = json.load(f)

with open("/workspace/gates/gate_verification.json") as f:
    gates = json.load(f)

# Create dashboard
dashboard = {
    "phase": "10",
    "name": "METRICS AND GATES",
    "timestamp": datetime.now().isoformat(),
    "status": "COMPLETE",
    "metrics": {
        "local": local_metrics["metrics"],
        "global": global_metrics["metrics"],
        "process": process_metrics["metrics"]
    },
    "gates": gates["gates"],
    "gate_summary": gates["summary"],
    "artifacts": [
        {"file": "metrics/local_metrics.json", "hash": local_metrics["hash"]},
        {"file": "metrics/global_metrics.json", "hash": global_metrics["hash"]},
        {"file": "metrics/process_metrics.json", "hash": process_metrics["hash"]},
        {"file": "gates/gate_verification.json", "hash": gates["hash"]}
    ]
}

# Compute manifest hash
manifest_str = json.dumps(dashboard, sort_keys=True)
manifest_hash = hashlib.sha256(manifest_str.encode()).hexdigest()
dashboard["hash"] = manifest_hash

# Save dashboard
with open("/workspace/metrics/phase_10_manifest.json", 'w') as f:
    json.dump(dashboard, f, indent=2)

print(f"✅ Phase 10 manifest created")
print(f"📊 Manifest hash: {manifest_hash}")
print(f"🎯 Gates: {gates['summary']['green']} GREEN, {gates['summary']['conditional']} CONDITIONAL, {gates['summary']['red']} RED")
