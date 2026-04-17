"""
CIS Benchmark Compliance Checker for Linux
Checks critical CIS controls and generates report
"""

import subprocess
import json
from dataclasses import dataclass
from typing import List

@dataclass
class BenchmarkCheck:
    control_id: str
    description: str
    command: str
    expected: str
    severity: str

class CISBenchmarkChecker:
    def __init__(self):
        self.results = []
        self.checks = [
            BenchmarkCheck(
                control_id="1.1.1.1",
                description="Ensure mounting of cramfs filesystems is disabled",
                command="lsmod | grep cramfs",
                expected="",
                severity="HIGH"
            ),
            BenchmarkCheck(
                control_id="5.2.1",
                description="Ensure permissions on /etc/ssh/sshd_config are configured",
                command="stat -L -c '%a' /etc/ssh/sshd_config",
                expected="600",
                severity="HIGH"
            ),
            # Add more checks...
        ]
    
    def run_check(self, check: BenchmarkCheck) -> dict:
        """Execute single benchmark check"""
        try:
            result = subprocess.run(
                check.command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=5
            )
            
            output = result.stdout.strip()
            passed = (output == check.expected)
            
            return {
                'control_id': check.control_id,
                'description': check.description,
                'severity': check.severity,
                'passed': passed,
                'expected': check.expected,
                'actual': output
            }
        except Exception as e:
            return {
                'control_id': check.control_id,
                'error': str(e),
                'passed': False
            }
    
    def run_all_checks(self) -> List[dict]:
        """Execute all benchmark checks"""
        for check in self.checks:
            result = self.run_check(check)
            self.results.append(result)
        return self.results
    
    def generate_report(self):
        """Generate compliance report"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.get('passed'))
        failed = total - passed
        
        score = (passed / total) * 100 if total > 0 else 0
        
        print(f"\n{'='*60}")
        print(f"CIS Benchmark Compliance Report")
        print(f"{'='*60}")
        print(f"Total Checks: {total}")
        print(f"Passed: {passed} ({score:.1f}%)")
        print(f"Failed: {failed}")
        print(f"{'='*60}\n")
        
        print("FAILED CHECKS:")
        for result in self.results:
            if not result.get('passed'):
                print(f"\n[{result['severity']}] {result['control_id']}")
                print(f"  Description: {result['description']}")
                print(f"  Expected: {result['expected']}")
                print(f"  Actual: {result.get('actual', 'N/A')}")

if __name__ == "__main__":
    checker = CISBenchmarkChecker()
    checker.run_all_checks()
    checker.generate_report()
