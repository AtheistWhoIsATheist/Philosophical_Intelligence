#!/usr/bin/env python3
"""
Local Metrics Implementation
Tracks: validity, satisfiability, definition coverage, equivocation count
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

class LocalMetrics:
    def __init__(self):
        self.metrics = {
            "validity": {},
            "satisfiability": {},
            "definition_coverage": {},
            "equivocation_count": {}
        }
    
    def compute_validity(self, graph_data):
        """Compute validity metrics from argument graph"""
        valid_count = 0
        invalid_count = 0
        total_arguments = 0
        
        if "nodes" in graph_data:
            for node_file in Path("/workspace/graph/nodes").glob("*.json"):
                with open(node_file) as f:
                    node = json.load(f)
                    if node.get("type") == "argument":
                        total_arguments += 1
                        if node.get("valid", True):
                            valid_count += 1
                        else:
                            invalid_count += 1
        
        return {
            "total_arguments": total_arguments,
            "valid_arguments": valid_count,
            "invalid_arguments": invalid_count,
            "validity_rate": valid_count / max(total_arguments, 1)
        }
    
    def compute_satisfiability(self, formal_data):
        """Compute satisfiability metrics from formal layer"""
        sat_count = 0
        unsat_count = 0
        unknown_count = 0
        
        # Check formal proofs and countermodels
        formal_path = Path("/workspace/formal")
        if formal_path.exists():
            for proof_file in formal_path.glob("proofs/*.json"):
                try:
                    with open(proof_file) as f:
                        proof = json.load(f)
                        status = proof.get("status", "unknown")
                        if status == "sat":
                            sat_count += 1
                        elif status == "unsat":
                            unsat_count += 1
                        else:
                            unknown_count += 1
                except:
                    unknown_count += 1
        
        total = sat_count + unsat_count + unknown_count
        return {
            "satisfiable": sat_count,
            "unsatisfiable": unsat_count,
            "unknown": unknown_count,
            "sat_rate": sat_count / max(total, 1)
        }
    
    def compute_definition_coverage(self, vocab_data, corpus_data):
        """Compute definition coverage metrics"""
        defined_terms = set()
        used_terms = set()
        
        # Load defined terms from VOCAB
        vocab_path = Path("/workspace/docs/VOCAB.md")
        if vocab_path.exists():
            content = vocab_path.read_text()
            # Simple extraction - in production would use NLP
            for line in content.split('\n'):
                if line.startswith('- **') or line.startswith('## '):
                    term = line.strip('- **').strip('## ').split(':')[0].strip()
                    if term:
                        defined_terms.add(term.lower())
        
        # Load used terms from corpus
        corpus_path = Path("/workspace/corpus")
        if corpus_path.exists():
            for txt_file in corpus_path.glob("*.txt"):
                # Simplified - would use proper term extraction
                content = txt_file.read_text()
                # Count key philosophical terms
                key_terms = ["knowledge", "belief", "truth", "justification", 
                            "consciousness", "free will", "determinism", "causation"]
                for term in key_terms:
                    if term.lower() in content.lower():
                        used_terms.add(term.lower())
        
        covered = defined_terms.intersection(used_terms)
        uncovered = used_terms.difference(defined_terms)
        
        return {
            "defined_terms": len(defined_terms),
            "used_terms": len(used_terms),
            "covered_terms": len(covered),
            "uncovered_terms": len(uncovered),
            "coverage_rate": len(covered) / max(len(used_terms), 1),
            "uncovered_list": sorted(list(uncovered))[:10]  # Top 10
        }
    
    def compute_equivocation_count(self, graph_data):
        """Count equivocations in argument graph"""
        equivocations = []
        term_uses = {}
        
        # Scan for term usage across different contexts
        graph_path = Path("/workspace/graph/nodes")
        if graph_path.exists():
            for node_file in graph_path.glob("*.json"):
                try:
                    with open(node_file) as f:
                        node = json.load(f)
                        # Check for equivocation flags
                        if node.get("equivocation_detected"):
                            equivocations.append({
                                "node_id": node.get("id"),
                                "term": node.get("equivocated_term"),
                                "senses": node.get("conflicting_senses", [])
                            })
                except:
                    pass
        
        return {
            "total_equivocations": len(equivocations),
            "equivocations": equivocations[:5],  # Top 5
            "equivocation_rate": len(equivocations) / 100  # per 100 nodes
        }
    
    def compute_all(self):
        """Compute all local metrics"""
        print("Computing local metrics...")
        
        # Load data
        graph_data = {}
        formal_data = {}
        vocab_data = {}
        corpus_data = {}
        
        self.metrics["validity"] = self.compute_validity(graph_data)
        self.metrics["satisfiability"] = self.compute_satisfiability(formal_data)
        self.metrics["definition_coverage"] = self.compute_definition_coverage(vocab_data, corpus_data)
        self.metrics["equivocation_count"] = self.compute_equivocation_count(graph_data)
        
        return self.metrics
    
    def save(self, output_path):
        """Save metrics to file"""
        metrics_output = {
            "timestamp": datetime.now().isoformat(),
            "metrics": self.metrics,
            "hash": hashlib.sha256(json.dumps(self.metrics, sort_keys=True).encode()).hexdigest()
        }
        
        with open(output_path, 'w') as f:
            json.dump(metrics_output, f, indent=2)
        
        return metrics_output["hash"]

if __name__ == "__main__":
    lm = LocalMetrics()
    lm.compute_all()
    hash_val = lm.save("/workspace/metrics/local_metrics.json")
    print(f"✅ Local metrics computed and saved")
    print(f"📊 Validity rate: {lm.metrics['validity'].get('validity_rate', 0):.2%}")
    print(f"📊 Coverage rate: {lm.metrics['definition_coverage'].get('coverage_rate', 0):.2%}")
    print(f"📊 Hash: {hash_val[:16]}...")
