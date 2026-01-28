"""Pydantic schemas for Spec structure."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class APIContract(BaseModel):
    """API endpoint definition."""
    method: str = Field(..., description="HTTP method (GET, POST, PUT, DELETE, etc.)")
    path: str = Field(..., description="API endpoint path")
    description: str = Field(..., description="What this endpoint does")
    request_body: Optional[Dict[str, Any]] = Field(None, description="Request body schema (JSON)")
    response_body: Optional[Dict[str, Any]] = Field(None, description="Response body schema (JSON)")
    query_params: Optional[List[Dict[str, str]]] = Field(None, description="Query parameters")
    path_params: Optional[List[str]] = Field(None, description="Path parameters")
    status_codes: List[int] = Field(default_factory=lambda: [200], description="Expected HTTP status codes")


class DataModelChange(BaseModel):
    """Database schema change definition."""
    table_name: Optional[str] = Field(None, description="Name of the table (if applicable)")
    operation: str = Field(..., description="Type of change: CREATE, ALTER, DROP, ADD_COLUMN, etc.")
    fields: List[Dict[str, Any]] = Field(default_factory=list, description="Field definitions with name, type, constraints")
    relationships: Optional[List[Dict[str, str]]] = Field(None, description="Foreign key relationships")
    description: str = Field(..., description="What this change accomplishes")


class SecurityConsideration(BaseModel):
    """Security requirement or consideration."""
    category: str = Field(..., description="Category: authentication, authorization, input_validation, rate_limiting, encryption, etc.")
    description: str = Field(..., description="Detailed security requirement")
    implementation_notes: Optional[str] = Field(None, description="How to implement this security measure")


class ErrorHandlingStrategy(BaseModel):
    """Error handling approach."""
    error_type: str = Field(..., description="Type of error (validation, network, business_logic, etc.)")
    handling_approach: str = Field(..., description="How this error should be handled")
    http_status_code: Optional[int] = Field(None, description="HTTP status code to return")
    user_message: Optional[str] = Field(None, description="User-friendly error message")


class ObservabilityMetric(BaseModel):
    """Observability metric or log requirement."""
    type: str = Field(..., description="Type: log, metric, trace, alert")
    name: str = Field(..., description="Name of the metric/log/trace")
    description: str = Field(..., description="What to track and why")
    level: Optional[str] = Field(None, description="Log level (INFO, WARN, ERROR) or metric aggregation type")


class TestCase(BaseModel):
    """Test case definition."""
    test_name: str = Field(..., description="Name of the test case")
    acceptance_criterion_id: Optional[str] = Field(None, description="ID of the acceptance criterion this test covers")
    test_type: str = Field(..., description="Type: unit, integration, e2e, performance, security")
    description: str = Field(..., description="What this test verifies")
    steps: List[str] = Field(default_factory=list, description="Test steps or scenario")
    expected_result: str = Field(..., description="Expected outcome")


class ImplementationFile(BaseModel):
    """File or module to create or modify."""
    path: str = Field(..., description="File path relative to project root")
    operation: str = Field(..., description="CREATE, MODIFY, or DELETE")
    description: str = Field(..., description="What changes are needed in this file")
    dependencies: Optional[List[str]] = Field(None, description="Other files this depends on")


class FunctionalRequirement(BaseModel):
    """Functional requirement mapped to acceptance criteria."""
    requirement_id: str = Field(..., description="Unique identifier for this requirement")
    title: str = Field(..., description="Short title of the requirement")
    description: str = Field(..., description="Detailed description")
    acceptance_criteria_ids: List[str] = Field(default_factory=list, description="IDs of acceptance criteria this requirement maps to")
    priority: str = Field(..., description="Priority: MUST, SHOULD, or COULD")


class SpecGenerationOutput(BaseModel):
    """Complete spec output structure."""
    # Overview
    overview: str = Field(..., description="High-level overview of what this spec covers")
    goals: List[str] = Field(..., description="Primary goals this spec achieves")
    
    # Functional Requirements
    functional_requirements: List[FunctionalRequirement] = Field(
        default_factory=list,
        description="Detailed functional requirements mapped to acceptance criteria"
    )
    
    # API Contracts
    api_contracts: List[APIContract] = Field(
        default_factory=list,
        description="API endpoint definitions (if applicable)"
    )
    
    # Data Model Changes
    data_model_changes: List[DataModelChange] = Field(
        default_factory=list,
        description="Database schema changes (if applicable)"
    )
    
    # Security
    security_considerations: List[SecurityConsideration] = Field(
        default_factory=list,
        description="Security requirements and considerations"
    )
    
    # Error Handling
    error_handling_strategy: List[ErrorHandlingStrategy] = Field(
        default_factory=list,
        description="Error handling approaches for different error types"
    )
    
    # Observability
    observability_plan: List[ObservabilityMetric] = Field(
        default_factory=list,
        description="Logging, metrics, and tracing requirements"
    )
    
    # Test Plan
    test_plan: List[TestCase] = Field(
        default_factory=list,
        description="Test cases mapped to acceptance criteria"
    )
    
    # Implementation Plan
    implementation_plan: List[ImplementationFile] = Field(
        default_factory=list,
        description="Files and modules to create or modify"
    )
    
    # Mermaid Diagrams
    sequence_diagram: Optional[str] = Field(None, description="Mermaid sequence diagram for primary user flow")
    er_diagram: Optional[str] = Field(None, description="Mermaid ER diagram if database changes are involved")
    
    # Summary
    summary: str = Field(..., description="Brief summary of the spec and key decisions")
