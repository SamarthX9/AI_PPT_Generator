from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import os
import uuid
from typing import Dict, Any, List

class PPTService:
    
    def __init__(self):
        self.temp_dir = "temp"
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def generate_presentation(self, slide_structure: Dict[str, Any], style_profile: Dict[str, Any] = None, template_path: str = None) -> str:
        """Generate PowerPoint using uploaded template as base"""
        
        try:
            if template_path and os.path.exists(template_path):
                # Use your template as the base (preserves background, fonts, etc.)
                prs = Presentation(template_path)
                
                # Safer way to clear existing slides - iterate backwards
                slide_count = len(prs.slides)
                for i in range(slide_count - 1, -1, -1):
                    rId = prs.slides._sldIdLst[i].rId
                    prs.slides._sldIdLst.remove(prs.slides._sldIdLst[i])
                    prs.part.drop_rel(rId)
            else:
                # Fallback to fresh presentation
                prs = Presentation()
            
            # Generate slides using your template's layouts
            self._create_slides_from_structure(prs, slide_structure, style_profile)
            
            # Save presentation
            file_id = str(uuid.uuid4())
            file_path = os.path.join(self.temp_dir, f"generated_{file_id}.pptx")
            prs.save(file_path)
            
            return file_path
            
        except Exception as e:
            raise Exception(f"PowerPoint generation failed: {str(e)}")


    
    def _create_slides_from_structure(self, prs: Presentation, slide_structure: Dict[str, Any], style_profile: Dict[str, Any]):
        """Create slides from LLM structured content using safe methods"""
        
        slides_data = slide_structure.get("slides", [])
        
        for slide_data in slides_data:
            slide_type = slide_data.get("slide_type", "content")
            
            try:
                if slide_type == "title":
                    self._create_safe_title_slide(prs, slide_data, style_profile)
                else:
                    self._create_safe_content_slide(prs, slide_data, style_profile)
            except Exception as e:
                print(f"Error creating slide {slide_data.get('slide_number', 'unknown')}: {e}")
                # Continue with next slide instead of failing completely
                continue
    
    def _create_safe_title_slide(self, prs: Presentation, slide_data: Dict[str, Any], style_profile: Dict[str, Any]):
        """Create title slide using the safest possible approach"""
        
        # Use default title slide layout
        slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(slide_layout)
        
        # Set title - most reliable way
        title = slide_data.get("title", "Presentation Title")
        subtitle = slide_data.get("content", "")
        
        # Try to set title
        try:
            if slide.shapes.title:
                slide.shapes.title.text = title
                self._safe_apply_styling(slide.shapes.title, style_profile, True)
        except Exception as e:
            print(f"Could not set title: {e}")
        
        # Try to find and set subtitle
        try:
            # Look for content placeholders
            for shape in slide.shapes:
                if hasattr(shape, 'text') and shape != slide.shapes.title:
                    shape.text = subtitle
                    self._safe_apply_styling(shape, style_profile, False)
                    break
        except Exception as e:
            print(f"Could not set subtitle: {e}")
    
    def _create_safe_content_slide(self, prs: Presentation, slide_data: Dict[str, Any], style_profile: Dict[str, Any]):
        """Create content slide using the safest possible approach"""
        
        # Use title and content layout
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        
        title = slide_data.get("title", "Slide Title")
        content = slide_data.get("content", "")
        
        # Set title
        try:
            if slide.shapes.title:
                slide.shapes.title.text = title
                self._safe_apply_styling(slide.shapes.title, style_profile, True)
        except Exception as e:
            print(f"Could not set slide title: {e}")
        
        # Set content
        try:
            # Format content as bullet points
            if isinstance(content, list):
                bullet_text = "\n".join(f"• {item}" for item in content)
            else:
                lines = str(content).split('\n')
                bullet_text = "\n".join(f"• {line.strip()}" for line in lines if line.strip())
            
            # Find content placeholder
            for shape in slide.shapes:
                if hasattr(shape, 'text') and shape != slide.shapes.title:
                    shape.text = bullet_text
                    self._safe_apply_styling(shape, style_profile, False)
                    break
        except Exception as e:
            print(f"Could not set slide content: {e}")
    
    def _safe_apply_styling(self, shape, style_profile: Dict[str, Any], is_title: bool):
        """Apply your template's exact styling"""
        if not hasattr(shape, 'text_frame'):
            return
            
        try:
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    try:
                        # Use Times New Roman consistently (your template font)
                        run.font.name = "Times New Roman"
                        
                        # Use 48pt font size for both title and content (your template size)
                        run.font.size = Pt(48)
                            
                    except Exception as e:
                        print(f"Could not apply font styling: {e}")
            
        except Exception as e:
            print(f"Could not apply styling: {e}")


# Create singleton
ppt_service = PPTService()
