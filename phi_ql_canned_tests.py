"""
PHASE 9.5 — PHI-QL: CANNED QUERY TESTS
Run 20 canned queries; verify identical hashes on repeat
"""

import json
import hashlib
from typing import List, Dict
from datetime import datetime
import sys
sys.path.append('/workspace/code')

# Import query engines
from phi_ql_why import WhyQuery
from phi_ql_counterex import CounterexQuery
from phi_ql_repair import RepairQuery
from phi_ql_trace import TraceQuery

class CannedQueryTest:
    """Test runner for canned queries"""
    
    def __init__(self):
        # Initialize knowledge base
        self.kb = self._build_knowledge_base()
        
        # Initialize query engines
        self.why_engine = WhyQuery(self.kb)
        self.counterex_engine = CounterexQuery(self.kb)
        self.repair_engine = RepairQuery(self.kb)
        self.trace_engine = TraceQuery(self.kb)
        
        # Test results
        self.test_results = []
    
    def _build_knowledge_base(self) -> Dict:
        """Build comprehensive knowledge base for testing"""
        return {
            "premises": {
                "p1": {
                    "content": "All knowledge requires justification",
                    "strength": 0.9
                },
                "p2": {
                    "content": "Justification requires evidence or a priori warrant",
                    "strength": 0.85
                },
                "p3": {
                    "content": "Truth is correspondence to reality",
                    "strength": 0.8
                }
            },
            "evidence": {
                "e1": {
                    "source": "Empirical studies",
                    "content": "Observation confirms hypothesis",
                    "relevance": 0.75
                },
                "e2": {
                    "source": "Logical analysis",
                    "content": "Deductive proof established",
                    "relevance": 0.8
                }
            },
            "claims": {
                "claim_1": {
                    "content": "Knowledge is justified true belief",
                    "type": "claim",
                    "sources": [
                        {"id": "p1", "type": "premise", "relation": "SUPPORTS"}
                    ],
                    "inferences": [
                        {"rule": "MODUS_PONENS", "inputs": ["p1", "p2"], "output": "claim_1"}
                    ],
                    "citations": [
                        {"source_id": "plato_theaetetus"}
                    ]
                }
            }
        }
    
    def define_canned_queries(self) -> List[Dict]:
        """Define 20 canned test queries"""
        return [
            # WHY queries (5)
            {"id": 1, "type": "WHY", "input": "Knowledge requires justification"},
            {"id": 2, "type": "WHY", "input": "Truth is objective"},
            {"id": 3, "type": "WHY", "input": "Logic is normative"},
            {"id": 4, "type": "WHY", "input": "Beliefs can be false"},
            {"id": 5, "type": "WHY", "input": "Reasoning requires premises"},
            
            # COUNTEREX queries (5)
            {"id": 6, "type": "COUNTEREX", "input": "All beliefs are justified"},
            {"id": 7, "type": "COUNTEREX", "input": "Every argument is valid"},
            {"id": 8, "type": "COUNTEREX", "input": "All knowledge is certain"},
            {"id": 9, "type": "COUNTEREX", "input": "Every claim has proof"},
            {"id": 10, "type": "COUNTEREX", "input": "All truths are knowable"},
            
            # REPAIR queries (5)
            {"id": 11, "type": "REPAIR", "input": "All actions are good"},
            {"id": 12, "type": "REPAIR", "input": "Every belief is true"},
            {"id": 13, "type": "REPAIR", "input": "All reasoning is valid"},
            {"id": 14, "type": "REPAIR", "input": "Every argument succeeds"},
            {"id": 15, "type": "REPAIR", "input": "All knowledge is absolute"},
            
            # TRACE queries (5)
            {"id": 16, "type": "TRACE", "input": "claim_1"},
            {"id": 17, "type": "TRACE", "input": "p1"},
            {"id": 18, "type": "TRACE", "input": "p2"},
            {"id": 19, "type": "TRACE", "input": "e1"},
            {"id": 20, "type": "TRACE", "input": "e2"}
        ]
    
    def execute_query(self, query: Dict) -> Dict:
        """Execute a single query"""
        query_type = query['type']
        query_input = query['input']
        
        if query_type == "WHY":
            result = self.why_engine.execute(query_input)
        elif query_type == "COUNTEREX":
            result = self.counterex_engine.execute(query_input)
        elif query_type == "REPAIR":
            result = self.repair_engine.execute(query_input, minimize_cost=True)
        elif query_type == "TRACE":
            result = self.trace_engine.execute(query_input)
        else:
            raise ValueError(f"Unknown query type: {query_type}")
        
        # Remove timestamp for hash stability
        result_copy = result.copy()
        if 'timestamp' in result_copy:
            del result_copy['timestamp']
        
        # Recursively remove timestamps
        self._remove_timestamps(result_copy)
        
        # Compute hash
        result_hash = hashlib.sha256(
            json.dumps(result_copy, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "query_id": query['id'],
            "query_type": query_type,
            "query_input": query_input,
            "result": result,
            "result_hash": result_hash
        }
    
    def _remove_timestamps(self, obj):
        """Recursively remove timestamps from object"""
        if isinstance(obj, dict):
            keys_to_remove = []
            for key in obj:
                if key in ['timestamp', 'created'] and isinstance(obj[key], str):
                    keys_to_remove.append(key)
                else:
                    self._remove_timestamps(obj[key])
            for key in keys_to_remove:
                del obj[key]
        elif isinstance(obj, list):
            for item in obj:
                self._remove_timestamps(item)
    
    def run_canned_tests(self, repeat_count: int = 2) -> Dict:
        """
        Run all canned queries and verify hash stability
        
        Args:
            repeat_count: Number of times to repeat queries
        """
        
        queries = self.define_canned_queries()
        
        print(f"Running {len(queries)} canned queries (repeated {repeat_count}x)...\n")
        
        hash_stability_results = []
        
        for query in queries:
            print(f"Query {query['id']}: {query['type']}({query['input'][:40]}...)")
            
            # Execute multiple times
            hashes = []
            for run in range(repeat_count):
                result = self.execute_query(query)
                hashes.append(result['result_hash'])
            
            # Check if all hashes are identical
            all_identical = len(set(hashes)) == 1
            
            stability_result = {
                "query_id": query['id'],
                "query_type": query['type'],
                "hashes": hashes,
                "stable": all_identical,
                "first_hash": hashes[0]
            }
            
            hash_stability_results.append(stability_result)
            
            status_icon = "✓" if all_identical else "✗"
            print(f"  {status_icon} Hash stable: {all_identical}")
            print(f"  Hash: {hashes[0][:16]}...")
        
        # Aggregate results
        stable_count = sum(1 for r in hash_stability_results if r['stable'])
        total_count = len(hash_stability_results)
        
        summary = {
            "total_queries": total_count,
            "stable_queries": stable_count,
            "unstable_queries": total_count - stable_count,
            "stability_rate": stable_count / total_count if total_count > 0 else 0,
            "all_stable": stable_count == total_count,
            "repeat_count": repeat_count,
            "results": hash_stability_results,
            "timestamp": datetime.now().isoformat()
        }
        
        return summary
    
    def save_results(self, summary: Dict, 
                    output_dir: str = "/workspace/phi_ql/results"):
        """Save test results"""
        
        results_path = f"{output_dir}/canned_query_tests.json"
        with open(results_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        results_hash = hashlib.sha256(
            json.dumps(summary, sort_keys=True).encode()
        ).hexdigest()
        
        return {
            "results_path": results_path,
            "results_hash": results_hash
        }


def main():
    """Run canned query tests"""
    
    print("="*60)
    print("PHI-QL CANNED QUERY TESTS")
    print("="*60)
    print()
    
    tester = CannedQueryTest()
    
    # Run tests
    summary = tester.run_canned_tests(repeat_count=2)
    
    # Save results
    save_info = tester.save_results(summary)
    
    # Print summary
    print()
    print("="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total queries: {summary['total_queries']}")
    print(f"Stable queries: {summary['stable_queries']}")
    print(f"Unstable queries: {summary['unstable_queries']}")
    print(f"Stability rate: {summary['stability_rate']:.1%}")
    print(f"All stable: {summary['all_stable']}")
    print()
    print(f"Results saved: {save_info['results_path']}")
    print(f"Results hash: {save_info['results_hash'][:16]}...")
    print()
    print("="*60)
    
    return summary


if __name__ == "__main__":
    summary = main()
