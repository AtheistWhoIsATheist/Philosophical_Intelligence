"""
PHASE 9.3 — PHI-QL: REPAIR(THESIS, MINCOST) QUERY
Returns delta set with minimal-cost modifications + hashes
"""

import json
import hashlib
from typing import List, Dict, Set, Tuple
from datetime import datetime

class Modification:
    """Single modification to repair thesis"""
    def __init__(self, mod_id: str, mod_type: str, target: str, 
                 old_value: str, new_value: str, cost: float):
        self.mod_id = mod_id
        self.mod_type = mod_type  # "add", "remove", "replace", "restrict"
        self.target = target
        self.old_value = old_value
        self.new_value = new_value
        self.cost = cost
    
    def to_dict(self) -> Dict:
        """Export to dictionary"""
        return {
            "mod_id": self.mod_id,
            "type": self.mod_type,
            "target": self.target,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "cost": self.cost
        }


class DeltaSet:
    """Set of modifications to repair thesis"""
    def __init__(self, thesis_id: str, original_thesis: str):
        self.thesis_id = thesis_id
        self.original_thesis = original_thesis
        self.modifications = []
        self.total_cost = 0.0
        self.repaired_thesis = ""
    
    def add_modification(self, modification: Modification):
        """Add modification to delta set"""
        self.modifications.append(modification)
        self.total_cost += modification.cost
    
    def apply_modifications(self) -> str:
        """Apply all modifications to get repaired thesis"""
        current = self.original_thesis
        
        for mod in self.modifications:
            if mod.mod_type == "replace":
                current = current.replace(mod.old_value, mod.new_value)
            elif mod.mod_type == "add":
                current = f"{current} {mod.new_value}"
            elif mod.mod_type == "restrict":
                current = f"{mod.new_value} ({current})"
        
        self.repaired_thesis = current
        return current
    
    def compute_hash(self) -> str:
        """Compute hash of delta set"""
        delta_data = {
            "thesis_id": self.thesis_id,
            "modifications": [m.to_dict() for m in self.modifications],
            "total_cost": self.total_cost
        }
        
        return hashlib.sha256(
            json.dumps(delta_data, sort_keys=True).encode()
        ).hexdigest()
    
    def to_dict(self) -> Dict:
        """Export to dictionary"""
        return {
            "thesis_id": self.thesis_id,
            "original_thesis": self.original_thesis,
            "repaired_thesis": self.repaired_thesis,
            "modifications": [m.to_dict() for m in self.modifications],
            "modification_count": len(self.modifications),
            "total_cost": self.total_cost,
            "delta_hash": self.compute_hash()
        }


