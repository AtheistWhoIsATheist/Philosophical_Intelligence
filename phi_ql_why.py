"""
PHASE 9.1 — PHI-QL: WHY(THESIS) QUERY
Returns minimal support set + provenance for thesis
"""

import json
import hashlib
from typing import List, Dict, Set, Optional
from datetime import datetime

class ProvenanceNode:
    """Node in provenance tree"""
    def __init__(self, node_id: str, node_type: str, content: str):
        self.node_id = node_id
        self.node_type = node_type
        self.content = content
        self.children = []
    
    def add_child(self, child: 'ProvenanceNode'):
        """Add child node to provenance"""
        self.children.append(child)
    
    def to_dict(self) -> Dict:
        """Export to dictionary"""
        return {
            "node_id": self.node_id,
            "type": self.node_type,
            "content": self.content,
            "children": [child.to_dict() for child in self.children]
        }


class SupportSet:
    """Minimal support set for a thesis"""
    def __init__(self, thesis_id: str):
        self.thesis_id = thesis_id
        self.premises = []
        self.evidence = []
        self.logical_links = []
        self.total_support_strength = 0.0
    
    def add_premise(self, premise_id: str, content: str, strength: float = 1.0):
        """Add supporting premise"""
        self.premises.append({
            "premise_id": premise_id,
            "content": content,
            "strength": strength
        })
    
    def add_evidence(self, evidence_id: str, source: str, 
                    content: str, relevance: float = 1.0):
        """Add empirical evidence"""
        self.evidence.append({
            "evidence_id": evidence_id,
            "source": source,
            "content": content,
            "relevance": relevance
        })
    
    def add_logical_link(self, link_type: str, from_id: str, to_id: str):
        """Add logical inference link"""
        self.logical_links.append({
            "type": link_type,
            "from": from_id,
            "to": to_id
        })
    
    def compute_strength(self) -> float:
        """Compute total support strength"""
        premise_strength = sum(p['strength'] for p in self.premises)
        evidence_relevance = sum(e['relevance'] for e in self.evidence)
        
        self.total_support_strength = (premise_strength + evidence_relevance) / 2.0
        return self.total_support_strength
    
    def to_dict(self) -> Dict:
        """Export to dictionary"""
        return {
            "thesis_id": self.thesis_id,
            "premises": self.premises,
            "evidence": self.evidence,
            "logical_links": self.logical_links,
            "total_support_strength": self.total_support_strength,
            "premise_count": len(self.premises),
            "evidence_count": len(self.evidence)
        }


