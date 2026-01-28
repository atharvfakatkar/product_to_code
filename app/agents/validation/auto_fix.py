"""Auto-fix logic for validation failures."""
import asyncio
import json
import os
import re
from typing import Dict, Any, List

# Use direct Google Generative AI SDK
import google.generativeai as genai

from app.core.config import settings


AUTO_FIX_PROMPT = """You are an expert code reviewer and fixer.
Your task is to fix code issues identified by validation tools (pytest, ruff).

You will be given:
1. The original code file content
2. Validation errors/failures
3. The file path

Your job is to fix the code to resolve the validation issues while:
- Maintaining the original functionality
- Following Python best practices
- Keeping the code style consistent
- Not introducing new bugs

Return ONLY the fixed code content, no explanations or markdown formatting."""


async def generate_fixes(
    state: Dict[str, Any],
    validation_report: Dict[str, Any]
) -> Dict[str, str]:
    """Generate fixes for validation failures.
    
    Args:
        state: Current AgentState
        validation_report: Validation report with failures
        
    Returns:
        Dictionary mapping file paths to fixed content
    """
    api_key = os.getenv("GEMINI_API_KEY") or settings.gemini_api_key
    if not api_key:
        print("⚠️ Warning: GEMINI_API_KEY not found. Cannot generate auto-fixes.")
        return {}
    
    code_files = state.get("code_files", {})
    fixed_files = {}
    
    # Collect issues to fix
    issues_to_fix = []
    
    # Collect pytest failures
    pytest_failures = validation_report.get("pytest", {}).get("failures", [])
    for failure in pytest_failures:
        file_path = failure.get("file", "")
        if file_path and file_path in code_files:
            issues_to_fix.append({
                "file_path": file_path,
                "type": "pytest",
                "error": failure.get("message", ""),
                "test": failure.get("nodeid", ""),
            })
    
    # Collect ruff linting issues
    ruff_issues = validation_report.get("ruff_check", {}).get("issues", [])
    for issue in ruff_issues:
        # Parse ruff output format: "path/to/file.py:line:col: code message"
        parts = issue.split(":", 3)
        if len(parts) >= 4:
            file_path = parts[0]
            if file_path in code_files:
                issues_to_fix.append({
                    "file_path": file_path,
                    "type": "ruff",
                    "error": issue,
                    "line": parts[1] if len(parts) > 1 else "",
                })
    
    # Group issues by file
    issues_by_file = {}
    for issue in issues_to_fix:
        file_path = issue["file_path"]
        if file_path not in issues_by_file:
            issues_by_file[file_path] = []
        issues_by_file[file_path].append(issue)
    
    # Fix each file
    try:
        genai.configure(api_key=api_key)
        
        model_candidates = [
            "models/gemini-2.5-flash",
            "models/gemini-2.5-pro",
            "models/gemini-2.0-flash",
        ]
        
        llm_model = None
        for candidate in model_candidates:
            try:
                llm_model = genai.GenerativeModel(
                    candidate,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0,
                    )
                )
                break
            except Exception:
                continue
        
        if not llm_model:
            print("⚠️ Warning: Could not initialize Gemini model for auto-fix.")
            return {}
        
        for file_path, issues in issues_by_file.items():
            original_content = code_files[file_path]
            
            # Build prompt
            issues_text = ""
            for issue in issues:
                issues_text += f"\n- [{issue['type']}] {issue.get('error', '')}\n"
            
            prompt = f"""{AUTO_FIX_PROMPT}

FILE PATH: {file_path}

ORIGINAL CODE:
```python
{original_content}
```

VALIDATION ISSUES TO FIX:
{issues_text}

Please fix the code to resolve these issues. Return ONLY the fixed code, no explanations."""

            try:
                response = await asyncio.to_thread(
                    lambda: llm_model.generate_content(prompt)
                )
                
                fixed_content = response.text.strip()
                
                # Remove markdown code blocks if present
                if fixed_content.startswith("```python"):
                    fixed_content = fixed_content[9:]
                elif fixed_content.startswith("```"):
                    fixed_content = fixed_content[3:]
                if fixed_content.endswith("```"):
                    fixed_content = fixed_content[:-3]
                fixed_content = fixed_content.strip()
                
                fixed_files[file_path] = fixed_content
                print(f"  ✅ Generated fix for {file_path}")
                
            except Exception as e:
                print(f"  ⚠️ Failed to generate fix for {file_path}: {e}")
                continue
        
    except Exception as e:
        print(f"⚠️ Error during auto-fix generation: {e}")
    
    return fixed_files
