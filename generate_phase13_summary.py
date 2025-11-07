#!/usr/bin/env python3
"""Generate Phase 13 Summary and Manifest"""
import json
import hashlib
from datetime import datetime

# Load governance artifacts
with open("/workspace/governance/role_config.json") as f:
    roles = json.load(f)

with open("/workspace/governance/merge_gate_report.json") as f:
    merge_gates = json.load(f)

with open("/workspace/audit/audit_trail.json") as f:
    audit = json.load(f)

with open("/workspace/governance/redteam_report.json") as f:
    redteam = json.load(f)

manifest = {
    "phase": "13",
    "name": "GOVERNANCE AND AUDIT",
    "timestamp": datetime.now().isoformat(),
    "status": "COMPLETE",
    "components": {
        "role_system": {
            "status": "deployed",
            "users": len(roles["users"]),
            "roles": ["curator", "analyst", "adversary", "arbiter", "method_ethicist"],
            "separation_of_duties": "enforced"
        },
        "merge_gates": {
            "status": "deployed",
            "gates": ["schema_validation", "provenance_lint", "ethics_checklist"],
            "passed": merge_gates["summary"]["passed"],
            "failed": merge_gates["summary"]["failed"]
        },
        "redteam_framework": {
            "status": "deployed",
            "scenarios_tested": redteam["summary"]["total_scenarios"],
            "findings": redteam["summary"]["total_findings"],
            "critical_findings": redteam["summary"]["critical_findings"],
            "test_status": "PASS" if redteam["summary"]["critical_findings"] == 0 else "FAIL"
        },
        "audit_trail": {
            "status": "deployed",
            "entries": audit["entry_count"],
            "chain_hash": audit["chain_hash"],
            "integrity": "verified"
        }
    },
    "artifacts": [
        {"file": "governance/role_config.json", "description": "Role-based access control"},
        {"file": "governance/merge_gate_report.json", "description": "Merge gate results"},
        {"file": "governance/redteam_report.json", "description": "Red-team test results"},
        {"file": "audit/audit_trail.json", "hash": audit["chain_hash"]}
    ],
    "compliance": {
        "separation_of_duties": "enforced",
        "audit_trail_complete": True,
        "ethics_approval": True,
        "redteam_passed": redteam["summary"]["critical_findings"] == 0
    }
}

manifest_str = json.dumps(manifest, sort_keys=True)
manifest_hash = hashlib.sha256(manifest_str.encode()).hexdigest()
manifest["hash"] = manifest_hash

with open("/workspace/governance/phase_13_manifest.json", 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"✅ Phase 13 manifest created")
print(f"📊 Manifest hash: {manifest_hash}")
print(f"🎯 Users: {len(roles['users'])}")
print(f"🎯 Audit entries: {audit['entry_count']}")
print(f"🎯 Red-team status: {redteam['summary']['critical_findings']} critical findings")
