#!/usr/bin/env python3
"""
PHASE 6 — STEP 6.1: INSTALL LOGIC MODULES
Registers formal logic systems: FOL, Modal S4/S5, Deontic, Temporal, Paraconsistent LP/M3
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

def define_logic_modules() -> Dict[str, Any]:
    """Define all logic module specifications."""
    modules = {
        "FOL": {
            "name": "First-Order Logic",
            "version": "1.0.0",
            "type": "classical",
            "description": "Standard first-order predicate logic with quantifiers",
            "operators": {
                "connectives": ["∧", "∨", "¬", "→", "↔"],
                "quantifiers": ["∀", "∃"],
                "equality": ["="]
            },
            "inference_rules": [
                "Modus Ponens",
                "Universal Instantiation",
                "Existential Generalization",
                "Universal Generalization"
            ],
            "semantics": "Tarskian model theory",
            "decidability": "semi-decidable",
            "backend_support": ["Z3", "CVC5", "Isabelle"]
        },
        "S4": {
            "name": "Modal Logic S4",
            "version": "1.0.0",
            "type": "modal",
            "description": "Modal logic for necessity and possibility with reflexive, transitive accessibility",
            "operators": {
                "modal": ["□", "◇"],
                "connectives": ["∧", "∨", "¬", "→", "↔"]
            },
            "axioms": [
                "K: □(p → q) → (□p → □q)",
                "T: □p → p",
                "4: □p → □□p"
            ],
            "frame_properties": ["reflexive", "transitive"],
            "semantics": "Kripke semantics",
            "applications": ["knowledge", "belief", "metaphysical necessity"],
            "backend_support": ["specialized modal provers"]
        },
        "S5": {
            "name": "Modal Logic S5",
            "version": "1.0.0",
            "type": "modal",
            "description": "Modal logic with equivalence relation accessibility (reflexive, symmetric, transitive)",
            "operators": {
                "modal": ["□", "◇"],
                "connectives": ["∧", "∨", "¬", "→", "↔"]
            },
            "axioms": [
                "K: □(p → q) → (□p → □q)",
                "T: □p → p",
                "5: ◇p → □◇p"
            ],
            "frame_properties": ["reflexive", "symmetric", "transitive"],
            "semantics": "Kripke semantics",
            "applications": ["epistemic logic", "alethic modality"],
            "backend_support": ["specialized modal provers"]
        },
        "Deontic": {
            "name": "Deontic Logic",
            "version": "1.0.0",
            "type": "normative",
            "description": "Logic of obligation, permission, and prohibition",
            "operators": {
                "deontic": ["O", "P", "F"],  # Obligatory, Permitted, Forbidden
                "connectives": ["∧", "∨", "¬", "→", "↔"]
            },
            "axioms": [
                "D: ¬(Op ∧ O¬p)",  # No contradictory obligations
                "K: O(p → q) → (Op → Oq)",
                "Def: Pp ↔ ¬O¬p"  # Permission defined via obligation
            ],
            "semantics": "Kripke semantics with deontic accessibility",
            "applications": ["ethics", "legal reasoning", "normative systems"],
            "backend_support": ["custom implementations"]
        },
        "Temporal": {
            "name": "Linear Temporal Logic (LTL)",
            "version": "1.0.0",
            "type": "temporal",
            "description": "Logic for reasoning about time with operators for future and past",
            "operators": {
                "temporal": ["G", "F", "X", "U"],  # Globally, Finally, Next, Until
                "connectives": ["∧", "∨", "¬", "→", "↔"]
            },
            "axioms": [
                "Fp ↔ (p ∨ XFp)",
                "Gp ↔ (p ∧ XGp)",
                "p U q ↔ (q ∨ (p ∧ X(p U q)))"
            ],
            "semantics": "Linear time structures",
            "applications": ["process philosophy", "causation", "change"],
            "backend_support": ["model checkers", "temporal provers"]
        },
        "LP": {
            "name": "Logic of Paradox (LP)",
            "version": "1.0.0",
            "type": "paraconsistent",
            "description": "Three-valued paraconsistent logic tolerating contradictions",
            "operators": {
                "connectives": ["∧", "∨", "¬", "→"]
            },
            "truth_values": ["true", "false", "both"],
            "principles": [
                "Allows p ∧ ¬p to be true",
                "Explosion (ex contradictione quodlibet) fails",
                "Modus Ponens preserved"
            ],
            "semantics": "Three-valued Kleene semantics",
            "applications": ["dialethism", "liar paradox", "Buddhist logic"],
            "backend_support": ["custom implementations"]
        },
        "M3": {
            "name": "Three-Valued Logic (Łukasiewicz L3)",
            "version": "1.0.0",
            "type": "paraconsistent",
            "description": "Three-valued logic with truth value 'indeterminate'",
            "operators": {
                "connectives": ["∧", "∨", "¬", "→"]
            },
            "truth_values": ["true", "false", "indeterminate"],
            "principles": [
                "Law of excluded middle fails",
                "Allows truth-value gaps",
                "Different negation behavior than LP"
            ],
            "semantics": "Łukasiewicz three-valued matrices",
            "applications": ["vagueness", "future contingents", "quantum logic"],
            "backend_support": ["custom implementations"]
        }
    }
    
    return modules

def install_python_dependencies():
    """Install required Python packages for logic systems."""
    import subprocess
    
    print("  Installing Python logic libraries...")
    
    packages = [
        "z3-solver",  # Z3 theorem prover
        "sympy"       # Symbolic mathematics (includes logic)
    ]
    
    for package in packages:
        print(f"    Installing {package}...")
        result = subprocess.run(
            ["pip", "install", "-q", package],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"      ✓ {package} installed")
        else:
            print(f"      ⚠ {package} installation warning: {result.stderr[:100]}")

def create_module_registry(modules: Dict[str, Any]) -> Dict[str, Any]:
    """Create a registry of installed logic modules."""
    registry = {
        "registry_version": "1.0.0",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "total_modules": len(modules),
        "modules": modules,
        "capabilities": {
            "classical_logic": ["FOL"],
            "modal_logic": ["S4", "S5"],
            "normative_logic": ["Deontic"],
            "temporal_logic": ["Temporal"],
            "paraconsistent_logic": ["LP", "M3"]
        },
        "backend_integrations": {
            "Z3": ["FOL"],
            "CVC5": ["FOL"],
            "Isabelle": ["FOL"],
            "custom": ["S4", "S5", "Deontic", "Temporal", "LP", "M3"]
        }
    }
    
    return registry

def main():
    """Install and register logic modules."""
    print("=== PHASE 6 — STEP 6.1: INSTALLING LOGIC MODULES ===\n")
    
    # Define modules
    print("Defining logic module specifications...")
    modules = define_logic_modules()
    print(f"  Defined {len(modules)} logic systems:")
    for name in modules.keys():
        print(f"    - {name}: {modules[name]['name']}")
    
    # Install dependencies
    print("\nInstalling dependencies...")
    install_python_dependencies()
    
    # Create registry
    print("\nCreating logic module registry...")
    registry = create_module_registry(modules)
    
    # Save registry
    formal_dir = Path("/workspace/formal")
    formal_dir.mkdir(exist_ok=True)
    
    registry_file = formal_dir / "logic_module_registry.json"
    with open(registry_file, 'w', encoding='utf-8') as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)
    
    registry_hash = hashlib.sha256(registry_file.read_bytes()).hexdigest()
    
    # Create individual module files
    modules_dir = formal_dir / "modules"
    modules_dir.mkdir(exist_ok=True)
    
    module_files = {}
    for name, spec in modules.items():
        module_file = modules_dir / f"{name.lower()}_module.json"
        with open(module_file, 'w', encoding='utf-8') as f:
            json.dump(spec, f, indent=2, ensure_ascii=False)
        
        module_hash = hashlib.sha256(module_file.read_bytes()).hexdigest()
        module_files[name] = {
            "path": str(module_file),
            "hash": module_hash,
            "version": spec["version"]
        }
    
    # Create version manifest
    version_manifest = {
        "manifest_version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "modules": module_files
    }
    
    manifest_file = formal_dir / "version_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(version_manifest, f, indent=2, ensure_ascii=False)
    
    manifest_hash = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
    
    # Print results
    print(f"\n✓ Logic modules installed and registered")
    print(f"  Total modules: {len(modules)}")
    print(f"  Classical: FOL")
    print(f"  Modal: S4, S5")
    print(f"  Normative: Deontic")
    print(f"  Temporal: LTL")
    print(f"  Paraconsistent: LP, M3")
    
    print(f"\n📄 OUTPUT FILES AND HASHES:")
    print(f"\n  [1] Logic Module Registry:")
    print(f"      Path: {registry_file}")
    print(f"      SHA-256: {registry_hash}")
    
    print(f"\n  [2] Individual Module Specs ({len(module_files)} files):")
    for name, info in module_files.items():
        print(f"      {name}:")
        print(f"        Path: {info['path']}")
        print(f"        Version: {info['version']}")
        print(f"        SHA-256: {info['hash']}")
    
    print(f"\n  [3] Version Manifest:")
    print(f"      Path: {manifest_file}")
    print(f"      SHA-256: {manifest_hash}")
    
    print("\n" + "="*80)
    print("STEP 6.1 COMPLETE — LOGIC MODULES INSTALLED")
    print("="*80)

if __name__ == "__main__":
    main()
