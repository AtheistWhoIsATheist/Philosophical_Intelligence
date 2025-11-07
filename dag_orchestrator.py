#!/usr/bin/env python3
"""
Declarative DAG Orchestrator
Executes philosophy analysis pipelines from DAG definitions
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path
from collections import deque

class DAGOrchestrator:
    def __init__(self, dag_file):
        with open(dag_file) as f:
            self.dag = json.load(f)
        
        self.task_results = {}
        self.execution_log = []
    
    def validate_dag(self):
        """Validate DAG structure and dependencies"""
        task_ids = {task["task_id"] for task in self.dag["tasks"]}
        
        for task_id, deps in self.dag["dependencies"].items():
            if task_id not in task_ids:
                raise ValueError(f"Unknown task in dependencies: {task_id}")
            for dep in deps:
                if dep not in task_ids:
                    raise ValueError(f"Unknown dependency: {dep} for task {task_id}")
        
        # Check for cycles
        if self._has_cycle():
            raise ValueError("DAG contains cycles")
        
        return True
    
    def _has_cycle(self):
        """Detect cycles using DFS"""
        visited = set()
        rec_stack = set()
        
        def visit(node):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in self.dag["dependencies"].get(node, []):
                if neighbor not in visited:
                    if visit(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for task in self.dag["tasks"]:
            task_id = task["task_id"]
            if task_id not in visited:
                if visit(task_id):
                    return True
        return False
    
    def topological_sort(self):
        """Return tasks in dependency order"""
        in_degree = {task["task_id"]: 0 for task in self.dag["tasks"]}
        
        for deps in self.dag["dependencies"].values():
            for dep in deps:
                in_degree[dep] = in_degree.get(dep, 0)
        
        for task_id, deps in self.dag["dependencies"].items():
            in_degree[task_id] = len(deps)
        
        queue = deque([tid for tid, deg in in_degree.items() if deg == 0])
        sorted_tasks = []
        
        while queue:
            task_id = queue.popleft()
            sorted_tasks.append(task_id)
            
            # Reduce in-degree for dependents
            for dependent_id, deps in self.dag["dependencies"].items():
                if task_id in deps:
                    in_degree[dependent_id] -= 1
                    if in_degree[dependent_id] == 0:
                        queue.append(dependent_id)
        
        return sorted_tasks
    
    def execute_task(self, task_id):
        """Execute a single task (simulated)"""
        task = next(t for t in self.dag["tasks"] if t["task_id"] == task_id)
        
        start_time = datetime.now()
        
        # Simulated execution
        print(f"  ▶ Executing task: {task_id} ({task['type']})")
        
        result = {
            "task_id": task_id,
            "type": task["type"],
            "status": "success",
            "start_time": start_time.isoformat(),
            "duration_ms": 100,
            "output_hash": hashlib.sha256(f"{task_id}_{start_time}".encode()).hexdigest()
        }
        
        self.task_results[task_id] = result
        self.execution_log.append(result)
        
        print(f"    ✅ Task {task_id} complete (hash: {result['output_hash'][:12]}...)")
        
        return result
    
    def execute_dag(self):
        """Execute entire DAG in dependency order"""
        print(f"\n{'='*60}")
        print(f"DAG Orchestrator: {self.dag['name']}")
        print(f"{'='*60}\n")
        
        # Validate
        self.validate_dag()
        print("✅ DAG validation passed\n")
        
        # Get execution order
        execution_order = self.topological_sort()
        print(f"Execution order: {' → '.join(execution_order)}\n")
        
        # Execute tasks
        for task_id in execution_order:
            self.execute_task(task_id)
        
        print(f"\n{'='*60}")
        print(f"✅ DAG execution complete")
        print(f"{'='*60}\n")
        
        return self.task_results
    
    def save_execution_log(self, output_path):
        """Save execution log with hashes"""
        log = {
            "dag_id": self.dag["id"],
            "dag_version": self.dag["version"],
            "execution_timestamp": datetime.now().isoformat(),
            "global_config": self.dag.get("global_config", {}),
            "task_results": self.task_results,
            "execution_order": self.topological_sort()
        }
        
        # Compute log hash
        log_hash = hashlib.sha256(
            json.dumps(log, sort_keys=True).encode()
        ).hexdigest()
        log["execution_hash"] = log_hash
        
        with open(output_path, 'w') as f:
            json.dump(log, f, indent=2)
        
        return log_hash

# Example DAG
example_dag = {
    "id": "thesis_analysis_v1",
    "name": "Thesis Analysis Pipeline",
    "version": "1.0.0",
    "description": "End-to-end analysis of a philosophical thesis",
    "tasks": [
        {"task_id": "t1_steelman", "type": "steelman", "config": {"thesis_id": "thesis_001"}},
        {"task_id": "t2_formalize", "type": "formalize", "config": {"logic": "FOL"}},
        {"task_id": "t3_prove", "type": "prove", "config": {"solver": "Z3"}},
        {"task_id": "t4_redteam", "type": "redteam", "config": {"adversary_strength": "strong"}},
        {"task_id": "t5_evaluate", "type": "evaluate", "config": {"semantics": "grounded"}}
    ],
    "dependencies": {
        "t1_steelman": [],
        "t2_formalize": ["t1_steelman"],
        "t3_prove": ["t2_formalize"],
        "t4_redteam": ["t1_steelman"],
        "t5_evaluate": ["t3_prove", "t4_redteam"]
    },
    "global_config": {
        "seed": 42,
        "model_version": "v1.0.0",
        "corpus_version": "2025-10-12"
    }
}

if __name__ == "__main__":
    # Save example DAG
    dag_path = "/workspace/orchestrator/dags/thesis_analysis.json"
    with open(dag_path, 'w') as f:
        json.dump(example_dag, f, indent=2)
    
    # Execute DAG
    orchestrator = DAGOrchestrator(dag_path)
    orchestrator.execute_dag()
    
    # Save execution log
    log_hash = orchestrator.save_execution_log("/workspace/orchestrator/execution_log.json")
    print(f"📊 Execution log hash: {log_hash[:16]}...")
