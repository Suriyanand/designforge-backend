"""
Routes for code generation
"""
from fastapi import APIRouter, HTTPException
from app.services.code_generator import CodeGeneratorService
from app.models import CodeGenerationRequest, CodeGenerationResponse
from pydantic import BaseModel

router = APIRouter(prefix="/api/generate", tags=["generation"])

code_generator = CodeGeneratorService()

@router.post("/code", response_model=CodeGenerationResponse)
async def generate_code(request: CodeGenerationRequest):
    """
    Generate full-stack code from design analysis
    
    This endpoint:
    1. Takes structured design analysis (from /analyze/design)
    2. Generates React/Next.js frontend
    3. Generates FastAPI backend
    4. Generates PostgreSQL schema
    5. Returns all code as structured JSON
    
    Takes 30-60 seconds depending on complexity.
    Free tier: 50 requests/day (Gemini 2.5 Pro)
    """
    try:
        print(f"📦 Starting code generation for {request.design_analysis.get('page_type', 'unknown')} page")
        
        result = await code_generator.generate_full_stack(
            design_analysis=request.design_analysis,
            requirements=request.requirements
        )
        
        print("✅ Code generation complete!")
        return result
        
    except Exception as e:
        print(f"❌ Generation error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Code generation failed: {str(e)}"
        )

@router.get("/health")
async def health_check():
    """Health check for code generation service"""
    return {
        "status": "healthy",
        "service": "code_generation",
        "model": "gemini-2.5-pro"
    }