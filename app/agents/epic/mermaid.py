"""Mermaid diagram generation utilities for epic dependencies."""
from typing import List, Dict, Any


def generate_epic_dependency_diagram(epics: List[Dict[str, Any]]) -> str:
    """Generate a Mermaid flowchart diagram showing epic dependencies.
    
    Args:
        epics: List of epic dictionaries with 'id', 'title', 'priority', 'dependencies'
        
    Returns:
        Mermaid flowchart code as a string
    """
    if not epics:
        return "```mermaid\nflowchart TD\n    NoEpics[No Epics Generated]\n```"
    
    lines = ["```mermaid", "flowchart TD"]
    
    # Define epic nodes with styling based on priority
    for epic in epics:
        epic_id = epic.get("id", "UNKNOWN")
        title = epic.get("title", "Untitled Epic")
        priority = epic.get("priority", "P2")
        
        # Truncate title for readability
        display_title = title[:30] + "..." if len(title) > 30 else title
        
        # Color coding by priority
        color_map = {
            "P0": "#ff6b6b",  # Red for critical
            "P1": "#ffa500",  # Orange for high
            "P2": "#4ecdc4",  # Teal for medium
        }
        color = color_map.get(priority, "#95a5a6")  # Gray default
        
        # Create node with priority badge
        node_id = f"EPIC_{epic_id.replace('-', '_')}"
        lines.append(
            f'    {node_id}["{display_title}<br/><small>{priority}</small>"]'
        )
        lines.append(f"    style {node_id} fill:{color},stroke:#333,stroke-width:2px")
    
    # Add dependency edges
    lines.append("")
    lines.append("    %% Dependencies")
    for epic in epics:
        epic_id = epic.get("id", "UNKNOWN")
        dependencies = epic.get("dependencies", [])
        
        source_node = f"EPIC_{epic_id.replace('-', '_')}"
        
        for dep_id in dependencies:
            # Find the dependency epic
            dep_epic = next((e for e in epics if e.get("id") == dep_id), None)
            if dep_epic:
                target_node = f"EPIC_{dep_id.replace('-', '_')}"
                lines.append(f"    {target_node} --> {source_node}")
    
    # Add legend
    lines.append("")
    lines.append("    %% Legend")
    lines.append('    LEGEND["Priority Legend:<br/>P0: Critical<br/>P1: High<br/>P2: Medium"]')
    lines.append("    style LEGEND fill:#f9f9f9,stroke:#333,stroke-width:1px")
    
    lines.append("```")
    
    return "\n".join(lines)


def validate_epic_dependencies(epics: List[Dict[str, Any]]) -> List[str]:
    """Validate epic dependencies and return any issues found.
    
    Args:
        epics: List of epic dictionaries
        
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    epic_ids = {epic.get("id") for epic in epics if epic.get("id")}
    
    for epic in epics:
        epic_id = epic.get("id")
        dependencies = epic.get("dependencies", [])
        
        if not epic_id:
            errors.append("Epic missing ID")
            continue
        
        for dep_id in dependencies:
            if dep_id not in epic_ids:
                errors.append(f"Epic {epic_id} depends on non-existent epic {dep_id}")
            
            if dep_id == epic_id:
                errors.append(f"Epic {epic_id} cannot depend on itself")
    
    return errors

