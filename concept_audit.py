"""
PHASE 8.1 — CONCEPT-AUDIT WORKFLOW
Audits term definitions and measures ambiguity ratio < 0.05
"""

import json
import hashlib
from typing import List, Dict, Set, Tuple
from datetime import datetime
from collections import defaultdict

class ConceptAuditor:
    """Audits philosophical concepts for clarity and consistency"""
    
    def __init__(self, ambiguity_threshold: float = 0.05):
        self.ambiguity_threshold = ambiguity_threshold
        self.approved_terms = {}
        self.flagged_terms = {}
        self.impact_metrics = defaultdict(int)
    
    def audit_term(self, term: str, definitions: List[str], 
                   usage_contexts: List[str]) -> Dict:
        """
        Audit a single term for ambiguity and clarity
        
        Args:
            term: The term to audit
            definitions: List of candidate definitions
            usage_contexts: List of contexts where term appears
        
        Returns:
            Audit result with approval status
        """
        
        # Measure definition consistency
        def_consistency = self._measure_definition_consistency(definitions)
        
        # Measure contextual stability
        context_stability = self._measure_contextual_stability(usage_contexts)
        
        # Compute ambiguity ratio
        ambiguity_ratio = 1.0 - ((def_consistency + context_stability) / 2.0)
        
        # Determine approval status
        is_approved = ambiguity_ratio < self.ambiguity_threshold
        
        # Select canonical definition
        canonical_def = self._select_canonical_definition(definitions) if is_approved else None
        
        audit_result = {
            "term": term,
            "status": "APPROVED" if is_approved else "FLAGGED",
            "ambiguity_ratio": ambiguity_ratio,
            "threshold": self.ambiguity_threshold,
            "definition_consistency": def_consistency,
            "contextual_stability": context_stability,
            "canonical_definition": canonical_def,
            "alternative_definitions": definitions if not is_approved else [],
            "usage_count": len(usage_contexts),
            "timestamp": datetime.now().isoformat()
        }
        
        if is_approved:
            self.approved_terms[term] = audit_result
            self.impact_metrics['approved'] += 1
        else:
            self.flagged_terms[term] = audit_result
            self.impact_metrics['flagged'] += 1
        
        return audit_result
    
    def _measure_definition_consistency(self, definitions: List[str]) -> float:
        """Measure consistency across definitions (0-1)"""
        if len(definitions) <= 1:
            return 1.0
        
        # Simple heuristic: measure token overlap
        all_tokens = [set(d.lower().split()) for d in definitions]
        
        # Average pairwise Jaccard similarity
        similarities = []
        for i in range(len(all_tokens)):
            for j in range(i+1, len(all_tokens)):
                intersection = len(all_tokens[i] & all_tokens[j])
                union = len(all_tokens[i] | all_tokens[j])
                jaccard = intersection / union if union > 0 else 0
                similarities.append(jaccard)
        
        return sum(similarities) / len(similarities) if similarities else 0.0
    
    def _measure_contextual_stability(self, contexts: List[str]) -> float:
        """Measure how consistently term is used across contexts"""
        if len(contexts) <= 1:
            return 1.0
        
        # Placeholder: in real system would analyze usage patterns
        # Here we assume stability based on context similarity
        return 0.9  # High default stability
    
    def _select_canonical_definition(self, definitions: List[str]) -> str:
        """Select most canonical definition"""
        if not definitions:
            return ""
        
        # Simple heuristic: choose longest/most detailed
        return max(definitions, key=len)
    
    def batch_audit(self, terms_data: Dict[str, Dict]) -> Dict:
        """
        Audit multiple terms
        
        Args:
            terms_data: {term: {"definitions": [...], "contexts": [...]}}
        """
        results = []
        
        for term, data in terms_data.items():
            definitions = data.get('definitions', [])
            contexts = data.get('contexts', [])
            
            result = self.audit_term(term, definitions, contexts)
            results.append(result)
        
        return {
            "total_audited": len(results),
            "approved": self.impact_metrics['approved'],
            "flagged": self.impact_metrics['flagged'],
            "approval_rate": self.impact_metrics['approved'] / len(results) if results else 0,
            "results": results
        }
    
    def generate_impact_report(self) -> Dict:
        """Generate comprehensive impact report"""
        
        report = {
            "audit_summary": {
                "total_terms_audited": self.impact_metrics['approved'] + self.impact_metrics['flagged'],
                "approved_terms": self.impact_metrics['approved'],
                "flagged_terms": self.impact_metrics['flagged'],
                "approval_rate": self.impact_metrics['approved'] / (
                    self.impact_metrics['approved'] + self.impact_metrics['flagged']
                ) if (self.impact_metrics['approved'] + self.impact_metrics['flagged']) > 0 else 0,
                "ambiguity_threshold": self.ambiguity_threshold
            },
            "approved_terms_list": list(self.approved_terms.keys()),
            "flagged_terms_list": list(self.flagged_terms.keys()),
            "detailed_flagged": list(self.flagged_terms.values()),
            "recommendations": self._generate_recommendations(),
            "timestamp": datetime.now().isoformat()
        }
        
        return report
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations for flagged terms"""
        recommendations = []
        
        for term, audit in self.flagged_terms.items():
            recommendations.append(
                f"TERM '{term}': Ambiguity ratio {audit['ambiguity_ratio']:.3f} exceeds threshold "
                f"{self.ambiguity_threshold:.3f}. Recommend: (1) Unify definitions, "
                f"(2) Restrict usage contexts, or (3) Deprecate term."
            )
        
        return recommendations
    
    def save_results(self, output_dir: str = "/workspace/methods/concept_audit"):
        """Save audit results and impact report"""
        
        # Generate report
        impact_report = self.generate_impact_report()
        
        # Save report
        report_path = f"{output_dir}/impact_report.json"
        with open(report_path, 'w') as f:
            json.dump(impact_report, f, indent=2)
        
        report_hash = hashlib.sha256(
            json.dumps(impact_report, sort_keys=True).encode()
        ).hexdigest()
        
        # Save approved terms
        approved_path = f"{output_dir}/approved_terms.json"
        with open(approved_path, 'w') as f:
            json.dump({
                "terms": list(self.approved_terms.values()),
                "count": len(self.approved_terms)
            }, f, indent=2)
        
        return {
            "report_path": report_path,
            "report_hash": report_hash,
            "approved_path": approved_path,
            "total_audited": impact_report['audit_summary']['total_terms_audited'],
            "approved": impact_report['audit_summary']['approved_terms'],
            "flagged": impact_report['audit_summary']['flagged_terms'],
            "approval_rate": impact_report['audit_summary']['approval_rate']
        }


def test_concept_auditor():
    """Test concept audit workflow"""
    
    # Test data
    terms_data = {
        "knowledge": {
            "definitions": [
                "Justified true belief",
                "True belief formed through reliable process"
            ],
            "contexts": [
                "Propositional knowledge requires justification",
                "Knowledge is factive - it implies truth"
            ]
        },
        "consciousness": {
            "definitions": [
                "Subjective experience and qualia",
                "Information processing and access",
                "Higher-order representation",
                "Neural correlates of awareness"
            ],
            "contexts": [
                "Phenomenal consciousness vs access consciousness",
                "Hard problem of consciousness"
            ]
        },
        "substance": {
            "definitions": [
                "That which exists independently",
                "Fundamental bearer of properties"
            ],
            "contexts": [
                "Substance dualism vs materialism",
                "Substances as logical subjects"
            ]
        },
        "vague_term": {
            "definitions": [
                "Something indeterminate",
                "A fuzzy concept",
                "Unclear meaning",
                "Ambiguous notion",
                "Indefinite sense"
            ],
            "contexts": [
                "Used inconsistently",
                "Different meanings in different papers",
                "No clear definition"
            ]
        }
    }
    
    print("Initializing Concept Auditor...\n")
    
    auditor = ConceptAuditor(ambiguity_threshold=0.05)
    
    batch_result = auditor.batch_audit(terms_data)
    
    print(f"✓ Total audited: {batch_result['total_audited']}")
    print(f"✓ Approved: {batch_result['approved']}")
    print(f"✓ Flagged: {batch_result['flagged']}")
    print(f"✓ Approval rate: {batch_result['approval_rate']:.1%}\n")
    
    print("Individual results:")
    for result in batch_result['results']:
        status_icon = "✓" if result['status'] == "APPROVED" else "✗"
        print(f"  {status_icon} {result['term']}: {result['status']} "
              f"(ambiguity: {result['ambiguity_ratio']:.3f})")
    
    return auditor


if __name__ == "__main__":
    auditor = test_concept_auditor()
    
    # Save results
    results = auditor.save_results()
    
    print("\n" + "="*60)
    print("✓ Concept-Audit Workflow deployed")
    print(f"✓ Total audited: {results['total_audited']}")
    print(f"✓ Approved terms: {results['approved']}")
    print(f"✓ Flagged terms: {results['flagged']}")
    print(f"✓ Approval rate: {results['approval_rate']:.1%}")
    print(f"✓ Impact report: {results['report_path']}")
    print(f"✓ Report hash: {results['report_hash'][:16]}...")
    print(f"✓ Approved terms file: {results['approved_path']}")
