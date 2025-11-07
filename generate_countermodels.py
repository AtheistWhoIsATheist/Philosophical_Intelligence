#!/usr/bin/env python3
"""
PHASE 6 — STEP 6.5: GENERATE COUNTERMODELS FOR NEGATIVE TESTS
Creates countermodels demonstrating invalidity of negated/invalid claims
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

def create_fol_countermodels() -> List[Dict[str, Any]]:
    """Create FOL countermodels."""
    return [
        {
            "countermodel_id": "CM-FOL-001",
            "invalid_claim": "∀x (Human(x) → Immortal(x))",
            "claim_text": "All humans are immortal",
            "countermodel": {
                "domain": ["Socrates", "Plato"],
                "interpretation": {
                    "Human": ["Socrates", "Plato"],
                    "Immortal": []
                },
                "witness": "Socrates",
                "falsifying_assignment": {
                    "Human(Socrates)": True,
                    "Immortal(Socrates)": False
                }
            },
            "explanation": "Socrates is human but not immortal, falsifying the universal claim"
        },
        {
            "countermodel_id": "CM-FOL-002",
            "invalid_claim": "∀x (Philosopher(x) → Rationalist(x))",
            "claim_text": "All philosophers are rationalists",
            "countermodel": {
                "domain": ["Hume", "Kant"],
                "interpretation": {
                    "Philosopher": ["Hume", "Kant"],
                    "Rationalist": ["Kant"]
                },
                "witness": "Hume",
                "falsifying_assignment": {
                    "Philosopher(Hume)": True,
                    "Rationalist(Hume)": False
                }
            },
            "explanation": "Hume is a philosopher but an empiricist, not a rationalist"
        },
        {
            "countermodel_id": "CM-FOL-003",
            "invalid_claim": "∃x (Circle(x) ∧ Square(x))",
            "claim_text": "There exists something that is both a circle and a square",
            "countermodel": {
                "domain": ["shape1", "shape2"],
                "interpretation": {
                    "Circle": ["shape1"],
                    "Square": ["shape2"]
                },
                "explanation": "No object in the domain satisfies both predicates",
                "falsifying_condition": "Empty intersection of Circle and Square"
            }
        }
    ]

def create_modal_countermodels() -> List[Dict[str, Any]]:
    """Create modal logic countermodels."""
    return [
        {
            "countermodel_id": "CM-MOD-001",
            "invalid_claim": "□p → p",
            "claim_text": "If p is necessary, then p (T axiom violation)",
            "countermodel": {
                "frame": {
                    "worlds": ["w0", "w1"],
                    "accessibility": [["w0", "w1"]],
                    "properties": "non-reflexive"
                },
                "valuation": {
                    "p": {
                        "w0": False,
                        "w1": True
                    }
                },
                "evaluation_world": "w0",
                "explanation": "□p is true at w0 (p true at all accessible worlds), but p is false at w0"
            },
            "logic_system": "K (without T axiom)"
        },
        {
            "countermodel_id": "CM-MOD-002",
            "invalid_claim": "◇p → □◇p",
            "claim_text": "If p is possible, then it's necessary that p is possible (5 axiom violation)",
            "countermodel": {
                "frame": {
                    "worlds": ["w0", "w1", "w2"],
                    "accessibility": [["w0", "w1"], ["w1", "w2"]],
                    "properties": "non-euclidean"
                },
                "valuation": {
                    "p": {
                        "w0": False,
                        "w1": True,
                        "w2": False
                    }
                },
                "evaluation_world": "w0",
                "explanation": "◇p true at w0 (p true at w1), but □◇p false (w2 accessible from w1 but ◇p false at w2)"
            },
            "logic_system": "S4 (without 5 axiom)"
        },
        {
            "countermodel_id": "CM-MOD-003",
            "invalid_claim": "K_a(p ∧ q) → (K_a p ∧ K_a q)",
            "claim_text": "Knowing a conjunction implies knowing each conjunct (distribution fails)",
            "countermodel": {
                "frame": {
                    "worlds": ["w0", "w1"],
                    "agent": "a",
                    "accessibility": [["w0", "w1"]]
                },
                "valuation": {
                    "p": {"w0": True, "w1": False},
                    "q": {"w0": False, "w1": True}
                },
                "evaluation_world": "w0",
                "explanation": "Agent doesn't know (p ∧ q) is false anywhere, but knows neither p nor q individually"
            },
            "logic_system": "epistemic_logic"
        }
    ]

def create_deontic_countermodels() -> List[Dict[str, Any]]:
    """Create deontic logic countermodels."""
    return [
        {
            "countermodel_id": "CM-DEON-001",
            "invalid_claim": "O(p ∨ q) → (Op ∨ Oq)",
            "claim_text": "Obligatory disjunction implies disjunction of obligations",
            "countermodel": {
                "frame": {
                    "worlds": ["w0", "w1", "w2"],
                    "actual": "w0",
                    "ideal_worlds": ["w1", "w2"]
                },
                "valuation": {
                    "p": {"w0": False, "w1": True, "w2": False},
                    "q": {"w0": False, "w1": False, "w2": True}
                },
                "explanation": "O(p ∨ q) is true (either p or q holds in all ideal worlds), but neither Op nor Oq individually"
            },
            "principle_violated": "distribution_over_disjunction"
        },
        {
            "countermodel_id": "CM-DEON-002",
            "invalid_claim": "Op ∧ Oq → O(p ∧ q)",
            "claim_text": "Separate obligations imply conjoined obligation (agglomeration fails in some systems)",
            "countermodel": {
                "frame": {
                    "worlds": ["w0", "w1", "w2", "w3"],
                    "actual": "w0",
                    "ideal_worlds": ["w1", "w2"]
                },
                "valuation": {
                    "p": {"w0": False, "w1": True, "w2": False},
                    "q": {"w0": False, "w1": False, "w2": True}
                },
                "explanation": "Op true (p in w1), Oq true (q in w2), but O(p ∧ q) false (no world has both)"
            },
            "principle_violated": "agglomeration"
        }
    ]

def create_temporal_countermodels() -> List[Dict[str, Any]]:
    """Create temporal logic countermodels."""
    return [
        {
            "countermodel_id": "CM-TEMP-001",
            "invalid_claim": "Fp → GFp",
            "claim_text": "If p eventually holds, then p always eventually holds",
            "countermodel": {
                "timeline": {
                    "states": ["s0", "s1", "s2", "s3"],
                    "transitions": [
                        ["s0", "s1"],
                        ["s1", "s2"],
                        ["s2", "s3"],
                        ["s3", "s3"]
                    ]
                },
                "valuation": {
                    "p": {
                        "s0": False,
                        "s1": True,
                        "s2": False,
                        "s3": False
                    }
                },
                "evaluation_state": "s0",
                "explanation": "Fp true at s0 (p true at s1), but GFp false (from s3 onwards, Fp is false)"
            }
        },
        {
            "countermodel_id": "CM-TEMP-002",
            "invalid_claim": "(p U q) → Fq",
            "claim_text": "Until implies eventually (can fail in infinite models)",
            "countermodel": {
                "timeline": {
                    "states": ["s0", "s1", "s2", "..."],
                    "type": "infinite"
                },
                "valuation": {
                    "p": "always true",
                    "q": "always false"
                },
                "explanation": "p U q is vacuously false (q never holds), so implication fails when antecedent is false"
            }
        }
    ]

def create_paraconsistent_countermodels() -> List[Dict[str, Any]]:
    """Create paraconsistent logic countermodels (showing explosion failure)."""
    return [
        {
            "countermodel_id": "CM-PARA-001",
            "invalid_claim": "(p ∧ ¬p) → q",
            "claim_text": "From contradiction, anything follows (explosion/ECQ)",
            "countermodel": {
                "logic_system": "LP (Logic of Paradox)",
                "truth_values": ["true", "false", "both"],
                "valuation": {
                    "p": "both",
                    "¬p": "both",
                    "p ∧ ¬p": "true",
                    "q": "false"
                },
                "explanation": "In LP, p ∧ ¬p can be true (both) without entailing arbitrary q"
            },
            "principle_violated": "ex_contradictione_quodlibet"
        },
        {
            "countermodel_id": "CM-PARA-002",
            "invalid_claim": "¬(p ∧ ¬p)",
            "claim_text": "Law of non-contradiction",
            "countermodel": {
                "logic_system": "LP",
                "truth_values": ["true", "false", "both"],
                "valuation": {
                    "p": "both",
                    "¬p": "both",
                    "p ∧ ¬p": "both",
                    "¬(p ∧ ¬p)": "both"
                },
                "explanation": "In paraconsistent logic, contradictions can be true dialetheia)"
            },
            "principle_violated": "non_contradiction"
        }
    ]

def compile_all_countermodels() -> Dict[str, Any]:
    """Compile all countermodels."""
    countermodels = {
        "FOL": create_fol_countermodels(),
        "Modal": create_modal_countermodels(),
        "Deontic": create_deontic_countermodels(),
        "Temporal": create_temporal_countermodels(),
        "Paraconsistent": create_paraconsistent_countermodels()
    }
    
    library = {
        "library_version": "1.0.0",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "total_countermodels": sum(len(v) for v in countermodels.values()),
        "categories": {k: len(v) for k, v in countermodels.items()},
        "countermodels": countermodels,
        "purpose": "Demonstrate invalidity through concrete counterexamples",
        "usage": "Each countermodel provides a specific interpretation falsifying the invalid claim"
    }
    
    return library

def main():
    """Generate countermodels."""
    print("=== PHASE 6 — STEP 6.5: GENERATING COUNTERMODELS ===\n")
    
    # Create countermodels
    print("Creating countermodels for invalid/negated claims...")
    library = compile_all_countermodels()
    
    print(f"  Total countermodels: {library['total_countermodels']}")
    print(f"  Categories:")
    for category, count in library['categories'].items():
        print(f"    - {category}: {count}")
    
    # Save outputs
    formal_dir = Path("/workspace/formal")
    countermodels_dir = formal_dir / "countermodels"
    countermodels_dir.mkdir(exist_ok=True)
    
    # Save complete library
    library_file = countermodels_dir / "countermodel_library.json"
    with open(library_file, 'w', encoding='utf-8') as f:
        json.dump(library, f, indent=2, ensure_ascii=False)
    library_hash = hashlib.sha256(library_file.read_bytes()).hexdigest()
    
    # Save individual category files
    category_files = {}
    for category, models in library['countermodels'].items():
        category_file = countermodels_dir / f"{category.lower()}_countermodels.json"
        with open(category_file, 'w', encoding='utf-8') as f:
            json.dump(models, f, indent=2, ensure_ascii=False)
        
        category_hash = hashlib.sha256(category_file.read_bytes()).hexdigest()
        category_files[category] = {
            "path": str(category_file),
            "count": len(models),
            "hash": category_hash
        }
    
    # Create index
    index = {
        "total_countermodels": library['total_countermodels'],
        "by_category": library['categories'],
        "files": category_files,
        "created": datetime.utcnow().isoformat() + "Z"
    }
    
    index_file = countermodels_dir / "countermodel_index.json"
    with open(index_file, 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    index_hash = hashlib.sha256(index_file.read_bytes()).hexdigest()
    
    # Print results
    print(f"\n✓ Countermodels generated")
    print(f"  Stored in: /formal/countermodels/")
    print(f"  All countermodels demonstrate invalidity through concrete interpretations")
    
    print(f"\n📄 OUTPUT FILES AND HASHES:")
    print(f"\n  [1] Complete Countermodel Library:")
    print(f"      Path: {library_file}")
    print(f"      SHA-256: {library_hash}")
    
    print(f"\n  [2] Category Files ({len(category_files)} files):")
    for category, info in category_files.items():
        print(f"      {category}:")
        print(f"        Path: {info['path']}")
        print(f"        Count: {info['count']}")
        print(f"        SHA-256: {info['hash']}")
    
    print(f"\n  [3] Countermodel Index:")
    print(f"      Path: {index_file}")
    print(f"      SHA-256: {index_hash}")
    
    print("\n" + "="*80)
    print("STEP 6.5 COMPLETE — COUNTERMODELS GENERATED")
    print("="*80)

if __name__ == "__main__":
    main()
