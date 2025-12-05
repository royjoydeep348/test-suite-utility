#!/usr/bin/env python
"""
Comprehensive test runner with report generation
Executes all API tests and generates HTML reports
"""

import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime


def run_tests():
    """Run all tests with pytest and generate reports"""
    
    print("=" * 80)
    print("EA API Test Suite - Comprehensive Testing")
    print("=" * 80)
    print(f"Test execution started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Run tests with HTML report
    test_command = [
        sys.executable, "-m", "pytest",
        "test_api_authentication.py",
        "test_api_products.py",
        "test_api_components.py",
        "-v",
        "--html=test_report.html",
        "--self-contained-html",
        "--cov=.",
        "--cov-report=html",
        "--tb=short"
    ]
    
    print("Running test command:")
    print(" ".join(test_command))
    print()
    
    result = subprocess.run(test_command)
    
    print()
    print("=" * 80)
    print(f"Test execution completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    print()
    print("Generated Reports:")
    print("  - test_report.html (Interactive HTML test report)")
    print("  - htmlcov/index.html (Coverage report)")
    print()
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(run_tests())
