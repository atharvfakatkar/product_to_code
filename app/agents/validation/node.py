"""Validation Node - Runs validation pipeline on generated code."""
import asyncio
import json
import os
import re
from typing import Dict, Any

# Use direct Google Generative AI SDK for auto-fix
import google.generativeai as genai

from app.core.state import AgentState
from app.core.config import settings
from app.agents.validation.validator import validate_code
from app.agents.validation.auto_fix import generate_fixes
from app.agents.validation.state import update_validation_report


async def validation_node(state: AgentState, max_auto_fix_attempts: int = 3) -> Dict[str, Any]:
    """
    Validates generated code and optionally attempts auto-fixes.
    
    This node:
    1. Runs pytest on generated code
    2. Runs ruff linting
    3. Runs ruff format check
    4. If validation fails and auto-fix is enabled, attempts to fix issues
    5. Updates validation_report in state
    
    Args:
        state: Current AgentState with code_files
        max_auto_fix_attempts: Maximum number of auto-fix attempts (default: 3)
        
    Returns:
        Dictionary with updated validation_report
    """
    code_files = state.get("code_files", {})
    
    if not code_files:
        print("⚠️ Warning: No code files to validate.")
        return update_validation_report(state, {
            "success": False,
            "error": "No code files found in state",
            "pytest": {"success": False},
            "ruff_check": {"success": False},
            "ruff_format": {"success": False},
        })
    
    print(f"🔍 Validating {len(code_files)} code files...")
    
    # Run validation
    validation_report = validate_code(code_files)
    
    # If validation failed and we have auto-fix enabled, try to fix
    if not validation_report.get("success") and max_auto_fix_attempts > 0:
        print("⚠️ Validation failed. Attempting auto-fix...")
        
        for attempt in range(max_auto_fix_attempts):
            print(f"  Auto-fix attempt {attempt + 1}/{max_auto_fix_attempts}")
            
            # Generate fixes
            fixed_files = await generate_fixes(state, validation_report)
            
            if fixed_files:
                # Update code files with fixes
                updated_code_files = {**code_files, **fixed_files}
                
                # Re-run validation
                validation_report = validate_code(updated_code_files)
                
                # Update state with fixed files
                state["code_files"] = updated_code_files
                
                if validation_report.get("success"):
                    print("✅ Auto-fix succeeded! Validation now passes.")
                    break
                else:
                    print(f"  Auto-fix attempt {attempt + 1} did not resolve all issues.")
            else:
                print("  No fixes could be generated.")
                break
    
    # Update state with validation report
    return update_validation_report(state, validation_report)


async def validation_node_no_auto_fix(state: AgentState) -> Dict[str, Any]:
    """Validation node without auto-fix (for manual review)."""
    return await validation_node(state, max_auto_fix_attempts=0)
