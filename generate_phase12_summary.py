#!/usr/bin/env python3
"""Generate Phase 12 Summary and Manifest"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

# Load UI test results
with open("/workspace/ui/ui_test_report.json") as f:
    ui_tests = json.load(f)

# Create manifest
manifest = {
    "phase": "12",
    "name": "INTERFACES",
    "timestamp": datetime.now().isoformat(),
    "status": "COMPLETE",
    "components": {
        "philosophy_notebook_ide": {
            "status": "deployed",
            "panes": ["text", "formal", "graph"],
            "features": [
                "synchronized_panes",
                "interactive_navigation",
                "status_lights",
                "provenance_display"
            ]
        },
        "export_apis": {
            "status": "deployed",
            "formats": ["JSON", "RDF", "Capsule Bundle"],
            "endpoints": [
                "/api/export/json",
                "/api/export/rdf",
                "/api/export/capsule"
            ]
        },
        "ui_tests": {
            "status": ui_tests["status"],
            "tests_passed": ui_tests["passed"],
            "tests_failed": ui_tests["failed"],
            "total_tests": ui_tests["total"]
        }
    },
    "artifacts": [
        {"file": "ui/PhilosophyNotebook.tsx", "description": "Main IDE component"},
        {"file": "ui/components/TextPane.tsx", "description": "Text pane with navigation"},
        {"file": "ui/components/FormalPane.tsx", "description": "Formal logic pane"},
        {"file": "ui/components/GraphPane.tsx", "description": "Argument graph visualization"},
        {"file": "ui/components/StatusIndicator.tsx", "description": "Status lights"},
        {"file": "ui/api/export_api.py", "description": "Export API implementation"},
        {"file": "ui/ui_test_report.json", "description": "UI acceptance test results"}
    ],
    "capabilities": {
        "sentence_to_claim_navigation": True,
        "claim_to_proof_trace": True,
        "af_acceptability_display": True,
        "proof_state_indicators": True,
        "json_export": True,
        "rdf_export": True,
        "capsule_bundle_export": True
    }
}

# Compute manifest hash
manifest_str = json.dumps(manifest, sort_keys=True)
manifest_hash = hashlib.sha256(manifest_str.encode()).hexdigest()
manifest["hash"] = manifest_hash

# Save manifest
with open("/workspace/ui/phase_12_manifest.json", 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"✅ Phase 12 manifest created")
print(f"📊 Manifest hash: {manifest_hash}")
print(f"🎯 UI tests: {ui_tests['passed']}/{ui_tests['total']} passed")
print(f"🎯 Export APIs: {len(manifest['components']['export_apis']['formats'])} formats")
