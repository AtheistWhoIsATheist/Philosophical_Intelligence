#!/usr/bin/env python3
"""
Complete Audit Trail System
Tracks all changes with cryptographic integrity
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

class AuditTrail:
    def __init__(self):
        self.entries = []
        self.chain_hash = None
    
    def record_event(self, event_type, entity_id, action, user_id, details):
        """Record an auditable event"""
        prev_hash = self.chain_hash or "0" * 64
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "entity_id": entity_id,
            "action": action,
            "user_id": user_id,
            "details": details,
            "prev_hash": prev_hash
        }
        
        # Compute entry hash (blockchain-style)
        entry_str = json.dumps(entry, sort_keys=True)
        entry_hash = hashlib.sha256(entry_str.encode()).hexdigest()
        entry["hash"] = entry_hash
        
        self.entries.append(entry)
        self.chain_hash = entry_hash
        
        return entry
    
    def verify_integrity(self):
        """Verify audit trail integrity"""
        print("Verifying audit trail integrity...")
        
        prev_hash = "0" * 64
        for i, entry in enumerate(self.entries):
            # Check chain
            if entry["prev_hash"] != prev_hash:
                print(f"  ❌ Chain broken at entry {i}")
                return False
            
            # Recompute hash
            entry_copy = dict(entry)
            stored_hash = entry_copy.pop("hash")
            computed_hash = hashlib.sha256(
                json.dumps(entry_copy, sort_keys=True).encode()
            ).hexdigest()
            
            if stored_hash != computed_hash:
                print(f"  ❌ Hash mismatch at entry {i}")
                return False
            
            prev_hash = stored_hash
        
        print(f"  ✅ All {len(self.entries)} entries verified")
        return True
    
    def query_by_entity(self, entity_id):
        """Query all events for an entity"""
        return [e for e in self.entries if e["entity_id"] == entity_id]
    
    def query_by_user(self, user_id):
        """Query all events by a user"""
        return [e for e in self.entries if e["user_id"] == user_id]
    
    def query_by_timerange(self, start, end):
        """Query events in time range"""
        return [e for e in self.entries if start <= e["timestamp"] <= end]
    
    def generate_report(self):
        """Generate comprehensive audit report"""
        report = {
            "total_entries": len(self.entries),
            "chain_integrity": self.verify_integrity(),
            "latest_hash": self.chain_hash,
            "entries_by_type": {},
            "entries_by_user": {},
            "timeline": self.entries
        }
        
        # Group by type
        for entry in self.entries:
            event_type = entry["event_type"]
            report["entries_by_type"][event_type] = report["entries_by_type"].get(event_type, 0) + 1
        
        # Group by user
        for entry in self.entries:
            user_id = entry["user_id"]
            report["entries_by_user"][user_id] = report["entries_by_user"].get(user_id, 0) + 1
        
        return report
    
    def save(self, output_path):
        """Save audit trail"""
        trail_data = {
            "version": "1.0",
            "entries": self.entries,
            "chain_hash": self.chain_hash,
            "entry_count": len(self.entries)
        }
        
        with open(output_path, 'w') as f:
            json.dump(trail_data, f, indent=2)
        
        return trail_data

if __name__ == "__main__":
    # Create audit trail with sample events
    audit = AuditTrail()
    
    # Record various events
    audit.record_event("corpus_ingest", "doc_001", "add", "user_001", {"source": "plato_theaetetus.txt"})
    audit.record_event("claim_create", "claim_001", "create", "user_002", {"text": "Knowledge is JTB"})
    audit.record_event("argument_build", "arg_001", "create", "user_002", {"premises": ["claim_001"]})
    audit.record_event("redteam_challenge", "arg_001", "challenge", "user_003", {"objection": "Gettier"})
    audit.record_event("ethics_review", "system", "approve", "user_004", {"checklist": "complete"})
    
    print(f"✅ Recorded {len(audit.entries)} audit events")
    
    # Verify integrity
    audit.verify_integrity()
    
    # Generate and save report
    report = audit.generate_report()
    audit.save("/workspace/audit/audit_trail.json")
    
    print(f"\\n📊 Audit Report:")
    print(f"  Total entries: {report['total_entries']}")
    print(f"  Chain integrity: {report['chain_integrity']}")
    print(f"  Latest hash: {report['latest_hash'][:16]}...")
    print(f"\\n✅ Audit trail saved")
