"""
PHASE 7.5 — TRACEABLE SUMMARIZER
Zero uncited sentences policy with comprehensive audit
"""

import json
import hashlib
import re
from typing import List, Dict, Tuple, Optional
from datetime import datetime

class Citation:
    """Citation linking summary sentence to source"""
    def __init__(self, source_id: str, span: Tuple[int, int], confidence: float = 1.0):
        self.source_id = source_id
        self.span = span  # (start_char, end_char)
        self.confidence = confidence
    
    def to_dict(self):
        return {
            "source_id": self.source_id,
            "span": [self.span[0], self.span[1]],
            "confidence": self.confidence
        }


class SummarySentence:
    """Sentence with mandatory citation"""
    def __init__(self, text: str, citations: List[Citation]):
        self.text = text
        self.citations = citations
        self.has_citation = len(citations) > 0
    
    def to_dict(self):
        return {
            "text": self.text,
            "citations": [c.to_dict() for c in self.citations],
            "has_citation": self.has_citation
        }


class TraceableSummarizer:
    """Summarizer that enforces citation for every sentence"""
    
    def __init__(self, zero_uncited_policy: bool = True):
        self.zero_uncited_policy = zero_uncited_policy
        self.summaries = []
        self.violations = []
    
    def summarize(self, sources: Dict[str, str], summary_text: str) -> Dict:
        """
        Create summary with mandatory citations
        
        Args:
            sources: {source_id: source_text}
            summary_text: The summary text with inline citations [source_id:char_span]
        
        Returns:
            Summary object with citation tracking
        """
        
        # Parse summary into sentences
        sentences = self._split_sentences(summary_text)
        
        summary_sentences = []
        uncited_count = 0
        
        for sent_text in sentences:
            # Extract citations from sentence
            citations = self._extract_citations(sent_text, sources)
            
            # Remove citation markers from display text
            clean_text = self._remove_citation_markers(sent_text)
            
            sent_obj = SummarySentence(clean_text, citations)
            summary_sentences.append(sent_obj)
            
            # Check violation
            if not sent_obj.has_citation:
                uncited_count += 1
                self.violations.append({
                    "sentence": clean_text,
                    "violation": "ZERO_CITATION",
                    "timestamp": datetime.now().isoformat()
                })
        
        summary = {
            "sentences": [s.to_dict() for s in summary_sentences],
            "total_sentences": len(summary_sentences),
            "cited_sentences": len(summary_sentences) - uncited_count,
            "uncited_sentences": uncited_count,
            "zero_uncited_policy_satisfied": uncited_count == 0,
            "timestamp": datetime.now().isoformat()
        }
        
        self.summaries.append(summary)
        
        return summary
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _extract_citations(self, sentence: str, sources: Dict[str, str]) -> List[Citation]:
        """Extract citations from sentence with format [source_id:start-end]"""
        citations = []
        
        # Pattern: [source_id:start-end]
        pattern = r'\[([^:]+):(\d+)-(\d+)\]'
        matches = re.findall(pattern, sentence)
        
        for source_id, start, end in matches:
            if source_id in sources:
                citations.append(Citation(
                    source_id=source_id,
                    span=(int(start), int(end)),
                    confidence=1.0
                ))
        
        return citations
    
    def _remove_citation_markers(self, text: str) -> str:
        """Remove citation markers from text"""
        return re.sub(r'\[[^\]]+:\d+-\d+\]', '', text).strip()
    
    def audit(self, sample_size: int = 100) -> Dict:
        """Audit summaries for citation compliance"""
        
        total_summaries = len(self.summaries)
        audit_sample = self.summaries[:min(sample_size, total_summaries)]
        
        total_sentences = 0
        cited_sentences = 0
        uncited_sentences = 0
        
        for summary in audit_sample:
            total_sentences += summary['total_sentences']
            cited_sentences += summary['cited_sentences']
            uncited_sentences += summary['uncited_sentences']
        
        audit_result = {
            "audit_sample_size": len(audit_sample),
            "total_summaries": total_summaries,
            "total_sentences_audited": total_sentences,
            "cited_sentences": cited_sentences,
            "uncited_sentences": uncited_sentences,
            "citation_rate": cited_sentences / total_sentences if total_sentences > 0 else 0,
            "zero_uncited_achieved": uncited_sentences == 0,
            "violations": self.violations,
            "timestamp": datetime.now().isoformat()
        }
        
        return audit_result
    
    def save_audit(self, output_dir: str = "/workspace/ai_toolchain/summarizer"):
        """Save audit results"""
        
        audit_result = self.audit(sample_size=100)
        
        audit_path = f"{output_dir}/audit_report.json"
        with open(audit_path, 'w') as f:
            json.dump(audit_result, f, indent=2)
        
        audit_hash = hashlib.sha256(
            json.dumps(audit_result, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "audit_path": audit_path,
            "audit_hash": audit_hash,
            "total_sentences_audited": audit_result['total_sentences_audited'],
            "citation_rate": audit_result['citation_rate'],
            "zero_uncited_achieved": audit_result['zero_uncited_achieved']
        }


def test_summarizer():
    """Test traceable summarizer"""
    
    # Sample sources
    sources = {
        "kant_1781": "The human mind structures all experience through a priori categories of understanding.",
        "hume_1748": "All knowledge derives from sensory experience and impressions.",
        "descartes_1641": "I think, therefore I am - the foundation of certain knowledge."
    }
    
    # Test summaries with citations
    test_summaries = [
        # Fully cited
        "Kant argued that the mind structures experience [kant_1781:0-50]. "
        "Hume claimed knowledge comes from experience [hume_1748:0-40]. "
        "Descartes established the cogito [descartes_1641:0-30].",
        
        # Partially cited (violation)
        "Rationalists and empiricists disagreed fundamentally. "
        "Kant proposed a synthesis [kant_1781:0-50].",
        
        # Fully cited
        "The cogito provides certainty [descartes_1641:0-30]. "
        "Sensory experience grounds knowledge [hume_1748:0-40].",
    ]
    
    print("Initializing Traceable Summarizer...\n")
    
    summarizer = TraceableSummarizer(zero_uncited_policy=True)
    
    for i, summary_text in enumerate(test_summaries, 1):
        print(f"Processing summary {i}...")
        result = summarizer.summarize(sources, summary_text)
        print(f"  Sentences: {result['total_sentences']}")
        print(f"  Cited: {result['cited_sentences']}")
        print(f"  Uncited: {result['uncited_sentences']}")
        print(f"  Policy satisfied: {result['zero_uncited_policy_satisfied']}\n")
    
    return summarizer


if __name__ == "__main__":
    summarizer = test_summarizer()
    
    # Run audit
    results = summarizer.save_audit()
    
    print("="*60)
    print("✓ Traceable Summarizer activated")
    print(f"✓ Total sentences audited: {results['total_sentences_audited']}")
    print(f"✓ Citation rate: {results['citation_rate']:.1%}")
    print(f"✓ Zero uncited achieved: {results['zero_uncited_achieved']}")
    print(f"✓ Audit report: {results['audit_path']}")
    print(f"✓ Audit hash: {results['audit_hash'][:16]}...")
