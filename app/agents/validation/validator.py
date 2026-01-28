"""Validation utilities for running pytest and linting."""
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def create_temp_project(code_files: Dict[str, str]) -> str:
    """Create a temporary directory with the generated code files.
    
    Args:
        code_files: Dictionary mapping file paths to content
        
    Returns:
        Path to the temporary directory
    """
    temp_dir = tempfile.mkdtemp(prefix="codegen_validation_")
    
    for file_path, content in code_files.items():
        full_path = Path(temp_dir) / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding='utf-8')
    
    return temp_dir


def run_pytest(project_dir: str) -> Tuple[bool, Dict[str, Any]]:
    """Run pytest on the project and return results.
    
    Args:
        project_dir: Path to the project directory
        
    Returns:
        Tuple of (success: bool, results: dict)
    """
    try:
        # Run pytest with JSON report
        result = subprocess.run(
            ["pytest", project_dir, "-v", "--tb=short", "--json-report", "--json-report-file=pytest-report.json"],
            capture_output=True,
            text=True,
            cwd=project_dir,
            timeout=300  # 5 minute timeout
        )
        
        # Try to read JSON report if it exists
        report_path = Path(project_dir) / "pytest-report.json"
        report_data = {}
        if report_path.exists():
            try:
                report_data = json.loads(report_path.read_text())
            except json.JSONDecodeError:
                pass
        
        # Parse test results
        passed = result.returncode == 0
        tests_passed = report_data.get("summary", {}).get("passed", 0)
        tests_failed = report_data.get("summary", {}).get("failed", 0)
        tests_total = tests_passed + tests_failed
        
        # Extract failure details
        failures = []
        if "tests" in report_data:
            for test in report_data["tests"]:
                if test.get("outcome") == "failed":
                    failures.append({
                        "nodeid": test.get("nodeid", ""),
                        "message": test.get("call", {}).get("longrepr", ""),
                        "file": test.get("nodeid", "").split("::")[0] if "::" in test.get("nodeid", "") else "",
                    })
        
        return passed, {
            "success": passed,
            "tests_total": tests_total,
            "tests_passed": tests_passed,
            "tests_failed": tests_failed,
            "failures": failures,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return False, {
            "success": False,
            "error": "Pytest execution timed out after 5 minutes",
            "tests_total": 0,
            "tests_passed": 0,
            "tests_failed": 0,
            "failures": [],
        }
    except Exception as e:
        return False, {
            "success": False,
            "error": str(e),
            "tests_total": 0,
            "tests_passed": 0,
            "tests_failed": 0,
            "failures": [],
        }


def run_ruff_check(project_dir: str) -> Tuple[bool, Dict[str, Any]]:
    """Run ruff check (linting) on the project.
    
    Args:
        project_dir: Path to the project directory
        
    Returns:
        Tuple of (success: bool, results: dict)
    """
    try:
        result = subprocess.run(
            ["ruff", "check", project_dir],
            capture_output=True,
            text=True,
            cwd=project_dir,
            timeout=60
        )
        
        # Parse ruff output
        passed = result.returncode == 0
        issues = []
        
        if result.stdout:
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    issues.append(line)
        
        return passed, {
            "success": passed,
            "issues": issues,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except FileNotFoundError:
        # Ruff not installed, skip linting
        return True, {
            "success": True,
            "skipped": True,
            "message": "ruff not installed, skipping linting",
            "issues": [],
        }
    except subprocess.TimeoutExpired:
        return False, {
            "success": False,
            "error": "Ruff execution timed out",
            "issues": [],
        }
    except Exception as e:
        return False, {
            "success": False,
            "error": str(e),
            "issues": [],
        }


def run_ruff_format_check(project_dir: str) -> Tuple[bool, Dict[str, Any]]:
    """Run ruff format check on the project.
    
    Args:
        project_dir: Path to the project directory
        
    Returns:
        Tuple of (success: bool, results: dict)
    """
    try:
        result = subprocess.run(
            ["ruff", "format", "--check", project_dir],
            capture_output=True,
            text=True,
            cwd=project_dir,
            timeout=60
        )
        
        passed = result.returncode == 0
        
        return passed, {
            "success": passed,
            "needs_formatting": not passed,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except FileNotFoundError:
        # Ruff not installed, skip formatting check
        return True, {
            "success": True,
            "skipped": True,
            "message": "ruff not installed, skipping format check",
        }
    except subprocess.TimeoutExpired:
        return False, {
            "success": False,
            "error": "Ruff format check timed out",
        }
    except Exception as e:
        return False, {
            "success": False,
            "error": str(e),
        }


def validate_code(code_files: Dict[str, str]) -> Dict[str, Any]:
    """Run full validation pipeline on generated code.
    
    Args:
        code_files: Dictionary mapping file paths to content
        
    Returns:
        Validation report dictionary
    """
    temp_dir = None
    try:
        # Create temporary project
        temp_dir = create_temp_project(code_files)
        
        # Run validations
        pytest_passed, pytest_results = run_pytest(temp_dir)
        ruff_passed, ruff_results = run_ruff_check(temp_dir)
        format_passed, format_results = run_ruff_format_check(temp_dir)
        
        # Overall success
        overall_success = pytest_passed and ruff_passed and format_passed
        
        # Build validation report
        report = {
            "success": overall_success,
            "pytest": pytest_results,
            "ruff_check": ruff_results,
            "ruff_format": format_results,
            "summary": {
                "pytest_passed": pytest_passed,
                "ruff_passed": ruff_passed,
                "format_passed": format_passed,
            }
        }
        
        return report
        
    finally:
        # Cleanup temporary directory
        if temp_dir and os.path.exists(temp_dir):
            import shutil
            try:
                shutil.rmtree(temp_dir)
            except Exception:
                pass  # Best effort cleanup
