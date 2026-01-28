"""Export Agent - Generates zip files with code and documentation."""
import json
import zipfile
import tempfile
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

from ...core.state import AgentState


def generate_markdown_documentation(state: AgentState) -> str:
    """Generate comprehensive Markdown documentation from state.
    
    Args:
        state: Complete AgentState with all artifacts
        
    Returns:
        Markdown documentation string
    """
    md = []
    
    # Title
    md.append("# Product-to-Code Documentation\n")
    md.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    md.append(f"**Project ID:** {state.get('project_id', 'N/A')}\n")
    
    # User Request
    md.append("## 1. Product Request\n")
    md.append(f"{state.get('user_request', 'N/A')}\n")
    
    # Research Notes
    research_notes = state.get("research_notes")
    if research_notes:
        md.append("## 2. Research Notes\n")
        md.append(f"{research_notes}\n")
    
    # Epics
    epics = state.get("epics", [])
    if epics:
        md.append("## 3. Epics\n")
        for epic in epics:
            md.append(f"### {epic.get('id', 'N/A')}: {epic.get('title', 'N/A')}\n")
            md.append(f"**Goal:** {epic.get('goal', 'N/A')}\n")
            md.append(f"**Priority:** {epic.get('priority', 'N/A')}\n")
            if epic.get('dependencies'):
                md.append(f"**Dependencies:** {', '.join(epic.get('dependencies', []))}\n")
            md.append("\n")
    
    # Stories
    stories = state.get("stories", [])
    if stories:
        md.append("## 4. User Stories\n")
        for story in stories:
            md.append(f"### {story.get('id', 'N/A')}: {story.get('title', 'N/A')}\n")
            md.append(f"**Statement:** {story.get('statement', 'N/A')}\n")
            md.append(f"**Estimate:** {story.get('estimate', 'N/A')}\n")
            
            # Acceptance Criteria
            ac_list = story.get('acceptance_criteria', [])
            if ac_list:
                md.append("**Acceptance Criteria:**\n")
                for ac in ac_list:
                    md.append(f"- **{ac.get('scenario', 'N/A')}**\n")
                    md.append(f"  - Given: {ac.get('given', 'N/A')}\n")
                    md.append(f"  - When: {ac.get('when', 'N/A')}\n")
                    md.append(f"  - Then: {ac.get('then', 'N/A')}\n")
            
            # Edge Cases
            edge_cases = story.get('edge_cases', [])
            if edge_cases:
                md.append("**Edge Cases:**\n")
                for ec in edge_cases:
                    md.append(f"- {ec}\n")
            
            md.append("\n")
    
    # Spec
    spec = state.get("spec")
    if spec:
        md.append("## 5. Technical Specification\n")
        md.append(f"### Overview\n{spec.get('overview', 'N/A')}\n")
        
        goals = spec.get('goals', [])
        if goals:
            md.append("### Goals\n")
            for goal in goals:
                md.append(f"- {goal}\n")
        
        # Functional Requirements
        func_reqs = spec.get('functional_requirements', [])
        if func_reqs:
            md.append("### Functional Requirements\n")
            for req in func_reqs:
                md.append(f"#### {req.get('requirement_id', 'N/A')}: {req.get('title', 'N/A')}\n")
                md.append(f"{req.get('description', 'N/A')}\n")
                md.append(f"**Priority:** {req.get('priority', 'N/A')}\n\n")
        
        # API Contracts
        api_contracts = spec.get('api_contracts', [])
        if api_contracts:
            md.append("### API Contracts\n")
            for contract in api_contracts:
                md.append(f"#### {contract.get('method', 'N/A')} {contract.get('path', 'N/A')}\n")
                md.append(f"{contract.get('description', 'N/A')}\n")
                md.append(f"**Status Codes:** {', '.join(map(str, contract.get('status_codes', [])))}\n\n")
        
        # Security
        security = spec.get('security_considerations', [])
        if security:
            md.append("### Security Considerations\n")
            for sec in security:
                md.append(f"#### {sec.get('category', 'N/A')}\n")
                md.append(f"{sec.get('description', 'N/A')}\n\n")
        
        # Test Plan
        test_plan = spec.get('test_plan', [])
        if test_plan:
            md.append("### Test Plan\n")
            for test in test_plan:
                md.append(f"- **{test.get('test_name', 'N/A')}** ({test.get('test_type', 'N/A')})\n")
                md.append(f"  {test.get('description', 'N/A')}\n")
    
    # Validation Report
    validation_report = state.get("validation_report")
    if validation_report:
        md.append("## 6. Validation Report\n")
        success = validation_report.get("success", False)
        md.append(f"**Status:** {'✅ PASSED' if success else '❌ FAILED'}\n\n")
        
        pytest_results = validation_report.get("pytest", {})
        if pytest_results:
            md.append("### Pytest Results\n")
            md.append(f"- Tests Total: {pytest_results.get('tests_total', 0)}\n")
            md.append(f"- Tests Passed: {pytest_results.get('tests_passed', 0)}\n")
            md.append(f"- Tests Failed: {pytest_results.get('tests_failed', 0)}\n\n")
        
        ruff_results = validation_report.get("ruff_check", {})
        if ruff_results and not ruff_results.get("skipped"):
            md.append("### Linting Results\n")
            issues = ruff_results.get("issues", [])
            if issues:
                md.append(f"**Issues Found:** {len(issues)}\n")
                for issue in issues[:10]:  # Show first 10
                    md.append(f"- {issue}\n")
            else:
                md.append("✅ No linting issues\n")
    
    # Code Files Summary
    code_files = state.get("code_files", {})
    if code_files:
        md.append("## 7. Generated Code Files\n")
        md.append(f"**Total Files:** {len(code_files)}\n\n")
        md.append("### File List\n")
        for file_path in sorted(code_files.keys()):
            md.append(f"- `{file_path}`\n")
    
    return "\n".join(md)


