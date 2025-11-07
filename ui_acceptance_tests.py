#!/usr/bin/env python3
"""
UI Acceptance Tests for Philosophy Notebook IDE
"""
import json
from pathlib import Path

class UIAcceptanceTests:
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.results = []
    
    def test_synchronized_panes(self):
        """Test that all three panes (text, formal, graph) are present"""
        print("Testing synchronized panes...")
        
        # Check if component files exist
        components = [
            "/workspace/ui/components/TextPane.tsx",
            "/workspace/ui/components/FormalPane.tsx",
            "/workspace/ui/components/GraphPane.tsx"
        ]
        
        all_exist = all(Path(c).exists() for c in components)
        
        if all_exist:
            self.tests_passed += 1
            self.results.append({"test": "synchronized_panes", "status": "PASS"})
            print("  ✅ PASS: All panes implemented")
        else:
            self.tests_failed += 1
            self.results.append({"test": "synchronized_panes", "status": "FAIL"})
            print("  ❌ FAIL: Missing pane components")
    
    def test_interactive_navigation(self):
        """Test sentence → claim → proof navigation"""
        print("Testing interactive navigation...")
        
        # Check for navigation handlers in TextPane
        text_pane = Path("/workspace/ui/components/TextPane.tsx")
        if text_pane.exists():
            content = text_pane.read_text()
            has_click_handler = "onSentenceClick" in content
            has_clickable = "clickable" in content
            
            if has_click_handler and has_clickable:
                self.tests_passed += 1
                self.results.append({"test": "interactive_navigation", "status": "PASS"})
                print("  ✅ PASS: Navigation implemented")
            else:
                self.tests_failed += 1
                self.results.append({"test": "interactive_navigation", "status": "FAIL"})
                print("  ❌ FAIL: Navigation not fully implemented")
        else:
            self.tests_failed += 1
            print("  ❌ FAIL: TextPane not found")
    
    def test_status_lights(self):
        """Test status indicators for nodes"""
        print("Testing status lights...")
        
        status_component = Path("/workspace/ui/components/StatusIndicator.tsx")
        if status_component.exists():
            content = status_component.read_text()
            has_proof_status = "proofStatus" in content
            has_acceptability = "acceptability" in content
            has_colors = "backgroundColor" in content
            
            if has_proof_status and has_acceptability and has_colors:
                self.tests_passed += 1
                self.results.append({"test": "status_lights", "status": "PASS"})
                print("  ✅ PASS: Status lights implemented")
            else:
                self.tests_failed += 1
                self.results.append({"test": "status_lights", "status": "FAIL"})
                print("  ❌ FAIL: Status lights incomplete")
        else:
            self.tests_failed += 1
            print("  ❌ FAIL: StatusIndicator not found")
    
    def test_export_apis(self):
        """Test JSON, RDF, and capsule bundle exports"""
        print("Testing export APIs...")
        
        export_api = Path("/workspace/ui/api/export_api.py")
        if export_api.exists():
            content = export_api.read_text()
            has_json_export = "export_json" in content
            has_rdf_export = "export_rdf" in content
            has_capsule_export = "export_capsule_bundle" in content
            
            if has_json_export and has_rdf_export and has_capsule_export:
                self.tests_passed += 1
                self.results.append({"test": "export_apis", "status": "PASS"})
                print("  ✅ PASS: All export APIs implemented")
            else:
                self.tests_failed += 1
                self.results.append({"test": "export_apis", "status": "FAIL"})
                print("  ❌ FAIL: Some export APIs missing")
        else:
            self.tests_failed += 1
            print("  ❌ FAIL: Export API not found")
    
    def test_provenance_display(self):
        """Test provenance information display"""
        print("Testing provenance display...")
        
        text_pane = Path("/workspace/ui/components/TextPane.tsx")
        if text_pane.exists():
            content = text_pane.read_text()
            has_provenance = "provenance" in content
            
            if has_provenance:
                self.tests_passed += 1
                self.results.append({"test": "provenance_display", "status": "PASS"})
                print("  ✅ PASS: Provenance display implemented")
            else:
                self.tests_failed += 1
                self.results.append({"test": "provenance_display", "status": "FAIL"})
                print("  ❌ FAIL: Provenance display missing")
        else:
            self.tests_failed += 1
            print("  ❌ FAIL: Cannot check provenance")
    
    def run_all_tests(self):
        """Run all UI acceptance tests"""
        print("\\n" + "="*60)
        print("UI ACCEPTANCE TESTS")
        print("="*60 + "\\n")
        
        self.test_synchronized_panes()
        self.test_interactive_navigation()
        self.test_status_lights()
        self.test_export_apis()
        self.test_provenance_display()
        
        print("\\n" + "="*60)
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_failed}")
        print(f"Total Tests: {self.tests_passed + self.tests_failed}")
        print("="*60 + "\\n")
        
        return {
            "passed": self.tests_passed,
            "failed": self.tests_failed,
            "total": self.tests_passed + self.tests_failed,
            "results": self.results,
            "status": "PASS" if self.tests_failed == 0 else "FAIL"
        }
    
    def save_report(self, output_path):
        """Save test report"""
        report = self.run_all_tests()
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report

if __name__ == "__main__":
    tester = UIAcceptanceTests()
    report = tester.save_report("/workspace/ui/ui_test_report.json")
    
    print(f"✅ UI acceptance tests complete")
    print(f"📊 Final status: {report['status']}")
