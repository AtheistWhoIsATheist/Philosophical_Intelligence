"""
PHASE 8.2 — POSITION-SYNTHESIS WORKFLOW
Generates thesis cards with premises and formal support links
"""

import json
import hashlib
from typing import List, Dict, Optional
from datetime import datetime

class ThesisCard:
    """Structured representation of a philosophical position"""
    
    def __init__(self, thesis: str, position_id: str):
        self.position_id = position_id
        self.thesis = thesis
        self.premises = []
        self.support_links = []
        self.formal_representation = None
        self.objections = []
        self.responses = []
        self.metadata = {
            "created": datetime.now().isoformat(),
            "status": "draft"
        }
    
    def add_premise(self, premise: str, premise_id: str, justification: str = ""):
        """Add supporting premise"""
        self.premises.append({
            "id": premise_id,
            "content": premise,
            "justification": justification
        })
    
    def add_support_link(self, support_type: str, source_id: str, 
                        source_span: Optional[tuple] = None):
        """Add formal support link to evidence or argument node"""
        self.support_links.append({
            "type": support_type,  # e.g., "citation", "argument_node", "formal_proof"
            "source_id": source_id,
            "source_span": source_span,
            "timestamp": datetime.now().isoformat()
        })
    
    def set_formal_representation(self, logic_type: str, formula: str):
        """Link to formal logical representation"""
        self.formal_representation = {
            "logic_type": logic_type,
            "formula": formula
        }
    
    def add_objection(self, objection: str, objection_id: str):
        """Add known objection"""
        self.objections.append({
            "id": objection_id,
            "content": objection
        })
    
    def add_response(self, objection_id: str, response: str):
        """Add response to objection"""
        self.responses.append({
            "objection_id": objection_id,
            "response": response
        })
    
    def finalize(self):
        """Mark card as finalized"""
        self.metadata['status'] = "finalized"
        self.metadata['finalized'] = datetime.now().isoformat()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "position_id": self.position_id,
            "thesis": self.thesis,
            "premises": self.premises,
            "support_links": self.support_links,
            "formal_representation": self.formal_representation,
            "objections": self.objections,
            "responses": self.responses,
            "metadata": self.metadata
        }


