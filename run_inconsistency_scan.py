#!/usr/bin/env python3
"""
PHASE 5 — STEP 5.5: RUN INITIAL INCONSISTENCY SCAN
Detects contradictions and marks paraconsistent flags
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Tuple, Any

def load_graph() -> Dict[str, Any]:
    """Load the current argument graph."""
    graph_file = Path("/workspace/graph/argument_graph.json")
    with open(graph_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def detect_direct_contradictions(graph: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detect nodes that directly contradict each other."""
    nodes = graph["nodes"]
    contradictions = []
    
    for node in nodes:
        for target_id in node["edges"]["contradicts"]:
            # Find the target node
            target_node = None
            for n in nodes:
                if n["id"] == target_id:
                    target_node = n
                    break
            
            if target_node:
                # Check if this contradiction has already been recorded (avoid duplicates)
                exists = False
                for c in contradictions:
                    if (c["node1_id"] == node["id"] and c["node2_id"] == target_id) or \
                       (c["node1_id"] == target_id and c["node2_id"] == node["id"]):
                        exists = True
                        break
                
                if not exists:
                    contradictions.append({
                        "type": "direct_contradiction",
                        "node1_id": node["id"],
                        "node1_type": node["type"],
                        "node1_content": node["content"][:100],
                        "node2_id": target_id,
                        "node2_type": target_node["type"],
                        "node2_content": target_node["content"][:100],
                        "relation": "CONTRADICTS",
                        "severity": "HIGH"
                    })
    
    return contradictions

