from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from models.requests import PPTGenerationRequest
from models.responses import PPTGenerationResponse
from services.template_service import template_service
from services.llm_service import llm_service
from services.ppt_service import ppt_service
from utils.file_utils import file_manager
import os

router = APIRouter(prefix="/api/ppt", tags=["PowerPoint"])

# Store template data temporarily (in production, use database)
template_store = {}

@router.post("/upload-template")
async def upload_template(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pptx', '.potx')):
        raise HTTPException(status_code=400, detail="Only .pptx and .potx files allowed")
    
    try:
        # Save uploaded file
        file_path, file_id = file_manager.save_uploaded_file(file)
        
        # Analyze template
        style_profile = template_service.analyze_template(file_path)
        
        # Store for later use
        template_store[style_profile["template_id"]] = style_profile
        
        return {
            "message": f"Template {file.filename} processed successfully",
            "template_id": style_profile["template_id"],
            "slide_layouts_found": len(style_profile["slide_layouts"]),
            "images_found": len(style_profile["images"]),
            "theme_colors": style_profile["theme_colors"],
            "fonts": style_profile["fonts"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Template processing failed: {str(e)}")

@router.post("/generate", response_model=PPTGenerationResponse)
async def generate_presentation(request: PPTGenerationRequest):
    try:
        # Step 1: Structure content using LLM
        slide_structure = llm_service.structure_content_to_slides(
            text_content=request.text_content,
            guidance=request.guidance,
            provider=request.llm_provider,
            api_key=request.api_key
        )
        
        # Step 2: Get latest template (simplified - use last uploaded template)
        template_path = None
        style_profile = None
        if template_store:
            style_profile = list(template_store.values())[-1]
            template_path = style_profile.get("file_path")
        # Step 3: Generate actual PowerPoint
        ppt_file_path = ppt_service.generate_presentation(slide_structure, style_profile, template_path)
        
        # Step 4: Create download URL
        filename = os.path.basename(ppt_file_path)
        download_url = f"/api/ppt/download/{filename}"
        
        return PPTGenerationResponse(
            success=True,
            slide_count=slide_structure["total_slides"],
            download_url=download_url,
            error_message=None
        )
        
    except Exception as e:
        return PPTGenerationResponse(
            success=False,
            slide_count=0,
            download_url=None,
            error_message=str(e)
        )

@router.get("/download/{filename}")
async def download_presentation(filename: str):
    """Download generated PowerPoint file"""
    file_path = os.path.join("temp", filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )
