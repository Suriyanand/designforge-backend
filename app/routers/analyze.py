"""
Routes for design analysis
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.vision import VisionService
from app.models import DesignAnalysisResponse
from typing import Optional

router = APIRouter(prefix="/api/analyze", tags=["analysis"])

vision_service = VisionService()

@router.post("/design", response_model=DesignAnalysisResponse)
async def analyze_design(
    file: UploadFile = File(..., description="Design image (PNG, JPG, WebP)"),
    requirements: Optional[str] = Form(None, description="Additional requirements")
):
    """
    Analyze a design image and return structured component data
    
    This endpoint:
    1. Receives design image upload
    2. Sends to Gemini Vision API
    3. Parses response into structured format
    4. Returns JSON with components, layout, colors
    
    Free tier limit: 1500 requests/day
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.content_type}. Must be an image."
            )
        
        # Read image bytes
        image_bytes = await file.read()
        
        # Validate size (max 10MB)
        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="Image too large. Max size: 10MB"
            )
        
        # Analyze with vision service
        analysis = await vision_service.analyze_design(
            image_bytes=image_bytes,
            requirements=requirements
        )
        
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

@router.get("/health")
async def health_check():
    """Simple health check for this router"""
    return {"status": "healthy", "service": "analysis"}