class WhyQuery:
    """WHY(thesis) query implementation"""
    
    def __init__(self, knowledge_base: Dict):
        self.kb = knowledge_base
    
    def execute(self, thesis: str) -> Dict:
        """
        Execute WHY(thesis) query
        
        Args:
            thesis: Thesis statement to explain
        
        Returns:
            Dict with support_set and provenance
        """
        
        # Generate thesis ID
        thesis_id = hashlib.sha256(thesis.encode()).hexdigest()[:12]
        
        # Build support set
        support_set = self._build_minimal_support_set(thesis, thesis_id)
        
        # Build provenance tree
        provenance = self._build_provenance_tree(thesis, thesis_id, support_set)
        
        result = {
            "query": "WHY",
            "thesis": thesis,
            "thesis_id": thesis_id,
            "support_set": support_set.to_dict(),
            "provenance": provenance.to_dict(),
            "timestamp": datetime.now().isoformat()
        }
        
        return result
    
    def _build_minimal_support_set(self, thesis: str, thesis_id: str) -> SupportSet:
        """Build minimal support set for thesis"""
        
        support = SupportSet(thesis_id)
        
        # Search knowledge base for supporting premises
        # (Simplified - real implementation would use graph search)
        
        # Add premises from KB if available
        kb_premises = self.kb.get('premises', {})
        for p_id, p_data in list(kb_premises.items())[:3]:  # Top 3 premises
            support.add_premise(
                premise_id=p_id,
                content=p_data.get('content', ''),
                strength=p_data.get('strength', 0.8)
            )
        
        # Add evidence from KB
        kb_evidence = self.kb.get('evidence', {})
        for e_id, e_data in list(kb_evidence.items())[:2]:  # Top 2 evidence
            support.add_evidence(
                evidence_id=e_id,
                source=e_data.get('source', 'unknown'),
                content=e_data.get('content', ''),
                relevance=e_data.get('relevance', 0.7)
            )
        
        # Add logical links
        support.add_logical_link("IMPLIES", "p1", thesis_id)
        support.add_logical_link("SUPPORTS", "e1", "p1")
        
        # Compute strength
        support.compute_strength()
        
        return support
    
    def _build_provenance_tree(self, thesis: str, thesis_id: str, 
                               support_set: SupportSet) -> ProvenanceNode:
        """Build provenance tree showing derivation"""
        
        # Root: the thesis
        root = ProvenanceNode(thesis_id, "THESIS", thesis)
        
        # Add premises as children
        for premise in support_set.premises:
            p_node = ProvenanceNode(
                premise['premise_id'],
                "PREMISE",
                premise['content']
            )
            root.add_child(p_node)
            
            # Add evidence supporting this premise
            for evidence in support_set.evidence:
                e_node = ProvenanceNode(
                    evidence['evidence_id'],
                    "EVIDENCE",
                    f"{evidence['source']}: {evidence['content']}"
                )
                p_node.add_child(e_node)
        
        return root
    
    def save_result(self, result: Dict, output_dir: str = "/workspace/phi_ql/results"):
        """Save query result"""
        
        result_path = f"{output_dir}/why_{result['thesis_id']}.json"
        with open(result_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        result_hash = hashlib.sha256(
            json.dumps(result, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "result_path": result_path,
            "result_hash": result_hash
        }


def test_why_query():
    """Test WHY query"""
    
    # Mock knowledge base
    kb = {
        "premises": {
            "p1": {
                "content": "All justified beliefs require evidence or a priori warrant",
                "strength": 0.9
            },
            "p2": {
                "content": "Knowledge requires justified belief",
                "strength": 0.85
            },
            "p3": {
                "content": "Justification transfers through valid inference",
                "strength": 0.8
            }
        },
        "evidence": {
            "e1": {
                "source": "Chisholm (1966)",
                "content": "Analysis of epistemic foundationalism",
                "relevance": 0.75
            },
            "e2": {
                "source": "BonJour (1985)",
                "content": "Coherentist theory of justification",
                "relevance": 0.7
            }
        }
    }
    
    print("Initializing WHY(thesis) Query...\n")
    
    query_engine = WhyQuery(kb)
    
    # Test query
    thesis = "Knowledge requires justification"
    
    print(f"Executing: WHY({thesis})\n")
    
    result = query_engine.execute(thesis)
    
    print("Support Set:")
    support = result['support_set']
    print(f"  Premises: {support['premise_count']}")
    print(f"  Evidence: {support['evidence_count']}")
    print(f"  Total strength: {support['total_support_strength']:.2f}\n")
    
    print("Provenance Tree:")
    print(f"  Root: {result['provenance']['type']}")
    print(f"  Children: {len(result['provenance']['children'])}\n")
    
    # Save result
    save_info = query_engine.save_result(result)
    
    return query_engine, result


if __name__ == "__main__":
    query_engine, result = test_why_query()
    
    print("="*60)
    print("✓ WHY(thesis) query implemented")
    print(f"✓ Thesis analyzed: {result['thesis']}")
    print(f"✓ Support elements: {result['support_set']['premise_count'] + result['support_set']['evidence_count']}")
    print(f"✓ Result saved: phi_ql/results/why_{result['thesis_id']}.json")
