"""
PHASE 8.4 — THOUGHT-EXPERIMENT-LAB
Scenario matrix construction and stability analysis
"""

import json
import hashlib
from typing import List, Dict, Tuple
from datetime import datetime

class ThoughtExperiment:
    """Structured thought experiment"""
    
    def __init__(self, experiment_id: str, title: str, description: str):
        self.experiment_id = experiment_id
        self.title = title
        self.description = description
        self.scenarios = []
        self.target_intuitions = []
        self.results = {}
    
    def add_scenario(self, scenario_id: str, conditions: Dict, 
                    expected_judgment: str):
        """Add scenario variation"""
        self.scenarios.append({
            "scenario_id": scenario_id,
            "conditions": conditions,
            "expected_judgment": expected_judgment
        })
    
    def add_target_intuition(self, intuition: str):
        """Add intuition being tested"""
        self.target_intuitions.append(intuition)
    
    def run_stability_test(self) -> Dict:
        """Test stability across scenario variations"""
        
        if len(self.scenarios) < 2:
            return {"stable": True, "reason": "insufficient_variations"}
        
        # Check judgment consistency
        judgments = [s['expected_judgment'] for s in self.scenarios]
        unique_judgments = set(judgments)
        
        # Stability = consistency of judgments
        stability_score = 1.0 - (len(unique_judgments) - 1) / len(self.scenarios)
        
        is_stable = stability_score > 0.7
        
        self.results = {
            "stable": is_stable,
            "stability_score": stability_score,
            "scenario_count": len(self.scenarios),
            "unique_judgments": len(unique_judgments),
            "details": {
                "judgments": judgments,
                "variation_impact": self._analyze_variations()
            }
        }
        
        return self.results
    
    def _analyze_variations(self) -> List[Dict]:
        """Analyze how conditions affect judgments"""
        impacts = []
        
        for i in range(len(self.scenarios) - 1):
            s1 = self.scenarios[i]
            s2 = self.scenarios[i + 1]
            
            # Compare conditions
            changed_conditions = []
            for key in s1['conditions']:
                if key in s2['conditions'] and s1['conditions'][key] != s2['conditions'][key]:
                    changed_conditions.append(key)
            
            # Check if judgment changed
            judgment_changed = s1['expected_judgment'] != s2['expected_judgment']
            
            impacts.append({
                "from_scenario": s1['scenario_id'],
                "to_scenario": s2['scenario_id'],
                "changed_conditions": changed_conditions,
                "judgment_changed": judgment_changed,
                "sensitive": judgment_changed
            })
        
        return impacts
    
    def to_dict(self) -> Dict:
        """Export experiment data"""
        return {
            "experiment_id": self.experiment_id,
            "title": self.title,
            "description": self.description,
            "scenarios": self.scenarios,
            "target_intuitions": self.target_intuitions,
            "results": self.results
        }


class ThoughtExperimentLab:
    """Laboratory for designing and running thought experiments"""
    
    def __init__(self):
        self.experiments = {}
        self.scenario_matrix = []
    
    def create_experiment(self, experiment_id: str, title: str, 
                         description: str) -> ThoughtExperiment:
        """Create new thought experiment"""
        
        exp = ThoughtExperiment(experiment_id, title, description)
        self.experiments[experiment_id] = exp
        
        return exp
    
    def build_scenario_matrix(self, variables: Dict[str, List]) -> List[Dict]:
        """
        Build scenario matrix from variables
        
        Args:
            variables: {variable_name: [possible_values]}
        
        Returns:
            List of scenario combinations
        """
        
        # Generate all combinations (simplified - full version would use itertools.product)
        var_names = list(variables.keys())
        
        if not var_names:
            return []
        
        # Simple case: generate some representative combinations
        matrix = []
        
        # Base scenario
        base = {var: values[0] for var, values in variables.items()}
        matrix.append(base)
        
        # Vary each variable individually
        for var_name in var_names:
            for value in variables[var_name][1:]:  # Skip first (already in base)
                scenario = base.copy()
                scenario[var_name] = value
                matrix.append(scenario)
        
        self.scenario_matrix = matrix
        return matrix
    
    def generate_stability_report(self) -> Dict:
        """Generate stability report for all experiments"""
        
        report = {
            "total_experiments": len(self.experiments),
            "experiments": [],
            "overall_stability": 0.0,
            "timestamp": datetime.now().isoformat()
        }
        
        stability_scores = []
        
        for exp_id, exp in self.experiments.items():
            # Run stability test if not already run
            if not exp.results:
                exp.run_stability_test()
            
            exp_summary = {
                "experiment_id": exp_id,
                "title": exp.title,
                "scenarios": len(exp.scenarios),
                "stable": exp.results.get('stable', False),
                "stability_score": exp.results.get('stability_score', 0.0)
            }
            
            report['experiments'].append(exp_summary)
            stability_scores.append(exp.results.get('stability_score', 0.0))
        
        # Overall stability
        report['overall_stability'] = (
            sum(stability_scores) / len(stability_scores) 
            if stability_scores else 0.0
        )
        
        return report
    
    def save_results(self, output_dir: str = "/workspace/methods/thought_experiment"):
        """Save thought experiment results"""
        
        # Generate stability report
        stability_report = self.generate_stability_report()
        
        # Save report
        report_path = f"{output_dir}/stability_report.json"
        with open(report_path, 'w') as f:
            json.dump(stability_report, f, indent=2)
        
        report_hash = hashlib.sha256(
            json.dumps(stability_report, sort_keys=True).encode()
        ).hexdigest()
        
        # Save scenario matrix
        matrix_data = {
            "matrix_size": len(self.scenario_matrix),
            "matrix": self.scenario_matrix
        }
        
        matrix_path = f"{output_dir}/scenario_matrix.json"
        with open(matrix_path, 'w') as f:
            json.dump(matrix_data, f, indent=2)
        
        # Save all experiments
        experiments_data = {
            exp_id: exp.to_dict() 
            for exp_id, exp in self.experiments.items()
        }
        
        exp_path = f"{output_dir}/experiments.json"
        with open(exp_path, 'w') as f:
            json.dump(experiments_data, f, indent=2)
        
        return {
            "report_path": report_path,
            "report_hash": report_hash,
            "matrix_path": matrix_path,
            "experiments_path": exp_path,
            "total_experiments": len(self.experiments),
            "overall_stability": stability_report['overall_stability']
        }


