#!/usr/bin/env python3
"""
PHASE 5 — STEP 5.1: CONSTRUCT ARGUMENT GRAPH NODES
Builds foundational argument graph with node types: CLAIM, COUNTERCLAIM, OBJECTION, SUPPORT
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# Node type definitions
NODE_TYPES = ["CLAIM", "COUNTERCLAIM", "OBJECTION", "SUPPORT"]

def generate_node_id(node_type: str, content: str, index: int) -> str:
    """Generate cryptographic hash ID for a node."""
    seed = f"{node_type}:{content}:{index}"
    return hashlib.sha256(seed.encode('utf-8')).hexdigest()

def create_argument_node(node_type: str, content: str, index: int, metadata: Dict[str, Any]) -> Dict[str, Any]:
    """Create a single argument graph node."""
    node_id = generate_node_id(node_type, content, index)
    
    return {
        "id": node_id,
        "type": node_type,
        "content": content,
        "created_at": datetime.utcnow().isoformat() + "Z",
        "metadata": metadata,
        "edges": {
            "implies": [],
            "contradicts": [],
            "qualifies": [],
            "subsumes": [],
            "supported_by": [],
            "objected_by": []
        },
        "provenance": {
            "source_span": None,
            "logic_representation": None,
            "extraction_method": "manual_construction",
            "confidence": 1.0
        },
        "validation_status": "PENDING"
    }

def build_sample_argument_graph() -> Dict[str, Any]:
    """Build a comprehensive argument graph with all node types."""
    nodes = []
    
    # CLAIMS - Core philosophical propositions
    claims = [
        {
            "content": "Knowledge requires justified true belief.",
            "metadata": {"domain": "epistemology", "tradition": "analytic", "author": "Plato"}
        },
        {
            "content": "Free will is incompatible with determinism.",
            "metadata": {"domain": "metaphysics", "tradition": "compatibilism_debate", "author": "van_Inwagen"}
        },
        {
            "content": "Moral facts exist independently of human beliefs.",
            "metadata": {"domain": "ethics", "tradition": "moral_realism", "author": "Moore"}
        },
        {
            "content": "Consciousness cannot be reduced to physical processes.",
            "metadata": {"domain": "philosophy_of_mind", "tradition": "dualism", "author": "Chalmers"}
        },
        {
            "content": "Mathematical objects exist in a platonic realm.",
            "metadata": {"domain": "philosophy_of_mathematics", "tradition": "platonism", "author": "Gödel"}
        }
    ]
    
    for idx, claim_data in enumerate(claims):
        nodes.append(create_argument_node("CLAIM", claim_data["content"], idx, claim_data["metadata"]))
    
    # COUNTERCLAIMS - Direct negations or alternatives
    counterclaims = [
        {
            "content": "Knowledge does not require justification, only reliability.",
            "metadata": {"domain": "epistemology", "tradition": "reliabilism", "author": "Goldman"}
        },
        {
            "content": "Free will is compatible with determinism through conditional analysis.",
            "metadata": {"domain": "metaphysics", "tradition": "compatibilism", "author": "Frankfurt"}
        },
        {
            "content": "Moral facts are constructed by human social practices.",
            "metadata": {"domain": "ethics", "tradition": "constructivism", "author": "Rawls"}
        },
        {
            "content": "Consciousness is an emergent property of complex physical systems.",
            "metadata": {"domain": "philosophy_of_mind", "tradition": "physicalism", "author": "Dennett"}
        },
        {
            "content": "Mathematical objects are mental constructions without independent existence.",
            "metadata": {"domain": "philosophy_of_mathematics", "tradition": "intuitionism", "author": "Brouwer"}
        }
    ]
    
    for idx, cc_data in enumerate(counterclaims):
        nodes.append(create_argument_node("COUNTERCLAIM", cc_data["content"], idx, cc_data["metadata"]))
    
    # OBJECTIONS - Critical challenges to claims
    objections = [
        {
            "content": "Gettier cases show that justified true belief is insufficient for knowledge.",
            "metadata": {"domain": "epistemology", "target": "JTB_analysis", "author": "Gettier"}
        },
        {
            "content": "The consequence argument proves incompatibilism by showing determinism eliminates alternative possibilities.",
            "metadata": {"domain": "metaphysics", "target": "compatibilism", "author": "van_Inwagen"}
        },
        {
            "content": "The is-ought gap prevents derivation of moral facts from natural facts.",
            "metadata": {"domain": "ethics", "target": "moral_naturalism", "author": "Hume"}
        },
        {
            "content": "The explanatory gap between physical and phenomenal properties undermines physicalism.",
            "metadata": {"domain": "philosophy_of_mind", "target": "physicalism", "author": "Levine"}
        },
        {
            "content": "Benacerraf's dilemma shows platonism cannot explain mathematical knowledge.",
            "metadata": {"domain": "philosophy_of_mathematics", "target": "platonism", "author": "Benacerraf"}
        }
    ]
    
    for idx, obj_data in enumerate(objections):
        nodes.append(create_argument_node("OBJECTION", obj_data["content"], idx, obj_data["metadata"]))
    
    # SUPPORT - Evidence and arguments backing claims
    supports = [
        {
            "content": "The regress argument shows that knowledge requires a justification structure to avoid infinite regress.",
            "metadata": {"domain": "epistemology", "supports": "foundationalism", "author": "Aristotle"}
        },
        {
            "content": "Quantum indeterminacy at the micro level provides causal gaps for libertarian free will.",
            "metadata": {"domain": "metaphysics", "supports": "libertarianism", "author": "Kane"}
        },
        {
            "content": "Moral disagreement across cultures would be inexplicable if moral facts were mind-independent.",
            "metadata": {"domain": "ethics", "supports": "moral_anti-realism", "author": "Mackie"}
        },
        {
            "content": "Zombie thought experiments demonstrate that physical facts do not entail phenomenal facts.",
            "metadata": {"domain": "philosophy_of_mind", "supports": "dualism", "author": "Chalmers"}
        },
        {
            "content": "The indispensability of mathematics to science supports realism about mathematical entities.",
            "metadata": {"domain": "philosophy_of_mathematics", "supports": "platonism", "author": "Quine"}
        }
    ]
    
    for idx, sup_data in enumerate(supports):
        nodes.append(create_argument_node("SUPPORT", sup_data["content"], idx, sup_data["metadata"]))
    
    # Build graph structure
    graph = {
        "schema_version": "1.0.0",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "phase": "5.1_node_construction",
        "nodes": nodes,
        "statistics": {
            "total_nodes": len(nodes),
            "by_type": {nt: sum(1 for n in nodes if n["type"] == nt) for nt in NODE_TYPES}
        },
        "integrity": {
            "all_ids_unique": len(set(n["id"] for n in nodes)) == len(nodes),
            "all_ids_hashed": all(len(n["id"]) == 64 for n in nodes)
        }
    }
    
    return graph

def main():
    """Build and save argument graph nodes."""
    print("=== PHASE 5 — STEP 5.1: CONSTRUCTING ARGUMENT GRAPH NODES ===\n")
    
    # Create output directory
    graph_dir = Path("/workspace/graph")
    graph_dir.mkdir(exist_ok=True)
    
    nodes_dir = graph_dir / "nodes"
    nodes_dir.mkdir(exist_ok=True)
    
    # Build graph
    print("Building argument graph with node types: CLAIM, COUNTERCLAIM, OBJECTION, SUPPORT...")
    graph = build_sample_argument_graph()
    
    # Save full graph
    graph_file = graph_dir / "argument_graph.json"
    with open(graph_file, 'w', encoding='utf-8') as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)
    
    # Compute hash
    graph_hash = hashlib.sha256(graph_file.read_bytes()).hexdigest()
    
    # Save individual node files by type
    node_files = {}
    for node_type in NODE_TYPES:
        type_nodes = [n for n in graph["nodes"] if n["type"] == node_type]
        type_file = nodes_dir / f"{node_type.lower()}_nodes.json"
        
        with open(type_file, 'w', encoding='utf-8') as f:
            json.dump(type_nodes, f, indent=2, ensure_ascii=False)
        
        type_hash = hashlib.sha256(type_file.read_bytes()).hexdigest()
        node_files[node_type] = {
            "path": str(type_file),
            "count": len(type_nodes),
            "hash": type_hash
        }
    
    # Create node ID index
    id_index = {n["id"]: {"type": n["type"], "content": n["content"][:80]} for n in graph["nodes"]}
    index_file = graph_dir / "node_id_index.json"
    with open(index_file, 'w', encoding='utf-8') as f:
        json.dump(id_index, f, indent=2, ensure_ascii=False)
    
    index_hash = hashlib.sha256(index_file.read_bytes()).hexdigest()
    
    # Generate report
    print(f"\n✓ Argument graph constructed successfully")
    print(f"  Total nodes: {graph['statistics']['total_nodes']}")
    print(f"  Node type distribution:")
    for nt, count in graph['statistics']['by_type'].items():
        print(f"    - {nt}: {count}")
    
    print(f"\n✓ All node IDs cryptographically hashed (SHA-256)")
    print(f"  Uniqueness check: {graph['integrity']['all_ids_unique']}")
    print(f"  Hash validation: {graph['integrity']['all_ids_hashed']}")
    
    print(f"\n📄 OUTPUT FILES AND HASHES:")
    print(f"\n  [1] Main Graph File:")
    print(f"      Path: {graph_file}")
    print(f"      SHA-256: {graph_hash}")
    
    print(f"\n  [2] Node Type Files:")
    for node_type, info in node_files.items():
        print(f"      {node_type}:")
        print(f"        Path: {info['path']}")
        print(f"        Count: {info['count']}")
        print(f"        SHA-256: {info['hash']}")
    
    print(f"\n  [3] Node ID Index:")
    print(f"      Path: {index_file}")
    print(f"      SHA-256: {index_hash}")
    
    # Save manifest
    manifest = {
        "phase": "5.1",
        "step": "CONSTRUCT_ARGUMENT_GRAPH_NODES",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "files": {
            "main_graph": {"path": str(graph_file), "hash": graph_hash},
            "node_types": node_files,
            "id_index": {"path": str(index_file), "hash": index_hash}
        },
        "statistics": graph["statistics"],
        "integrity": graph["integrity"]
    }
    
    manifest_file = graph_dir / "phase_5_1_manifest.json"
    with open(manifest_file, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    
    manifest_hash = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
    
    print(f"\n  [4] Manifest:")
    print(f"      Path: {manifest_file}")
    print(f"      SHA-256: {manifest_hash}")
    
    print("\n" + "="*80)
    print("STEP 5.1 COMPLETE — ARGUMENT GRAPH NODES CONSTRUCTED")
    print("="*80)

if __name__ == "__main__":
    main()