def create_export_zip(state: AgentState) -> bytes:
    """Create a zip file containing all code files and documentation.
    
    Args:
        state: Complete AgentState with all artifacts
        
    Returns:
        Bytes of the zip file
    """
    # Create temporary zip file in memory
    zip_buffer = tempfile.NamedTemporaryFile(delete=False)
    zip_path = zip_buffer.name
    zip_buffer.close()
    
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add code files
            code_files = state.get("code_files", {})
            for file_path, content in code_files.items():
                zip_file.writestr(file_path, content)
            
            # Add documentation
            md_doc = generate_markdown_documentation(state)
            zip_file.writestr("DOCUMENTATION.md", md_doc)
            
            # Add JSON exports
            # Epics
            epics = state.get("epics", [])
            if epics:
                zip_file.writestr("exports/epics.json", json.dumps(epics, indent=2))
            
            # Stories
            stories = state.get("stories", [])
            if stories:
                zip_file.writestr("exports/stories.json", json.dumps(stories, indent=2))
            
            # Spec
            spec = state.get("spec")
            if spec:
                zip_file.writestr("exports/spec.json", json.dumps(spec, indent=2))
            
            # Validation Report
            validation_report = state.get("validation_report")
            if validation_report:
                zip_file.writestr("exports/validation_report.json", json.dumps(validation_report, indent=2))
            
            # Complete state snapshot
            state_snapshot = {
                "project_id": state.get("project_id"),
                "user_request": state.get("user_request"),
                "research_notes": state.get("research_notes"),
                "epics": epics,
                "stories": stories,
                "spec": spec,
                "validation_report": validation_report,
            }
            zip_file.writestr("exports/complete_state.json", json.dumps(state_snapshot, indent=2))
            
            # Add README
            readme = f"""# Generated Project

This project was generated by the AI Product-to-Code System.

## Project Information

- **Project ID:** {state.get('project_id', 'N/A')}
- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **User Request:** {state.get('user_request', 'N/A')[:100]}...

## Contents

- `DOCUMENTATION.md` - Complete project documentation
- `exports/` - JSON exports of all artifacts
- Source code files in their respective directories

## Getting Started

1. Review `DOCUMENTATION.md` for project overview
2. Check `exports/` for structured data exports
3. Review generated code files
4. Follow setup instructions in the documentation

## Validation

Check `exports/validation_report.json` for validation results.
"""
            zip_file.writestr("README.md", readme)
        
        # Read zip file into bytes
        with open(zip_path, 'rb') as f:
            zip_bytes = f.read()
        
        return zip_bytes
        
    finally:
        # Cleanup
        try:
            Path(zip_path).unlink()
        except Exception:
            pass


async def export_node(state: AgentState) -> Dict[str, Any]:
    """Export node that generates zip file with all artifacts.
    
    Args:
        state: Complete AgentState
        
    Returns:
        Dictionary with export information (zip file is handled separately)
    """
    # This node just marks that export is ready
    # The actual zip generation happens in the API endpoint
    return {
        "export_ready": True,
        "export_timestamp": datetime.now().isoformat(),
    }
