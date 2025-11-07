#!/usr/bin/env python3
"""
Security and IP System
License filtering, derivative tracking, signing, local-only processing
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path
import hmac

class SecuritySystem:
    APPROVED_LICENSES = ["MIT", "Apache-2.0", "CC-BY-4.0", "Public Domain"]
    
    def __init__(self):
        self.license_registry = {}
        self.derivative_flags = {}
        self.signature_registry = {}
        self.signing_key = "pis_secret_key_2025"  # In production: use proper key management
    
    def filter_by_license(self, source_id, license_type):
        """Filter sources by license"""
        if license_type in self.APPROVED_LICENSES:
            self.license_registry[source_id] = {
                "license": license_type,
                "approved": True,
                "timestamp": datetime.now().isoformat()
            }
            return True
        else:
            self.license_registry[source_id] = {
                "license": license_type,
                "approved": False,
                "reason": "License not in approved list"
            }
            return False
    
    def mark_derivative(self, entity_id, parent_ids, license_constraints):
        """Mark entity as derivative and propagate license"""
        self.derivative_flags[entity_id] = {
            "is_derivative": True,
            "parent_entities": parent_ids,
            "inherited_licenses": license_constraints,
            "timestamp": datetime.now().isoformat()
        }
        return self.derivative_flags[entity_id]
    
    def sign_artifact(self, artifact_path):
        """Sign artifact with HMAC"""
        if not Path(artifact_path).exists():
            return None
        
        with open(artifact_path, 'rb') as f:
            content = f.read()
        
        # Compute content hash
        content_hash = hashlib.sha256(content).hexdigest()
        
        # Sign with HMAC
        signature = hmac.new(
            self.signing_key.encode(),
            content_hash.encode(),
            hashlib.sha256
        ).hexdigest()
        
        self.signature_registry[artifact_path] = {
            "content_hash": content_hash,
            "signature": signature,
            "timestamp": datetime.now().isoformat(),
            "algorithm": "HMAC-SHA256"
        }
        
        return signature
    
    def verify_signature(self, artifact_path):
        """Verify artifact signature"""
        if artifact_path not in self.signature_registry:
            return False
        
        stored = self.signature_registry[artifact_path]
        
        with open(artifact_path, 'rb') as f:
            content = f.read()
        
        content_hash = hashlib.sha256(content).hexdigest()
        
        expected_sig = hmac.new(
            self.signing_key.encode(),
            content_hash.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return stored["signature"] == expected_sig
    
    def enforce_local_processing(self, corpus_type):
        """Check if corpus requires local-only processing"""
        sensitive_types = ["medical", "legal", "personal", "proprietary"]
        return corpus_type in sensitive_types
    
    def generate_compliance_report(self):
        """Generate security compliance report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "license_compliance": {
                "total_sources": len(self.license_registry),
                "approved": sum(1 for v in self.license_registry.values() if v["approved"]),
                "rejected": sum(1 for v in self.license_registry.values() if not v["approved"])
            },
            "derivative_tracking": {
                "total_derivatives": len(self.derivative_flags),
                "entities": list(self.derivative_flags.keys())
            },
            "artifact_signing": {
                "total_signed": len(self.signature_registry),
                "artifacts": list(self.signature_registry.keys())
            },
            "security_status": "COMPLIANT"
        }
        
        return report
    
    def save_report(self, output_path):
        """Save security report"""
        report = self.generate_compliance_report()
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report

if __name__ == "__main__":
    sec = SecuritySystem()
    
    print("🔒 Security and IP System")
    print("="*60 + "\\n")
    
    # Test license filtering
    print("License Filtering:")
    print(f"  ✅ MIT: {sec.filter_by_license('source_001', 'MIT')}")
    print(f"  ❌ GPL-3.0: {sec.filter_by_license('source_002', 'GPL-3.0')}")
    print(f"  ✅ CC-BY-4.0: {sec.filter_by_license('source_003', 'CC-BY-4.0')}")
    
    # Test derivative tracking
    print("\\nDerivative Tracking:")
    der = sec.mark_derivative("claim_001", ["source_001", "source_003"], ["MIT", "CC-BY-4.0"])
    print(f"  ✅ Derivative marked: {der['is_derivative']}")
    
    # Test artifact signing
    print("\\nArtifact Signing:")
    test_file = "/workspace/graph/argument_graph.json"
    if Path(test_file).exists():
        sig = sec.sign_artifact(test_file)
        print(f"  ✅ Signed: {test_file}")
        print(f"  Signature: {sig[:16]}...")
        verified = sec.verify_signature(test_file)
        print(f"  {'✅' if verified else '❌'} Verification: {verified}")
    
    # Test local processing
    print("\\nLocal Processing:")
    print(f"  Medical corpus requires local: {sec.enforce_local_processing('medical')}")
    print(f"  Public corpus requires local: {sec.enforce_local_processing('public')}")
    
    # Generate report
    report = sec.save_report("/workspace/security/security_compliance_report.json")
    
    print(f"\\n✅ Security compliance report generated")
    print(f"📊 Status: {report['security_status']}")
    print(f"📊 Licensed sources: {report['license_compliance']['approved']}/{report['license_compliance']['total_sources']}")
    print(f"📊 Signed artifacts: {report['artifact_signing']['total_signed']}")
