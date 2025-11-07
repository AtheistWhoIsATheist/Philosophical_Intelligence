#!/usr/bin/env python3
"""
Methods Capsule Generator
Packages all information needed to reproduce a run
"""
import json
import hashlib
import tarfile
from datetime import datetime
from pathlib import Path

class MethodsCapsule:
    def __init__(self, run_id):
        self.run_id = run_id
        self.capsule = {
            "run_id": run_id,
            "timestamp": datetime.now().isoformat(),
            "configs": {},
            "seeds": {},
            "images": {},
            "budgets": {},
            "hashes": {},
            "artifacts": []
        }
    
    def add_config(self, name, config_data):
        """Add configuration file"""
        config_hash = hashlib.sha256(
            json.dumps(config_data, sort_keys=True).encode()
        ).hexdigest()
        
        self.capsule["configs"][name] = {
            "data": config_data,
            "hash": config_hash
        }
        
        return config_hash
    
    def add_seed(self, component, seed_value):
        """Record random seed"""
        self.capsule["seeds"][component] = seed_value
    
    def add_image(self, component, image_uri):
        """Record container/model image"""
        self.capsule["images"][component] = image_uri
    
    def add_budget(self, resource, amount):
        """Record resource budget"""
        self.capsule["budgets"][resource] = amount
    
    def add_artifact(self, artifact_path, description):
        """Add output artifact"""
        path = Path(artifact_path)
        if path.exists():
            with open(path, 'rb') as f:
                content = f.read()
                artifact_hash = hashlib.sha256(content).hexdigest()
        else:
            artifact_hash = "missing"
        
        self.capsule["artifacts"].append({
            "path": str(artifact_path),
            "description": description,
            "hash": artifact_hash
        })
        
        self.capsule["hashes"][str(artifact_path)] = artifact_hash
        
        return artifact_hash
    
    def add_provenance(self, entity_id, who, when, how, tools):
        """Add provenance information"""
        if "provenance" not in self.capsule:
            self.capsule["provenance"] = {}
        
        self.capsule["provenance"][entity_id] = {
            "who": who,
            "when": when,
            "how": how,
            "tools": tools
        }
    
    def finalize(self):
        """Compute capsule hash"""
        capsule_str = json.dumps(self.capsule, sort_keys=True)
        capsule_hash = hashlib.sha256(capsule_str.encode()).hexdigest()
        self.capsule["capsule_hash"] = capsule_hash
        
        return capsule_hash
    
    def save(self, output_path):
        """Save capsule to JSON"""
        with open(output_path, 'w') as f:
            json.dump(self.capsule, f, indent=2)
        
        return self.capsule["capsule_hash"]
    
    def package(self, output_tarball):
        """Package capsule and artifacts into tarball"""
        with tarfile.open(output_tarball, 'w:gz') as tar:
            # Add capsule JSON
            capsule_path = f"/tmp/{self.run_id}_capsule.json"
            self.save(capsule_path)
            tar.add(capsule_path, arcname=f"{self.run_id}/capsule.json")
            
            # Add artifacts
            for artifact in self.capsule["artifacts"]:
                path = Path(artifact["path"])
                if path.exists():
                    tar.add(path, arcname=f"{self.run_id}/{path.name}")
        
        print(f"✅ Methods capsule packaged: {output_tarball}")
        return output_tarball

if __name__ == "__main__":
    # Create example capsule
    capsule = MethodsCapsule("run_2025_10_12_001")
    
    # Add configurations
    capsule.add_config("dag_config", {
        "pipeline": "thesis_analysis",
        "version": "1.0.0"
    })
    
    capsule.add_config("model_config", {
        "model": "gpt-4",
        "temperature": 0.7,
        "max_tokens": 2000
    })
    
    # Add seeds
    capsule.add_seed("random_seed", 42)
    capsule.add_seed("model_seed", 12345)
    
    # Add images/versions
    capsule.add_image("llm", "openai/gpt-4:2023-11-06")
    capsule.add_image("solver", "z3:4.12.2")
    
    # Add budgets
    capsule.add_budget("compute_hours", 2.5)
    capsule.add_budget("api_calls", 1000)
    capsule.add_budget("tokens", 100000)
    
    # Add artifacts
    capsule.add_artifact("/workspace/graph/argument_graph.json", "Main argument graph")
    capsule.add_artifact("/workspace/formal/proofs/proof_001.json", "Formal proof output")
    
    # Add provenance
    capsule.add_provenance(
        "thesis_001",
        who="MiniMax Agent",
        when="2025-10-12T12:00:00",
        how="Steelman transformation",
        tools=["gpt-4", "term_disciplinarian"]
    )
    
    # Finalize and save
    capsule_hash = capsule.finalize()
    capsule.save("/workspace/orchestrator/capsules/example_capsule.json")
    
    print(f"✅ Methods capsule created")
    print(f"📊 Capsule hash: {capsule_hash[:16]}...")
    print(f"📦 Artifacts: {len(capsule.capsule['artifacts'])}")
    print(f"🔧 Configs: {len(capsule.capsule['configs'])}")
