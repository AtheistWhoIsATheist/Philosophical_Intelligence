"""
PHASE 7.1 — HYBRID RETRIEVAL SYSTEM
BM25 + Dense Vectors + Graph-Constrained Search
"""

import json
import hashlib
import numpy as np
from typing import List, Dict, Tuple, Set
from collections import defaultdict
import math

class BM25Retriever:
    """BM25 lexical retrieval"""
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_freqs = {}
        self.idf = {}
        self.doc_len = {}
        self.avgdl = 0
        self.docs = {}
        
    def fit(self, corpus: Dict[str, str]):
        """Build BM25 index from document corpus"""
        self.docs = corpus
        doc_count = len(corpus)
        total_len = 0
        
        # Compute document frequencies
        for doc_id, text in corpus.items():
            tokens = text.lower().split()
            self.doc_len[doc_id] = len(tokens)
            total_len += len(tokens)
            
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.doc_freqs[token] = self.doc_freqs.get(token, 0) + 1
        
        self.avgdl = total_len / doc_count if doc_count > 0 else 0
        
        # Compute IDF
        for token, freq in self.doc_freqs.items():
            self.idf[token] = math.log((doc_count - freq + 0.5) / (freq + 0.5) + 1.0)
        
        return self
    
    def score(self, query: str, doc_id: str) -> float:
        """Compute BM25 score for query-document pair"""
        if doc_id not in self.docs:
            return 0.0
        
        query_tokens = query.lower().split()
        doc_tokens = self.docs[doc_id].lower().split()
        token_freqs = defaultdict(int)
        
        for token in doc_tokens:
            token_freqs[token] += 1
        
        score = 0.0
        for token in query_tokens:
            if token not in token_freqs:
                continue
            
            tf = token_freqs[token]
            idf = self.idf.get(token, 0)
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * self.doc_len[doc_id] / self.avgdl)
            
            score += idf * (numerator / denominator)
        
        return score
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Return top-k documents by BM25 score"""
        scores = [(doc_id, self.score(query, doc_id)) for doc_id in self.docs]
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class DenseVectorRetriever:
    """Dense vector retrieval using embeddings"""
    def __init__(self, embedding_dim: int = 384):
        self.embedding_dim = embedding_dim
        self.doc_vectors = {}
        self.doc_ids = []
        
    def _simple_embed(self, text: str) -> np.ndarray:
        """Simple hash-based embedding (placeholder for real embeddings)"""
        # Use deterministic hash-based pseudo-embedding
        words = text.lower().split()
        vec = np.zeros(self.embedding_dim)
        
        for i, word in enumerate(words[:self.embedding_dim]):
            hash_val = int(hashlib.sha256(word.encode()).hexdigest(), 16)
            vec[i % self.embedding_dim] += (hash_val % 1000) / 1000.0
        
        # Normalize
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        
        return vec
    
    def fit(self, corpus: Dict[str, str]):
        """Build dense vector index"""
        self.doc_ids = list(corpus.keys())
        for doc_id, text in corpus.items():
            self.doc_vectors[doc_id] = self._simple_embed(text)
        return self
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Return top-k documents by cosine similarity"""
        query_vec = self._simple_embed(query)
        
        scores = []
        for doc_id in self.doc_ids:
            doc_vec = self.doc_vectors[doc_id]
            similarity = np.dot(query_vec, doc_vec)
            scores.append((doc_id, float(similarity)))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class GraphConstrainedRetriever:
    """Graph-aware retrieval using argument structure"""
    def __init__(self, graph_path: str = "/workspace/graph/argument_graph.json"):
        with open(graph_path, 'r') as f:
            self.graph = json.load(f)
        
        self.nodes = self.graph.get('nodes', [])
        self.edges = self.graph.get('edges', [])
        
    def get_neighbors(self, node_id: str, max_depth: int = 2) -> Set[str]:
        """Get graph neighborhood up to max_depth"""
        neighbors = {node_id}
        frontier = {node_id}
        
        for _ in range(max_depth):
            new_frontier = set()
            for n in frontier:
                for edge in self.edges:
                    if edge['source'] == n:
                        new_frontier.add(edge['target'])
                    elif edge['target'] == n:
                        new_frontier.add(edge['source'])
            
            neighbors.update(new_frontier)
            frontier = new_frontier
        
        return neighbors
    
    def constrain_results(self, results: List[Tuple[str, float]], 
                         anchor_nodes: Set[str], max_depth: int = 2) -> List[Tuple[str, float]]:
        """Filter results to graph neighborhood"""
        valid_nodes = set()
        for anchor in anchor_nodes:
            valid_nodes.update(self.get_neighbors(anchor, max_depth))
        
        return [(doc_id, score) for doc_id, score in results if doc_id in valid_nodes]


