"""
PHASE 7.2 — TERM DISCIPLINARIAN
Enforces terminological discipline by blocking undefined terms
"""

import json
import hashlib
from typing import Dict, List, Set, Tuple
from datetime import datetime
import re

class TermDisciplinarian:
    """Validates term usage against approved glossary"""
    
    def __init__(self, glossary_path: str = "/workspace/glossary/approved_terms.json"):
        self.glossary_path = glossary_path
        self.approved_terms = set()
        self.term_definitions = {}
        self.deny_log = []
        
        # Load approved terms if exists
        try:
            with open(glossary_path, 'r') as f:
                data = json.load(f)
                for term in data.get('terms', []):
                    term_id = term.get('term', '').lower()
                    self.approved_terms.add(term_id)
                    self.term_definitions[term_id] = term.get('definition', '')
        except FileNotFoundError:
            # Bootstrap with philosophical fundamentals
            self._bootstrap_glossary()
    
    def _bootstrap_glossary(self):
        """Initialize with fundamental philosophical terms"""
        bootstrap_terms = [
            {"term": "argument", "definition": "A set of premises offered in support of a conclusion"},
            {"term": "premise", "definition": "A proposition supporting a conclusion"},
            {"term": "conclusion", "definition": "A proposition claimed to follow from premises"},
            {"term": "validity", "definition": "Property where if premises are true, conclusion must be true"},
            {"term": "soundness", "definition": "Valid argument with all true premises"},
            {"term": "fallacy", "definition": "Error in reasoning that renders argument invalid"},
            {"term": "proposition", "definition": "A statement that is either true or false"},
            {"term": "inference", "definition": "The process of deriving conclusions from premises"},
            {"term": "logic", "definition": "The study of valid inference and argument"},
            {"term": "semantics", "definition": "The study of meaning in language"},
            {"term": "syntax", "definition": "The formal structure of expressions"},
            {"term": "epistemology", "definition": "The study of knowledge and justified belief"},
            {"term": "metaphysics", "definition": "The study of fundamental nature of reality"},
            {"term": "ontology", "definition": "The study of what exists and categories of being"},
            {"term": "modal", "definition": "Relating to possibility, necessity, and contingency"},
            {"term": "counterfactual", "definition": "A conditional about what would occur if conditions were different"},
            {"term": "entailment", "definition": "Logical consequence; when one statement follows from another"},
            {"term": "contradiction", "definition": "A pair of statements that cannot both be true"},
            {"term": "tautology", "definition": "A statement that is necessarily true"},
            {"term": "consistency", "definition": "Property where no contradictions can be derived"}
        ]
        
        for term in bootstrap_terms:
            term_id = term['term'].lower()
            self.approved_terms.add(term_id)
            self.term_definitions[term_id] = term['definition']
    
    def extract_technical_terms(self, text: str) -> Set[str]:
        """Extract potential technical terms from text"""
        # Simple heuristic: capitalized words, hyphenated phrases, quoted terms
        terms = set()
        
        # Find quoted terms
        quoted = re.findall(r'"([^"]+)"', text)
        terms.update(q.lower() for q in quoted)
        
        # Find hyphenated terms
        hyphenated = re.findall(r'\b([a-z]+-[a-z]+)\b', text.lower())
        terms.update(hyphenated)
        
        # Find capitalized multi-word terms (not sentence-initial)
        # This is a simplified approach
        words = text.split()
        for i, word in enumerate(words):
            if i > 0 and word[0].isupper() and not words[i-1].endswith('.'):
                terms.add(word.lower())
        
        return terms
    
    def validate_text(self, text: str, context: str = "") -> Tuple[bool, List[str]]:
        """
        Validate that all technical terms are defined
        Returns: (is_valid, list_of_undefined_terms)
        """
        extracted_terms = self.extract_technical_terms(text)
        undefined = []
        
        for term in extracted_terms:
            if term not in self.approved_terms:
                undefined.append(term)
        
        is_valid = len(undefined) == 0
        
        if not is_valid:
            self.deny_log.append({
                "timestamp": datetime.now().isoformat(),
                "context": context,
                "text_sample": text[:200],
                "undefined_terms": undefined
            })
        
        return is_valid, undefined
    
    def add_term(self, term: str, definition: str) -> bool:
        """Add new term to approved glossary"""
        term_id = term.lower()
        
        if term_id in self.approved_terms:
            return False  # Already exists
        
        self.approved_terms.add(term_id)
        self.term_definitions[term_id] = definition
        return True
    
    def save_state(self, output_dir: str = "/workspace/ai_toolchain/disciplinarian"):
        """Save current state and deny log"""
        # Save glossary
        glossary_data = {
            "terms": [
                {"term": term, "definition": self.term_definitions.get(term, "")}
                for term in sorted(self.approved_terms)
            ],
            "count": len(self.approved_terms),
            "timestamp": datetime.now().isoformat()
        }
        
        glossary_path = f"{output_dir}/approved_glossary.json"
        with open(glossary_path, 'w') as f:
            json.dump(glossary_data, f, indent=2)
        
        glossary_hash = hashlib.sha256(
            json.dumps(glossary_data, sort_keys=True).encode()
        ).hexdigest()
        
        # Save deny log
        deny_data = {
            "total_denials": len(self.deny_log),
            "log": self.deny_log,
            "timestamp": datetime.now().isoformat()
        }
        
        deny_path = f"{output_dir}/deny_log.json"
        with open(deny_path, 'w') as f:
            json.dump(deny_data, f, indent=2)
        
        deny_hash = hashlib.sha256(
            json.dumps(deny_data, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "glossary_path": glossary_path,
            "glossary_hash": glossary_hash,
            "glossary_term_count": len(self.approved_terms),
            "deny_log_path": deny_path,
            "deny_log_hash": deny_hash,
            "total_denials": len(self.deny_log)
        }


def test_disciplinarian():
    """Run validation tests"""
    disciplinarian = TermDisciplinarian()
    
    # Test valid text
    valid_text = "An argument consists of premises and a conclusion. Valid inference preserves truth."
    is_valid, undefined = disciplinarian.validate_text(valid_text, context="test_valid")
    
    print(f"Test 1 - Valid text: {is_valid} (undefined: {undefined})")
    
    # Test with undefined terms
    invalid_text = 'The concept of "Qualia-Phenomenology" requires careful analysis of "Intentional-States".'
    is_valid, undefined = disciplinarian.validate_text(invalid_text, context="test_invalid")
    
    print(f"Test 2 - Invalid text: {is_valid} (undefined: {undefined})")
    
    # Add the undefined terms
    for term in undefined:
        disciplinarian.add_term(term, f"Definition for {term}")
    
    # Re-test
    is_valid, undefined = disciplinarian.validate_text(invalid_text, context="test_revalidate")
    print(f"Test 3 - After adding terms: {is_valid} (undefined: {undefined})")
    
    return disciplinarian


if __name__ == "__main__":
    print("Initializing Term Disciplinarian...")
    
    disc = test_disciplinarian()
    
    # Save state
    results = disc.save_state()
    
    print("\n✓ Term Disciplinarian activated")
    print(f"✓ Approved terms: {results['glossary_term_count']}")
    print(f"✓ Total denials logged: {results['total_denials']}")
    print(f"✓ Glossary: {results['glossary_path']}")
    print(f"✓ Glossary hash: {results['glossary_hash'][:16]}...")
    print(f"✓ Deny log: {results['deny_log_path']}")
    print(f"✓ Deny log hash: {results['deny_log_hash'][:16]}...")