class PositionSynthesizer:
    """Synthesizes philosophical positions into structured thesis cards"""
    
    def __init__(self):
        self.cards = {}
        self.synthesis_count = 0
    
    def synthesize_position(self, thesis: str, evidence: Dict) -> ThesisCard:
        """
        Synthesize a position from evidence
        
        Args:
            thesis: Main thesis statement
            evidence: Dict with premises, citations, formal_logic, objections
        """
        
        position_id = f"pos_{hashlib.sha256(thesis.encode()).hexdigest()[:12]}"
        card = ThesisCard(thesis, position_id)
        
        # Add premises
        for i, premise in enumerate(evidence.get('premises', []), 1):
            premise_id = f"{position_id}_p{i}"
            if isinstance(premise, dict):
                card.add_premise(
                    premise=premise.get('content', ''),
                    premise_id=premise_id,
                    justification=premise.get('justification', '')
                )
            else:
                card.add_premise(
                    premise=premise,
                    premise_id=premise_id,
                    justification=''
                )
        
        # Add support links
        for citation in evidence.get('citations', []):
            card.add_support_link(
                support_type="citation",
                source_id=citation.get('source_id', ''),
                source_span=citation.get('span')
            )
        
        # Add formal representation if available
        formal = evidence.get('formal_logic')
        if formal:
            card.set_formal_representation(
                logic_type=formal.get('type', 'FOL'),
                formula=formal.get('formula', '')
            )
        
        # Add objections and responses
        for i, obj in enumerate(evidence.get('objections', []), 1):
            obj_id = f"{position_id}_obj{i}"
            if isinstance(obj, dict):
                card.add_objection(obj.get('content', ''), obj_id)
                # Add response if available
                if 'response' in obj:
                    card.add_response(obj_id, obj['response'])
            else:
                card.add_objection(obj, obj_id)
        
        # Link to argument graph nodes
        graph_links = evidence.get('argument_graph_nodes', [])
        for node_id in graph_links:
            card.add_support_link(
                support_type="argument_node",
                source_id=node_id
            )
        
        card.finalize()
        self.cards[position_id] = card
        self.synthesis_count += 1
        
        return card
    
    def batch_synthesize(self, positions_data: List[Dict]) -> List[ThesisCard]:
        """Synthesize multiple positions"""
        cards = []
        
        for data in positions_data:
            thesis = data.get('thesis', '')
            evidence = data.get('evidence', {})
            
            card = self.synthesize_position(thesis, evidence)
            cards.append(card)
        
        return cards
    
    def save_cards(self, output_dir: str = "/workspace/methods/position_synthesis"):
        """Save all thesis cards"""
        
        cards_data = {
            "total_cards": len(self.cards),
            "cards": [card.to_dict() for card in self.cards.values()],
            "timestamp": datetime.now().isoformat()
        }
        
        cards_path = f"{output_dir}/thesis_cards.json"
        with open(cards_path, 'w') as f:
            json.dump(cards_data, f, indent=2)
        
        cards_hash = hashlib.sha256(
            json.dumps(cards_data, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "cards_path": cards_path,
            "cards_hash": cards_hash,
            "total_cards": len(self.cards)
        }


def test_position_synthesizer():
    """Test position synthesis workflow"""
    
    # Test positions
    positions = [
        {
            "thesis": "Free will is compatible with determinism",
            "evidence": {
                "premises": [
                    {"content": "Free will requires ability to act according to one's motivations", 
                     "justification": "Compatibilist definition"},
                    {"content": "Determinism does not prevent acting on motivations",
                     "justification": "Logical independence"},
                    {"content": "Therefore compatibilism is coherent",
                     "justification": "Follows from P1, P2"}
                ],
                "citations": [
                    {"source_id": "frankfurt_1969", "span": (0, 50)},
                    {"source_id": "dennett_1984", "span": (100, 200)}
                ],
                "formal_logic": {
                    "type": "FOL",
                    "formula": "∀x (FreeWill(x) → ActsOnMotivations(x)) ∧ (Determinism → ActsOnMotivations(x))"
                },
                "objections": [
                    {"content": "This redefines free will too weakly",
                     "response": "Captures what matters for moral responsibility"},
                    {"content": "Doesn't address ultimate sourcehood",
                     "response": "Ultimate sourcehood is incoherent requirement"}
                ],
                "argument_graph_nodes": ["claim_node_5", "support_node_12"]
            }
        },
        {
            "thesis": "Mathematical platonism is true",
            "evidence": {
                "premises": [
                    "Mathematical statements have objective truth values",
                    "Mathematical objects are referred to in true statements",
                    "To be is to be the value of a bound variable"
                ],
                "citations": [
                    {"source_id": "quine_1948"},
                    {"source_id": "putnam_1975"}
                ],
                "formal_logic": {
                    "type": "FOL",
                    "formula": "∃x MathObject(x) ∧ ∀x (Refers(S, x) ∧ True(S) → Exists(x))"
                },
                "objections": [
                    "How do we have causal access to abstract objects?"
                ],
                "argument_graph_nodes": ["claim_node_8"]
            }
        }
    ]
    
    print("Initializing Position Synthesizer...\n")
    
    synthesizer = PositionSynthesizer()
    cards = synthesizer.batch_synthesize(positions)
    
    print(f"✓ Synthesized {len(cards)} thesis cards\n")
    
    for card in cards:
        print(f"Position: {card.position_id}")
        print(f"  Thesis: {card.thesis}")
        print(f"  Premises: {len(card.premises)}")
        print(f"  Support links: {len(card.support_links)}")
        print(f"  Formal: {'Yes' if card.formal_representation else 'No'}")
        print(f"  Objections: {len(card.objections)}")
        print()
    
    return synthesizer


if __name__ == "__main__":
    synthesizer = test_position_synthesizer()
    
    # Save cards
    results = synthesizer.save_cards()
    
    print("="*60)
    print("✓ Position-Synthesis Workflow deployed")
    print(f"✓ Total thesis cards: {results['total_cards']}")
    print(f"✓ Cards file: {results['cards_path']}")
    print(f"✓ Cards hash: {results['cards_hash'][:16]}...")
