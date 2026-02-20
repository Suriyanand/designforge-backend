"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class DesignAnalysisRequest(BaseModel):
    """Request model for design analysis endpoint"""
    # Image will come as file upload, so not in this model
    requirements: Optional[str] = Field(
        None, 
        description="Additional text requirements from user"
    )

class ComponentInfo(BaseModel):
    """Information about a single UI component"""
    type: str = Field(..., description="button, input, card, etc.")
    label: Optional[str] = Field(None, description="Text content")
    position: str = Field(..., description="header, main, footer, etc.")
    styling: Optional[str] = Field(None, description="primary, secondary, etc.")

class DesignAnalysisResponse(BaseModel):
    """Response from vision analysis"""
    page_type: str = Field(..., description="landing, dashboard, form, etc.")
    layout: str = Field(..., description="grid, flex, stack")
    components: List[ComponentInfo]
    color_scheme: List[str] = Field(default_factory=list)
    responsive: bool = True
    analysis_text: str = Field(..., description="Full analysis from AI")

class CodeGenerationRequest(BaseModel):
    """Request to generate code"""
    design_analysis: Dict[str, Any] = Field(..., description="Output from vision analysis")
    requirements: Optional[str] = Field(None, description="Additional requirements")
    
class GeneratedCode(BaseModel):
    """Generated code for one layer"""
    language: str  # typescript, python, sql
    framework: str  # react, fastapi, postgresql
    files: Dict[str, str]  # filename -> code content
    
class CodeGenerationResponse(BaseModel):
    """Complete generated code package"""
    frontend: GeneratedCode
    backend: GeneratedCode
    database: GeneratedCode
    deployment: Dict[str, str]  # deployment config files
    
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    environment: str
    version: str = "1.0.0"