#!/usr/bin/env python3
"""
Test runner script for Pharmacy Management System
Runs all tests with proper configuration
"""

import os
import sys
import subprocess
from pathlib import Path

def run_tests():
    """Run all tests"""
    backend_dir = Path("backend")
    
    if not backend_dir.exists():
        print("Backend directory not found")
        return False
    
    # Change to backend directory
    os.chdir(backend_dir)
    
    # Set test environment variables
    os.environ["TESTING"] = "true"
    os.environ["DATABASE_URL"] = "sqlite:///./test.db"
    
    try:
        # Run pytest with coverage
        cmd = [
            "python", "-m", "pytest",
            "tests/",
            "-v",
            "--cov=app",
            "--cov-report=html",
            "--cov-report=term-missing",
            "--tb=short"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        print("STDOUT:")
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"Error running tests: {e}")
        return False

def run_security_checks():
    """Run security checks"""
    backend_dir = Path("backend")
    os.chdir(backend_dir)
    
    try:
        # Install security tools if not present
        subprocess.run(["pip", "install", "bandit", "safety"], check=True)
        
        # Run bandit security check
        print("Running bandit security check...")
        bandit_result = subprocess.run([
            "bandit", "-r", "app/", "-f", "json"
        ], capture_output=True, text=True)
        
        print("Bandit output:")
        print(bandit_result.stdout)
        
        # Run safety check
        print("Running safety check...")
        safety_result = subprocess.run([
            "safety", "check", "--json"
        ], capture_output=True, text=True)
        
        print("Safety output:")
        print(safety_result.stdout)
        
        return bandit_result.returncode == 0 and safety_result.returncode == 0
        
    except Exception as e:
        print(f"Error running security checks: {e}")
        return False

def main():
    """Main test runner"""
    print("Starting test suite...")
    
    # Run unit tests
    print("\n" + "="*50)
    print("RUNNING UNIT TESTS")
    print("="*50)
    test_success = run_tests()
    
    # Run security checks
    print("\n" + "="*50)
    print("RUNNING SECURITY CHECKS")
    print("="*50)
    security_success = run_security_checks()
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    print(f"Unit Tests: {'PASSED' if test_success else 'FAILED'}")
    print(f"Security Checks: {'PASSED' if security_success else 'FAILED'}")
    
    if test_success and security_success:
        print("\n✅ All tests passed!")
        return 0
    else:
        print("\n❌ Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