def detect_circular_implications(graph: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detect circular implication chains."""
    nodes = graph["nodes"]
    node_map = {n["id"]: n for n in nodes}
    
    # Build implication graph
    implies_graph = {n["id"]: n["edges"]["implies"] for n in nodes}
    
    # DFS to detect cycles
    def dfs_cycle_detect(node_id: str, visited: Set[str], rec_stack: Set[str], path: List[str]) -> List[str]:
        visited.add(node_id)
        rec_stack.add(node_id)
        path.append(node_id)
        
        for neighbor in implies_graph.get(node_id, []):
            if neighbor not in visited:
                cycle = dfs_cycle_detect(neighbor, visited, rec_stack, path.copy())
                if cycle:
                    return cycle
            elif neighbor in rec_stack:
                # Found a cycle
                cycle_start = path.index(neighbor)
                return path[cycle_start:] + [neighbor]
        
        rec_stack.remove(node_id)
        return None
    
    circles = []
    visited = set()
    
    for node_id in implies_graph.keys():
        if node_id not in visited:
            cycle = dfs_cycle_detect(node_id, visited, set(), [])
            if cycle:
                circles.append({
                    "type": "circular_implication",
                    "cycle": cycle,
                    "cycle_length": len(cycle) - 1,
                    "nodes": [{"id": nid, "content": node_map[nid]["content"][:50]} for nid in cycle[:-1]],
                    "severity": "MEDIUM"
                })
    
    return circles

def detect_supported_contradictions(graph: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detect cases where contradictory positions are both supported."""
    nodes = graph["nodes"]
    node_map = {n["id"]: n for n in nodes}
    
    supported_contradictions = []
    
    for node in nodes:
        # Check if this node has support
        if len(node["edges"]["supported_by"]) > 0:
            # Check if it has contradictory nodes that are also supported
            for contra_id in node["edges"]["contradicts"]:
                contra_node = node_map.get(contra_id)
                if contra_node and len(contra_node["edges"]["supported_by"]) > 0:
                    supported_contradictions.append({
                        "type": "supported_contradiction",
                        "node1_id": node["id"],
                        "node1_content": node["content"][:100],
                        "node1_support_count": len(node["edges"]["supported_by"]),
                        "node2_id": contra_id,
                        "node2_content": contra_node["content"][:100],
                        "node2_support_count": len(contra_node["edges"]["supported_by"]),
                        "severity": "HIGH",
                        "paraconsistent_flag": True
                    })
    
    return supported_contradictions

def detect_objection_conflicts(graph: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detect nodes that are both supported and objected to."""
    nodes = graph["nodes"]
    
    conflicts = []
    
    for node in nodes:
        if len(node["edges"]["supported_by"]) > 0 and len(node["edges"]["objected_by"]) > 0:
            conflicts.append({
                "type": "objection_conflict",
                "node_id": node["id"],
                "content": node["content"][:100],
                "support_count": len(node["edges"]["supported_by"]),
                "objection_count": len(node["edges"]["objected_by"]),
                "supports": node["edges"]["supported_by"],
                "objections": node["edges"]["objected_by"],
                "severity": "MEDIUM",
                "paraconsistent_flag": True
            })
    
    return conflicts

def mark_paraconsistent_flags(graph: Dict[str, Any], inconsistencies: Dict[str, List]) -> Dict[str, Any]:
    """Mark nodes involved in paraconsistent situations."""
    nodes = graph["nodes"]
    
    # Collect all nodes that need paraconsistent flags
    flagged_nodes = set()
    
    for category in inconsistencies.values():
        for issue in category:
            if issue.get("paraconsistent_flag"):
                if "node1_id" in issue:
                    flagged_nodes.add(issue["node1_id"])
                if "node2_id" in issue:
                    flagged_nodes.add(issue["node2_id"])
                if "node_id" in issue:
                    flagged_nodes.add(issue["node_id"])
    
    # Mark the nodes
    for node in nodes:
        if node["id"] in flagged_nodes:
            if "paraconsistent_flags" not in node:
                node["paraconsistent_flags"] = []
            
            node["paraconsistent_flags"].append({
                "flagged_at": datetime.utcnow().isoformat() + "Z",
                "reason": "involved_in_supported_contradiction_or_conflict",
                "status": "ACTIVE"
            })
    
    return graph

def main():
    """Run inconsistency scan."""
    print("=== PHASE 5 — STEP 5.5: RUNNING INITIAL INCONSISTENCY SCAN ===\n")
    
    # Load graph
    print("Loading argument graph...")
    graph = load_graph()
    
    # Run detection algorithms
    print("\nScanning for inconsistencies...")
    
    print("  [1] Detecting direct contradictions...")
    direct_contradictions = detect_direct_contradictions(graph)
    print(f"      Found: {len(direct_contradictions)} direct contradictions")
    
    print("  [2] Detecting circular implications...")
    circular_implications = detect_circular_implications(graph)
    print(f"      Found: {len(circular_implications)} circular implication chains")
    
    print("  [3] Detecting supported contradictions...")
    supported_contradictions = detect_supported_contradictions(graph)
    print(f"      Found: {len(supported_contradictions)} supported contradictions")
    
    print("  [4] Detecting objection conflicts...")
    objection_conflicts = detect_objection_conflicts(graph)
    print(f"      Found: {len(objection_conflicts)} objection conflicts")
    
    # Aggregate inconsistencies
    inconsistencies = {
        "direct_contradictions": direct_contradictions,
        "circular_implications": circular_implications,
        "supported_contradictions": supported_contradictions,
        "objection_conflicts": objection_conflicts
    }
    
    total_issues = sum(len(v) for v in inconsistencies.values())
    
    print(f"\n✓ Inconsistency scan complete")
    print(f"  Total issues detected: {total_issues}")
    
    # Mark paraconsistent flags
    print("\nMarking paraconsistent flags...")
    graph = mark_paraconsistent_flags(graph, inconsistencies)
    
    flagged_count = sum(1 for n in graph["nodes"] if "paraconsistent_flags" in n)
    print(f"  Nodes flagged: {flagged_count}")
    
    # Save updated graph
    graph_file = Path("/workspace/graph/argument_graph.json")
    with open(graph_file, 'w', encoding='utf-8') as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)
    graph_hash = hashlib.sha256(graph_file.read_bytes()).hexdigest()
    
    # Save inconsistency log
    inconsistency_log = {
        "scan_timestamp": datetime.utcnow().isoformat() + "Z",
        "total_issues": total_issues,
        "summary": {
            "direct_contradictions": len(direct_contradictions),
            "circular_implications": len(circular_implications),
            "supported_contradictions": len(supported_contradictions),
            "objection_conflicts": len(objection_conflicts)
        },
        "details": inconsistencies,
        "paraconsistent_nodes": flagged_count
    }
    
    log_file = Path("/workspace/graph/inconsistency_log.json")
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(inconsistency_log, f, indent=2, ensure_ascii=False)
    log_hash = hashlib.sha256(log_file.read_bytes()).hexdigest()
    
    # Create contradiction report
    contradiction_report = []
    for contra in direct_contradictions:
        contradiction_report.append(f"• {contra['node1_type']} vs {contra['node2_type']}")
        contradiction_report.append(f"  Node 1: {contra['node1_content']}")
        contradiction_report.append(f"  Node 2: {contra['node2_content']}")
        contradiction_report.append(f"  Severity: {contra['severity']}")
        contradiction_report.append("")
    
    report_md = f"""# Inconsistency Scan Report

**Scan Date:** {datetime.utcnow().isoformat()}Z  
**Total Issues:** {total_issues}

## Summary

- **Direct Contradictions:** {len(direct_contradictions)}
- **Circular Implications:** {len(circular_implications)}
- **Supported Contradictions:** {len(supported_contradictions)}
- **Objection Conflicts:** {len(objection_conflicts)}
- **Paraconsistent Nodes Flagged:** {flagged_count}

## Direct Contradictions

{chr(10).join(contradiction_report) if contradiction_report else "None detected."}

## Paraconsistent Handling

Nodes involved in supported contradictions have been flagged for paraconsistent logic handling.
These nodes represent positions where contradictory claims both have evidentiary support.

## Recommendations

1. Review all HIGH severity inconsistencies
2. Consider paraconsistent logic frameworks for flagged nodes
3. Validate circular implication chains for soundness
"""
    
    report_file = Path("/workspace/graph/inconsistency_report.md")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report_md)
    report_hash = hashlib.sha256(report_file.read_bytes()).hexdigest()
    
    # Print results
    print(f"\n📄 OUTPUT FILES AND HASHES:")
    print(f"\n  [1] Updated Graph (with paraconsistent flags):")
    print(f"      Path: {graph_file}")
    print(f"      SHA-256: {graph_hash}")
    
    print(f"\n  [2] Inconsistency Log:")
    print(f"      Path: {log_file}")
    print(f"      SHA-256: {log_hash}")
    
    print(f"\n  [3] Inconsistency Report:")
    print(f"      Path: {report_file}")
    print(f"      SHA-256: {report_hash}")
    
    print("\n" + "="*80)
    print("STEP 5.5 COMPLETE — INCONSISTENCY SCAN FINISHED")
    print("="*80)

if __name__ == "__main__":
    main()
