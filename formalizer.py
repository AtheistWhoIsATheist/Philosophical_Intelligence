"""
PHASE 7.3 — FORMALIZER MODULE
Requires formal logic output or explicit CANNOT_FORMALIZE(reason)
"""

import json
import hashlib
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from enum import Enum

class LogicType(Enum):
    FOL = "first_order_logic"
    MODAL = "modal_logic"
    DEONTIC = "deontic_logic"
    TEMPORAL = "temporal_logic"
    PROPOSITIONAL = "propositional_logic"


class FormalizationResult:
    """Result of formalization attempt"""
    def __init__(self, success: bool, formula: Optional[str] = None, 
                 logic_type: Optional[LogicType] = None, 
                 reason: Optional[str] = None):
        self.success = success
        self.formula = formula
        self.logic_type = logic_type
        self.reason = reason
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            "success": self.success,
            "formula": self.formula,
            "logic_type": self.logic_type.value if self.logic_type else None,
            "cannot_formalize_reason": self.reason if not self.success else None,
            "timestamp": self.timestamp
        }


class Formalizer:
    """Translates natural language to formal logic"""
    
    def __init__(self):
        self.failure_log = []
        self.success_count = 0
        self.failure_count = 0
        
        # Pattern templates for common logical structures
        self.patterns = self._load_patterns()
    
    def _load_patterns(self) -> Dict:
        """Load NL→Logic mapping templates"""
        return {
            "universal": {
                "patterns": [
                    r"all (\w+) are (\w+)",
                    r"every (\w+) is (\w+)",
                    r"any (\w+) is (\w+)"
                ],
                "template": "∀x ({0}(x) → {1}(x))",
                "logic_type": LogicType.FOL
            },
            "existential": {
                "patterns": [
                    r"some (\w+) (are|is) (\w+)",
                    r"there exists? (\w+) (?:that|which) (?:are|is) (\w+)"
                ],
                "template": "∃x ({0}(x) ∧ {1}(x))",
                "logic_type": LogicType.FOL
            },
            "conditional": {
                "patterns": [
                    r"if (.*?) then (.*)",
                    r"(.*?) implies (.*)",
                    r"(.*?) entails (.*)"
                ],
                "template": "({0} → {1})",
                "logic_type": LogicType.PROPOSITIONAL
            },
            "necessary": {
                "patterns": [
                    r"necessarily (.*)",
                    r"it is necessary that (.*)",
                    r"must (.*)"
                ],
                "template": "□({0})",
                "logic_type": LogicType.MODAL
            },
            "possible": {
                "patterns": [
                    r"possibly (.*)",
                    r"it is possible that (.*)",
                    r"might (.*)",
                    r"could (.*)"
                ],
                "template": "◇({0})",
                "logic_type": LogicType.MODAL
            },
            "obligatory": {
                "patterns": [
                    r"ought to (.*)",
                    r"should (.*)",
                    r"it is obligatory (?:that|to) (.*)"
                ],
                "template": "O({0})",
                "logic_type": LogicType.DEONTIC
            },
            "permitted": {
                "patterns": [
                    r"may (.*)",
                    r"it is permitted (?:that|to) (.*)",
                    r"(?:is )?allowed to (.*)"
                ],
                "template": "P({0})",
                "logic_type": LogicType.DEONTIC
            },
            "always": {
                "patterns": [
                    r"always (.*)",
                    r"at all times (.*)",
                    r"eternally (.*)"
                ],
                "template": "G({0})",
                "logic_type": LogicType.TEMPORAL
            },
            "eventually": {
                "patterns": [
                    r"eventually (.*)",
                    r"at some future time (.*)",
                    r"will (?:be|become) (.*)"
                ],
                "template": "F({0})",
                "logic_type": LogicType.TEMPORAL
            },
            "negation": {
                "patterns": [
                    r"not (.*)",
                    r"it is false that (.*)"
                ],
                "template": "¬({0})",
                "logic_type": LogicType.PROPOSITIONAL
            },
            "conjunction": {
                "patterns": [
                    r"(.*?) and (.*)",
                    r"both (.*?) and (.*)"
                ],
                "template": "({0} ∧ {1})",
                "logic_type": LogicType.PROPOSITIONAL
            },
            "disjunction": {
                "patterns": [
                    r"(.*?) or (.*)",
                    r"either (.*?) or (.*)"
                ],
                "template": "({0} ∨ {1})",
                "logic_type": LogicType.PROPOSITIONAL
            }
        }
    
    def _atomize(self, text: str) -> str:
        """Convert simple predicate to atomic formula"""
        # Remove articles
        text = re.sub(r'\b(a|an|the)\b', '', text).strip()
        # Capitalize first letter, remove spaces
        return text.replace(' ', '_').upper()
    
    def formalize(self, statement: str) -> FormalizationResult:
        """
        Attempt to formalize natural language statement
        Returns FormalizationResult with formula or CANNOT_FORMALIZE reason
        """
        statement_lower = statement.lower().strip()
        
        # Try each pattern category
        for category, spec in self.patterns.items():
            for pattern in spec['patterns']:
                match = re.match(pattern, statement_lower)
                if match:
                    groups = match.groups()
                    
                    # Process matched groups
                    atoms = [self._atomize(g) for g in groups]
                    
                    # Format template
                    try:
                        formula = spec['template'].format(*atoms)
                        self.success_count += 1
                        return FormalizationResult(
                            success=True,
                            formula=formula,
                            logic_type=spec['logic_type']
                        )
                    except:
                        continue
        
        # Could not formalize
        reason = self._diagnose_failure(statement)
        self.failure_count += 1
        
        failure_entry = {
            "statement": statement,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        }
        self.failure_log.append(failure_entry)
        
        return FormalizationResult(
            success=False,
            reason=reason
        )
    
    def _diagnose_failure(self, statement: str) -> str:
        """Diagnose why formalization failed"""
        reasons = []
        
        if len(statement.split()) > 50:
            reasons.append("EXCESSIVE_COMPLEXITY: Statement too long for direct formalization")
        
        if '?' in statement:
            reasons.append("INTERROGATIVE: Questions cannot be directly formalized as propositions")
        
        if any(word in statement.lower() for word in ['beautiful', 'ugly', 'good', 'bad', 'better', 'worse']):
            reasons.append("AESTHETIC_EVALUATIVE: Contains aesthetic or evaluative terms requiring value theory")
        
        if any(word in statement.lower() for word in ['i', 'me', 'my', 'you', 'your']):
            reasons.append("INDEXICAL: Contains indexical or context-dependent terms")
        
        if '"' in statement or "'" in statement:
            reasons.append("META_LINGUISTIC: Contains quotation or meta-linguistic reference")
        
        if not reasons:
            reasons.append("UNRECOGNIZED_STRUCTURE: No matching logical pattern found")
        
        return "; ".join(reasons)
    
    def batch_formalize(self, statements: List[str]) -> List[FormalizationResult]:
        """Formalize multiple statements"""
        return [self.formalize(stmt) for stmt in statements]
    
    def save_results(self, output_dir: str = "/workspace/ai_toolchain/formalizer"):
        """Save formalization results and failure log"""
        
        summary = {
            "total_attempts": self.success_count + self.failure_count,
            "successful": self.success_count,
            "failed": self.failure_count,
            "success_rate": self.success_count / (self.success_count + self.failure_count) 
                           if (self.success_count + self.failure_count) > 0 else 0,
            "timestamp": datetime.now().isoformat()
        }
        
        summary_path = f"{output_dir}/formalization_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        summary_hash = hashlib.sha256(
            json.dumps(summary, sort_keys=True).encode()
        ).hexdigest()
        
        # Save failure log
        failure_data = {
            "total_failures": len(self.failure_log),
            "failures": self.failure_log,
            "timestamp": datetime.now().isoformat()
        }
        
        failure_path = f"{output_dir}/failure_log.json"
        with open(failure_path, 'w') as f:
            json.dump(failure_data, f, indent=2)
        
        failure_hash = hashlib.sha256(
            json.dumps(failure_data, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "summary_path": summary_path,
            "summary_hash": summary_hash,
            "failure_log_path": failure_path,
            "failure_log_hash": failure_hash,
            "success_count": self.success_count,
            "failure_count": self.failure_count,
            "success_rate": summary['success_rate']
        }


def test_formalizer():
    """Run formalization tests"""
    formalizer = Formalizer()
    
    test_statements = [
        "All humans are mortal",
        "If it rains then the ground is wet",
        "Necessarily, 2+2=4",
        "It is obligatory to keep promises",
        "Some cats are black",
        "Eventually peace will prevail",
        "Possibly there exists life on Mars",
        "What is the meaning of life?",  # Should fail - question
        "This painting is beautiful",     # Should fail - aesthetic
        "I am hungry",                    # Should fail - indexical
    ]
    
    print("Running formalization tests...\n")
    
    for stmt in test_statements:
        result = formalizer.formalize(stmt)
        
        if result.success:
            print(f"✓ SUCCESS")
            print(f"  Statement: {stmt}")
            print(f"  Formula: {result.formula}")
            print(f"  Logic: {result.logic_type.value}\n")
        else:
            print(f"✗ CANNOT_FORMALIZE")
            print(f"  Statement: {stmt}")
            print(f"  Reason: {result.reason}\n")
    
    return formalizer


if __name__ == "__main__":
    print("Initializing Formalizer Module...\n")
    
    formalizer = test_formalizer()
    
    # Save results
    results = formalizer.save_results()
    
    print("\n" + "="*60)
    print("✓ Formalizer activated")
    print(f"✓ Success count: {results['success_count']}")
    print(f"✓ Failure count: {results['failure_count']}")
    print(f"✓ Success rate: {results['success_rate']:.1%}")
    print(f"✓ Summary: {results['summary_path']}")
    print(f"✓ Summary hash: {results['summary_hash'][:16]}...")
    print(f"✓ Failure log: {results['failure_log_path']}")
    print(f"✓ Failure log hash: {results['failure_log_hash'][:16]}...")
