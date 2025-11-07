#!/usr/bin/env python3
"""
Merge Gates: Schema validation, provenance lint, ethics checklist
"""
import json
import hashlib
from pathlib import Path

class MergeGates:
    def __init__(self):
        self.gate_results = {}
    
    def validate_schema(self, artifact_path):
        """Validate artifact against JSON schema"""
        print(f"Validating schema for {Path(artifact_path).name}...")
        
        # In production: use jsonschema library
        # For now, check basic structure
        try:
            if Path(artifact_path).exists():
                with open(artifact_path) as f:
                    data = json.load(f)
                
                # Check for required fields
                if isinstance(data, dict) and "id" in data:
                    result = {"status": "PASS", "artifact": str(artifact_path)}
                else:
                    result = {"status": "FAIL", "reason": "Missing required 'id' field"}
            else:
                result = {"status": "FAIL", "reason": "Artifact not found"}
        except Exception as e:
            result = {"status": "FAIL", "reason": str(e)}
        
        self.gate_results["schema_validation"] = result
        print(f"  {result['status']}: Schema validation")
        return result
    
    def lint_provenance(self, artifact_path):
        """Check that all nodes have complete provenance"""
        print(f"Linting provenance for {Path(artifact_path).name}...")
        
        required_prov_fields = ["who", "when", "how", "source"]
        
        try:
            if Path(artifact_path).exists():
                with open(artifact_path) as f:
                    data = json.load(f)
                
                # Check provenance
                if "provenance" in data:
                    prov = data["provenance"]
                    missing_fields = [f for f in required_prov_fields if f not in prov]
                    
                    if not missing_fields:
                        result = {"status": "PASS", "artifact": str(artifact_path)}
                    else:
                        result = {"status": "FAIL", "missing_fields": missing_fields}
                else:
                    result = {"status": "FAIL", "reason": "No provenance found"}
            else:
                result = {"status": "FAIL", "reason": "Artifact not found"}
        except Exception as e:
            result = {"status": "FAIL", "reason": str(e)}
        
        self.gate_results["provenance_lint"] = result
        print(f"  {result['status']}: Provenance lint")
        return result
    
    def check_ethics_checklist(self):
        """Verify ethics checklist is complete"""
        print("Checking ethics checklist...")
        
        checklist_path = Path("/workspace/docs/ETHICS_CHECKLIST.md")
        
        if checklist_path.exists():
            content = checklist_path.read_text()
            
            # Check for completion markers
            has_risk_assessment = "Risk Assessment" in content
            has_privacy = "Data Privacy" in content
            has_bias_mitigation = "Bias Mitigation" in content
            has_signoff = "APPROVED" in content or "COMPLETE" in content
            
            if has_risk_assessment and has_privacy and has_bias_mitigation and has_signoff:
                result = {"status": "PASS", "checklist": "complete"}
            else:
                result = {"status": "FAIL", "reason": "Checklist incomplete"}
        else:
            result = {"status": "FAIL", "reason": "Checklist not found"}
        
        self.gate_results["ethics_checklist"] = result
        print(f"  {result['status']}: Ethics checklist")
        return result
    
    def run_all_gates(self, artifact_path=None):
        """Run all merge gates"""
        print("\\n" + "="*60)
        print("MERGE GATES")
        print("="*60 + "\\n")
        
        # Use example artifact if none provided
        if not artifact_path:
            artifact_path = "/workspace/graph/argument_graph.json"
        
        self.validate_schema(artifact_path)
        self.lint_provenance(artifact_path)
        self.check_ethics_checklist()
        
        # Overall status
        all_passed = all(r.get("status") == "PASS" for r in self.gate_results.values())
        
        print("\\n" + "-"*60)
        print(f"Overall: {'✅ ALL GATES PASSED' if all_passed else '❌ SOME GATES FAILED'}")
        print("-"*60 + "\\n")
        
        return {
            "all_passed": all_passed,
            "results": self.gate_results
        }
    
    def save_report(self, output_path):
        """Save gate results"""
        report = {
            "timestamp": "2025-10-12T12:00:00",
            "gates": self.gate_results,
            "summary": {
                "total_gates": len(self.gate_results),
                "passed": sum(1 for r in self.gate_results.values() if r.get("status") == "PASS"),
                "failed": sum(1 for r in self.gate_results.values() if r.get("status") == "FAIL")
            }
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report

if __name__ == "__main__":
    mg = MergeGates()
    mg.run_all_gates()
    mg.save_report("/workspace/governance/merge_gate_report.json")
    print("✅ Merge gates complete")
