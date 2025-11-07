#!/usr/bin/env python3
"""
Global Metrics Implementation
Tracks: parsimony, unification, resilience, provenance completeness
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

class GlobalMetrics:
    def __init__(self):
        self.metrics = {
            "parsimony": {},
            "unification": {},
            "resilience": {},
            "provenance_completeness": {}
        }
    
    def compute_parsimony(self, graph_data):
        """Compute parsimony score - prefer simpler explanations"""
        total_nodes = 0
        total_edges = 0
        total_premises = 0
        
        # Count graph complexity
        nodes_path = Path("/workspace/graph/nodes")
        if nodes_path.exists():
            total_nodes = len(list(nodes_path.glob("*.json")))
        
        edges_file = Path("/workspace/graph/edges.json")
        if edges_file.exists():
            with open(edges_file) as f:
                edges_data = json.load(f)
                if isinstance(edges_data, list):
                    total_edges = len(edges_data)
                else:
                    total_edges = len(edges_data.get("edges", []))
        
        # Average premises per argument
        avg_premises = 0
        if nodes_path.exists():
            premise_counts = []
            for node_file in nodes_path.glob("*.json"):
                try:
                    with open(node_file) as f:
                        node = json.load(f)
                        if node.get("type") == "argument":
                            premise_counts.append(len(node.get("premises", [])))
                except:
                    pass
            avg_premises = sum(premise_counts) / max(len(premise_counts), 1)
        
        # Parsimony score (lower is better)
        parsimony_score = (total_nodes + total_edges) / max(total_nodes, 1)
        
        return {
            "total_nodes": total_nodes,
            "total_edges": total_edges,
            "avg_premises_per_argument": round(avg_premises, 2),
            "parsimony_score": round(parsimony_score, 2),
            "complexity_class": "low" if parsimony_score < 2 else "medium" if parsimony_score < 4 else "high"
        }
    
    def compute_unification(self, graph_data):
        """Compute unification score - how well concepts connect"""
        connected_components = 1  # Simplified
        bridging_concepts = 0
        cross_domain_links = 0
        
        # Check for bridging nodes (high degree)
        nodes_path = Path("/workspace/graph/nodes")
        edges_file = Path("/workspace/graph/edges.json")
        
        if edges_file.exists() and nodes_path.exists():
            with open(edges_file) as f:
                edges_data = json.load(f)
                edges = edges_data if isinstance(edges_data, list) else edges_data.get("edges", [])
                
                # Build degree map
                degree_map = {}
                for edge in edges:
                    source = edge.get("source")
                    target = edge.get("target")
                    degree_map[source] = degree_map.get(source, 0) + 1
                    degree_map[target] = degree_map.get(target, 0) + 1
                
                # High-degree nodes are bridging concepts
                bridging_concepts = sum(1 for d in degree_map.values() if d >= 5)
                
                # Count cross-domain edges (simplified)
                cross_domain_links = len([e for e in edges if e.get("type") == "analogizes"])
        
        unification_score = (bridging_concepts + cross_domain_links) / max(1, 10)  # Normalized
        
        return {
            "connected_components": connected_components,
            "bridging_concepts": bridging_concepts,
            "cross_domain_links": cross_domain_links,
            "unification_score": round(unification_score, 2),
            "integration_level": "high" if unification_score > 0.7 else "medium" if unification_score > 0.4 else "low"
        }
    
    def compute_resilience(self, test_results):
        """Compute resilience under perturbation"""
        # Check stability across different test conditions
        stable_outputs = 0
        unstable_outputs = 0
        
        # Check PHI-QL test results
        phi_ql_results = Path("/workspace/phi_ql/results")
        if phi_ql_results.exists():
            for result_file in phi_ql_results.glob("*.json"):
                try:
                    with open(result_file) as f:
                        result = json.load(f)
                        if result.get("stable", True):
                            stable_outputs += 1
                        else:
                            unstable_outputs += 1
                except:
                    unstable_outputs += 1
        
        total = stable_outputs + unstable_outputs
        resilience_score = stable_outputs / max(total, 1)
        
        return {
            "stable_outputs": stable_outputs,
            "unstable_outputs": unstable_outputs,
            "resilience_score": round(resilience_score, 2),
            "robustness_rating": "excellent" if resilience_score > 0.95 else "good" if resilience_score > 0.85 else "needs_improvement"
        }
    
    def compute_provenance_completeness(self):
        """Check provenance completeness across all nodes"""
        nodes_with_provenance = 0
        nodes_without_provenance = 0
        incomplete_provenance = 0
        
        nodes_path = Path("/workspace/graph/nodes")
        if nodes_path.exists():
            for node_file in nodes_path.glob("*.json"):
                try:
                    with open(node_file) as f:
                        node = json.load(f)
                        prov = node.get("provenance", {})
                        
                        if not prov:
                            nodes_without_provenance += 1
                        elif all(k in prov for k in ["who", "when", "how", "source"]):
                            nodes_with_provenance += 1
                        else:
                            incomplete_provenance += 1
                except:
                    nodes_without_provenance += 1
        
        total = nodes_with_provenance + nodes_without_provenance + incomplete_provenance
        completeness_score = nodes_with_provenance / max(total, 1)
        
        return {
            "complete_provenance": nodes_with_provenance,
            "incomplete_provenance": incomplete_provenance,
            "missing_provenance": nodes_without_provenance,
            "completeness_score": round(completeness_score, 2),
            "compliance_status": "compliant" if completeness_score >= 0.99 else "non_compliant"
        }
    
    def compute_all(self):
        """Compute all global metrics"""
        print("Computing global metrics...")
        
        graph_data = {}
        test_results = {}
        
        self.metrics["parsimony"] = self.compute_parsimony(graph_data)
        self.metrics["unification"] = self.compute_unification(graph_data)
        self.metrics["resilience"] = self.compute_resilience(test_results)
        self.metrics["provenance_completeness"] = self.compute_provenance_completeness()
        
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
    gm = GlobalMetrics()
    gm.compute_all()
    hash_val = gm.save("/workspace/metrics/global_metrics.json")
    print(f"✅ Global metrics computed and saved")
    print(f"📊 Parsimony score: {gm.metrics['parsimony'].get('parsimony_score', 0)}")
    print(f"📊 Unification score: {gm.metrics['unification'].get('unification_score', 0)}")
    print(f"📊 Hash: {hash_val[:16]}...")