class RepairQuery:
    """REPAIR(thesis, mincost) query implementation"""
    
    def __init__(self, knowledge_base: Dict):
        self.kb = knowledge_base
    
    def execute(self, thesis: str, minimize_cost: bool = True,
                max_cost: float = 10.0) -> Dict:
        """
        Execute REPAIR(thesis, mincost) query
        
        Args:
            thesis: Thesis to repair
            minimize_cost: Whether to minimize modification cost
            max_cost: Maximum allowable cost
        
        Returns:
            Dict with delta_set and hashes
        """
        
        thesis_id = hashlib.sha256(thesis.encode()).hexdigest()[:12]
        
        # Identify problems with thesis
        problems = self._identify_problems(thesis)
        
        # Generate repair strategies
        strategies = self._generate_repair_strategies(thesis, problems)
        
        # Select minimal-cost strategy
        if minimize_cost:
            selected_strategy = min(strategies, key=lambda s: s['cost'])
        else:
            selected_strategy = strategies[0] if strategies else None
        
        if not selected_strategy or selected_strategy['cost'] > max_cost:
            return {
                "query": "REPAIR",
                "thesis": thesis,
                "status": "NO_REPAIR_FOUND",
                "reason": "No repair within cost budget",
                "max_cost": max_cost
            }
        
        # Build delta set
        delta_set = self._build_delta_set(thesis, thesis_id, selected_strategy)
        
        # Apply modifications
        repaired = delta_set.apply_modifications()
        
        result = {
            "query": "REPAIR",
            "thesis": thesis,
            "thesis_id": thesis_id,
            "problems_identified": problems,
            "delta_set": delta_set.to_dict(),
            "repaired_thesis": repaired,
            "cost": delta_set.total_cost,
            "minimize_cost": minimize_cost,
            "timestamp": datetime.now().isoformat()
        }
        
        return result
    
    def _identify_problems(self, thesis: str) -> List[Dict]:
        """Identify problems with thesis"""
        problems = []
        
        # Check for overgeneralization
        if "all" in thesis.lower() or "every" in thesis.lower():
            problems.append({
                "type": "overgeneralization",
                "description": "Universal quantifier may be too strong",
                "severity": 0.7
            })
        
        # Check for ambiguous terms
        if "good" in thesis.lower() or "true" in thesis.lower():
            problems.append({
                "type": "ambiguous_term",
                "description": "Contains ambiguous evaluative term",
                "severity": 0.5
            })
        
        # Check for missing qualifiers
        if "necessarily" not in thesis.lower() and "possibly" not in thesis.lower():
            problems.append({
                "type": "missing_modal_qualifier",
                "description": "Modal status unclear",
                "severity": 0.4
            })
        
        return problems
    
    def _generate_repair_strategies(self, thesis: str, 
                                   problems: List[Dict]) -> List[Dict]:
        """Generate possible repair strategies"""
        strategies = []
        
        for problem in problems:
            if problem['type'] == "overgeneralization":
                strategies.append({
                    "strategy": "weaken_quantifier",
                    "modifications": [
                        {"type": "replace", "old": "All", "new": "Most"},
                        {"type": "restrict", "restriction": "under normal conditions"}
                    ],
                    "cost": 2.0
                })
            
            elif problem['type'] == "ambiguous_term":
                strategies.append({
                    "strategy": "clarify_term",
                    "modifications": [
                        {"type": "add", "addition": "(in sense S)"}
                    ],
                    "cost": 1.5
                })
            
            elif problem['type'] == "missing_modal_qualifier":
                strategies.append({
                    "strategy": "add_modal",
                    "modifications": [
                        {"type": "add", "addition": "In most cases,"}
                    ],
                    "cost": 1.0
                })
        
        return strategies if strategies else [{
            "strategy": "no_repair_needed",
            "modifications": [],
            "cost": 0.0
        }]
    
    def _build_delta_set(self, thesis: str, thesis_id: str, 
                        strategy: Dict) -> DeltaSet:
        """Build delta set from repair strategy"""
        
        delta = DeltaSet(thesis_id, thesis)
        
        for i, mod_spec in enumerate(strategy['modifications'], 1):
            mod_id = f"mod_{thesis_id}_{i}"
            
            modification = Modification(
                mod_id=mod_id,
                mod_type=mod_spec['type'],
                target=mod_spec.get('old', ''),
                old_value=mod_spec.get('old', ''),
                new_value=mod_spec.get('new', mod_spec.get('addition', mod_spec.get('restriction', ''))),
                cost=strategy['cost'] / len(strategy['modifications'])
            )
            
            delta.add_modification(modification)
        
        return delta
    
    def save_result(self, result: Dict, output_dir: str = "/workspace/phi_ql/results"):
        """Save query result"""
        
        if result.get('status') == 'NO_REPAIR_FOUND':
            return {"status": "not_saved", "reason": "no repair found"}
        
        result_path = f"{output_dir}/repair_{result['thesis_id']}.json"
        with open(result_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        result_hash = hashlib.sha256(
            json.dumps(result, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "result_path": result_path,
            "result_hash": result_hash,
            "delta_hash": result['delta_set']['delta_hash']
        }


def test_repair_query():
    """Test REPAIR query"""
    
    # Mock knowledge base
    kb = {
        "theses": {
            "problematic_1": "All actions are morally good",
            "problematic_2": "Knowledge is always true belief"
        }
    }
    
    print("Initializing REPAIR(thesis, mincost) Query...\n")
    
    query_engine = RepairQuery(kb)
    
    # Test query
    thesis = "All actions are morally good"
    
    print(f"Executing: REPAIR({thesis}, mincost=True)\n")
    
    result = query_engine.execute(thesis, minimize_cost=True)
    
    if result.get('status') != 'NO_REPAIR_FOUND':
        print("Problems Identified:")
        for problem in result['problems_identified']:
            print(f"  - {problem['type']}: {problem['description']}")
        
        print(f"\nDelta Set:")
        delta = result['delta_set']
        print(f"  Modifications: {delta['modification_count']}")
        print(f"  Total cost: {delta['total_cost']:.2f}")
        print(f"  Delta hash: {delta['delta_hash'][:16]}...")
        
        print(f"\nModifications:")
        for mod in delta['modifications']:
            print(f"  - {mod['type']}: {mod['old_value']} → {mod['new_value']}")
        
        print(f"\nRepair Result:")
        print(f"  Original: {result['thesis']}")
        print(f"  Repaired: {result['repaired_thesis']}\n")
        
        # Save result
        save_info = query_engine.save_result(result)
        
        return query_engine, result
    else:
        print(f"Status: {result['status']}")
        print(f"Reason: {result['reason']}")
        return query_engine, result


if __name__ == "__main__":
    query_engine, result = test_repair_query()
    
    print("="*60)
    print("✓ REPAIR(thesis, mincost) query implemented")
    if result.get('status') != 'NO_REPAIR_FOUND':
        print(f"✓ Thesis repaired: {result['thesis']}")
        print(f"✓ Modifications applied: {result['delta_set']['modification_count']}")
        print(f"✓ Repair cost: {result['cost']:.2f}")
        print(f"✓ Result saved: phi_ql/results/repair_{result['thesis_id']}.json")