class HybridRetriever:
    """Hybrid retrieval combining BM25, dense, and graph constraints"""
    def __init__(self, alpha: float = 0.5, beta: float = 0.3, gamma: float = 0.2):
        self.bm25 = BM25Retriever()
        self.dense = DenseVectorRetriever()
        self.graph = GraphConstrainedRetriever()
        
        # Weighting parameters
        self.alpha = alpha  # BM25 weight
        self.beta = beta    # Dense weight
        self.gamma = gamma  # Graph weight
        
    def fit(self, corpus: Dict[str, str]):
        """Build all indexes"""
        self.bm25.fit(corpus)
        self.dense.fit(corpus)
        return self
    
    def search(self, query: str, top_k: int = 10, 
              graph_anchors: Set[str] = None, 
              use_graph_constraint: bool = False) -> List[Tuple[str, float]]:
        """Hybrid search with optional graph constraints"""
        # Get results from each retriever
        bm25_results = dict(self.bm25.search(query, top_k=top_k*2))
        dense_results = dict(self.dense.search(query, top_k=top_k*2))
        
        # Combine scores
        all_docs = set(bm25_results.keys()) | set(dense_results.keys())
        combined_scores = []
        
        for doc_id in all_docs:
            bm25_score = bm25_results.get(doc_id, 0.0)
            dense_score = dense_results.get(doc_id, 0.0)
            
            # Normalize and combine
            combined = self.alpha * bm25_score + self.beta * dense_score
            combined_scores.append((doc_id, combined))
        
        combined_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Apply graph constraints if requested
        if use_graph_constraint and graph_anchors:
            combined_scores = self.graph.constrain_results(combined_scores, graph_anchors)
        
        return combined_scores[:top_k]


def compute_index_stats(retriever: HybridRetriever) -> Dict:
    """Compute retrieval system statistics"""
    stats = {
        "bm25_vocab_size": len(retriever.bm25.idf),
        "bm25_doc_count": len(retriever.bm25.docs),
        "bm25_avg_doc_length": retriever.bm25.avgdl,
        "dense_embedding_dim": retriever.dense.embedding_dim,
        "dense_doc_count": len(retriever.dense.doc_vectors),
        "graph_node_count": len(retriever.graph.nodes),
        "graph_edge_count": len(retriever.graph.edges),
        "weights": {
            "alpha_bm25": retriever.alpha,
            "beta_dense": retriever.beta,
            "gamma_graph": retriever.gamma
        }
    }
    return stats


if __name__ == "__main__":
    # Build corpus from existing nodes
    corpus = {}
    
    node_types = ['claim_nodes', 'counterclaim_nodes', 'objection_nodes', 'support_nodes']
    for node_type in node_types:
        path = f"/workspace/graph/nodes/{node_type}.json"
        try:
            with open(path, 'r') as f:
                nodes = json.load(f)
                for node in nodes:
                    corpus[node['id']] = node.get('text', node.get('content', ''))
        except FileNotFoundError:
            continue
    
    # Initialize and fit retriever
    print(f"Building hybrid retrieval system on {len(corpus)} documents...")
    retriever = HybridRetriever()
    retriever.fit(corpus)
    
    # Compute statistics
    stats = compute_index_stats(retriever)
    
    # Save stats
    output = {
        "system": "hybrid_retrieval",
        "timestamp": "2025-10-12T11:52:03Z",
        "statistics": stats,
        "test_queries": []
    }
    
    # Run test queries
    test_queries = [
        "What are the main arguments?",
        "Show me contradictions",
        "Find supporting evidence"
    ]
    
    for query in test_queries:
        results = retriever.search(query, top_k=5)
        output["test_queries"].append({
            "query": query,
            "top_results": [{"doc_id": doc_id, "score": float(score)} for doc_id, score in results[:3]]
        })
    
    # Save output
    output_path = "/workspace/ai_toolchain/retrieval/index_stats.json"
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    # Compute hash
    content = json.dumps(output, sort_keys=True)
    hash_val = hashlib.sha256(content.encode()).hexdigest()
    
    print(f"✓ Retrieval system built")
    print(f"✓ Vocabulary size: {stats['bm25_vocab_size']}")
    print(f"✓ Document count: {stats['bm25_doc_count']}")
    print(f"✓ Graph nodes: {stats['graph_node_count']}")
    print(f"✓ Output: {output_path}")
    print(f"✓ SHA-256: {hash_val[:16]}...")