def test_thought_experiment_lab():
    """Test thought experiment lab"""
    
    print("Initializing Thought-Experiment-Lab...\n")
    
    lab = ThoughtExperimentLab()
    
    # Create Trolley Problem experiment
    trolley = lab.create_experiment(
        "trolley_problem",
        "Trolley Problem Variations",
        "Testing moral intuitions about action vs. omission"
    )
    
    trolley.add_target_intuition("Killing is worse than letting die")
    trolley.add_target_intuition("Means matter morally")
    
    # Add scenarios
    trolley.add_scenario(
        "switch_case",
        conditions={"action_type": "pulling_switch", "victims": 1, "saved": 5},
        expected_judgment="permissible"
    )
    
    trolley.add_scenario(
        "footbridge_case",
        conditions={"action_type": "pushing_person", "victims": 1, "saved": 5},
        expected_judgment="impermissible"
    )
    
    trolley.add_scenario(
        "loop_case",
        conditions={"action_type": "pulling_switch", "victims": 1, "saved": 5, "mechanism": "looped_track"},
        expected_judgment="uncertain"
    )
    
    # Create Chinese Room experiment
    chinese_room = lab.create_experiment(
        "chinese_room",
        "Chinese Room Argument",
        "Testing intuitions about understanding vs. simulation"
    )
    
    chinese_room.add_target_intuition("Syntax is not sufficient for semantics")
    
    chinese_room.add_scenario(
        "original",
        conditions={"system": "person_with_rules", "behavior": "fluent_chinese"},
        expected_judgment="no_understanding"
    )
    
    chinese_room.add_scenario(
        "systems_reply",
        conditions={"system": "whole_room", "behavior": "fluent_chinese"},
        expected_judgment="no_understanding"
    )
    
    # Build scenario matrix
    variables = {
        "agent_type": ["human", "AI", "hybrid"],
        "knowledge_source": ["innate", "learned", "programmed"],
        "behavior": ["perfect", "imperfect"]
    }
    
    matrix = lab.build_scenario_matrix(variables)
    print(f"✓ Scenario matrix built: {len(matrix)} scenarios\n")
    
    # Run stability tests
    trolley_results = trolley.run_stability_test()
    chinese_results = chinese_room.run_stability_test()
    
    print(f"Trolley Problem:")
    print(f"  Scenarios: {len(trolley.scenarios)}")
    print(f"  Stable: {trolley_results['stable']}")
    print(f"  Stability score: {trolley_results['stability_score']:.2f}\n")
    
    print(f"Chinese Room:")
    print(f"  Scenarios: {len(chinese_room.scenarios)}")
    print(f"  Stable: {chinese_results['stable']}")
    print(f"  Stability score: {chinese_results['stability_score']:.2f}\n")
    
    return lab


if __name__ == "__main__":
    lab = test_thought_experiment_lab()
    
    # Save results
    results = lab.save_results()
    
    print("="*60)
    print("✓ Thought-Experiment-Lab deployed")
    print(f"✓ Total experiments: {results['total_experiments']}")
    print(f"✓ Overall stability: {results['overall_stability']:.2f}")
    print(f"✓ Stability report: {results['report_path']}")
    print(f"✓ Report hash: {results['report_hash'][:16]}...")
    print(f"✓ Scenario matrix: {results['matrix_path']}")
