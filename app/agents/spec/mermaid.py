"""Mermaid diagram generation utilities for specs."""
from typing import List, Dict, Any, Optional


def generate_sequence_diagram(
    story_title: str,
    actors: List[str],
    interactions: List[Dict[str, Any]]
) -> str:
    """Generate a Mermaid sequence diagram for a user flow.
    
    Args:
        story_title: Title of the story
        actors: List of actor/participant names (e.g., ["User", "Frontend", "API", "Database"])
        interactions: List of interaction dictionaries with:
            - from: Source actor
            - to: Target actor
            - message: Message/action description
            - note: Optional note
        
    Returns:
        Mermaid sequence diagram code as a string
    """
    lines = ["```mermaid", "sequenceDiagram"]
    
    # Add participants
    for actor in actors:
        lines.append(f"    participant {actor}")
    
    lines.append("")
    
    # Add interactions
    for interaction in interactions:
        from_actor = interaction.get("from", "")
        to_actor = interaction.get("to", "")
        message = interaction.get("message", "")
        note = interaction.get("note")
        
        if from_actor and to_actor and message:
            lines.append(f"    {from_actor}->>{to_actor}: {message}")
            
            if note:
                lines.append(f"    Note over {from_actor},{to_actor}: {note}")
    
    lines.append("```")
    
    return "\n".join(lines)


def generate_er_diagram(
    tables: List[Dict[str, Any]],
    relationships: Optional[List[Dict[str, str]]] = None
) -> str:
    """Generate a Mermaid ER diagram for database schema.
    
    Args:
        tables: List of table dictionaries with:
            - name: Table name
            - fields: List of field dictionaries with name, type, constraints
        relationships: Optional list of relationship dictionaries with:
            - from_table: Source table
            - to_table: Target table
            - type: Relationship type (one-to-one, one-to-many, many-to-many)
            - from_field: Foreign key field in source table
            - to_field: Primary key field in target table
        
    Returns:
        Mermaid ER diagram code as a string
    """
    if not tables:
        return "```mermaid\nerDiagram\n    NoTables[No Database Changes]\n```"
    
    lines = ["```mermaid", "erDiagram"]
    lines.append("")
    
    # Define tables with fields
    for table in tables:
        table_name = table.get("name", "UnknownTable")
        fields = table.get("fields", [])
        
        lines.append(f"    {table_name} {{")
        
        for field in fields:
            field_name = field.get("name", "")
            field_type = field.get("type", "")
            constraints = field.get("constraints", [])
            
            # Build field definition
            field_def = f"        {field_type} {field_name}"
            
            # Add constraints
            constraint_str = ""
            if "PK" in constraints:
                constraint_str += " PK"
            if "FK" in constraints:
                constraint_str += " FK"
            if "NOT_NULL" in constraints or "required" in constraints:
                constraint_str += " \"not null\""
            if "UNIQUE" in constraints:
                constraint_str += " \"unique\""
            
            if constraint_str:
                field_def += constraint_str
            
            lines.append(field_def)
        
        lines.append("    }")
        lines.append("")
    
    # Add relationships
    if relationships:
        lines.append("    %% Relationships")
        for rel in relationships:
            from_table = rel.get("from_table", "")
            to_table = rel.get("to_table", "")
            rel_type = rel.get("type", "one-to-many")
            
            if from_table and to_table:
                # Mermaid ER diagram relationship syntax
                # Fix relationship diagram arrow directions and style per Mermaid syntax
                if rel_type == "one-to-one":
                    lines.append(f"    {from_table} ||--|| {to_table} : \"has\"")
                elif rel_type == "one-to-many":
                    lines.append(f"    {from_table} ||--o{{ {to_table} : \"has\"")
                elif rel_type == "many-to-many":
                    # In Mermaid, to include a literal curly brace in an f-string, use doubled braces `{{` or `}}`
                    lines.append(f"    {from_table} }}o--o{{ {to_table} : \"has\"")
                else:
                    # Default to one-to-many if type is unrecognized
                    lines.append(f"    {from_table} ||--o{{ {to_table} : \"has\"")
    
    lines.append("```")
    
    return "\n".join(lines)


def generate_default_sequence_diagram(story_title: str) -> str:
    """Generate a default sequence diagram when LLM doesn't provide one.
    
    Args:
        story_title: Title of the story
        
    Returns:
        Default Mermaid sequence diagram
    """
    return f"""```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Database
    
    User->>Frontend: Initiate action
    Frontend->>API: Send request
    API->>Database: Query/Update data
    Database-->>API: Return result
    API-->>Frontend: Return response
    Frontend-->>User: Display result
```"""


def generate_default_er_diagram() -> str:
    """Generate a default ER diagram when no database changes are needed.
    
    Returns:
        Default message
    """
    return "```mermaid\nerDiagram\n    NoChanges[No Database Changes Required]\n```"
