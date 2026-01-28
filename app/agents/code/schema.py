"""Pydantic schemas for Code Generation."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class CodeFile(BaseModel):
    """A single code file to be generated."""
    path: str = Field(..., description="File path relative to project root (e.g., 'src/api/routes.py')")
    content: str = Field(..., description="Complete file content")
    description: str = Field(..., description="What this file implements")
    file_type: str = Field(..., description="Type: python, test, config, markdown, etc.")


class CodeGenerationOutput(BaseModel):
    """Output structure for code generation."""
    files: List[CodeFile] = Field(
        ...,
        description="List of code files to generate"
    )
    project_structure: str = Field(
        ...,
        description="Description of the project structure and organization"
    )
    dependencies: List[str] = Field(
        default_factory=list,
        description="List of Python package dependencies (e.g., 'fastapi==0.104.1')"
    )
    setup_instructions: Optional[str] = Field(
        None,
        description="Instructions for setting up the project (install dependencies, run migrations, etc.)"
    )
    summary: str = Field(
        ...,
        description="Brief summary of what was generated and key implementation decisions"
    )
