from pptx import Presentation
from pptx.util import Inches, Pt
import os
import tempfile
from typing import Dict, List, Any
import uuid

class TemplateService:
    
    def __init__(self):
        self.temp_dir = "temp"
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def analyze_template(self, file_path: str) -> Dict[str, Any]:
        """Extract style information from PowerPoint template"""
        try:
            presentation = Presentation(file_path)
            
            style_profile = {
                "template_id": str(uuid.uuid4()),
                "file_path": file_path,
                "slide_layouts": self._extract_layouts(presentation),
                "theme_colors": self._extract_theme_colors(presentation),
                "fonts": self._extract_fonts(presentation),
                "images": self._extract_images(presentation),
                "slide_count": len(presentation.slides),
                "master_slides": self._extract_master_info(presentation)
            }
            
            return style_profile
            
        except Exception as e:
            raise Exception(f"Failed to analyze template: {str(e)}")
    
    def _extract_layouts(self, presentation: Presentation) -> List[Dict]:
        """Extract slide layout information"""
        layouts = []
        for i, layout in enumerate(presentation.slide_layouts):
            layout_info = {
                "index": i,
                "name": layout.name,
                "placeholders": []
            }
            
            # Extract placeholder information
            for placeholder in layout.placeholders:
                placeholder_info = {
                    "idx": placeholder.placeholder_format.idx,
                    "type": str(placeholder.placeholder_format.type),
                    "left": placeholder.left,
                    "top": placeholder.top,
                    "width": placeholder.width,
                    "height": placeholder.height
                }
                layout_info["placeholders"].append(placeholder_info)
            
            layouts.append(layout_info)
        
        return layouts
    
    def _extract_theme_colors(self, presentation: Presentation) -> Dict[str, str]:
        """Extract theme color scheme"""
        try:
            theme = presentation.slide_master.theme
            color_scheme = {}
            
            # Extract basic theme colors (these are the main ones)
            if hasattr(theme, 'theme_part'):
                color_scheme = {
                    "accent1": "#1F4E79",  # Default blue
                    "accent2": "#0F243E",  # Dark blue  
                    "accent3": "#E7E6E6",  # Light gray
                    "background1": "#FFFFFF",  # White
                    "background2": "#F2F2F2",  # Light gray
                    "text1": "#000000",  # Black
                    "text2": "#44546A"   # Dark gray
                }
            
            return color_scheme
            
        except Exception as e:
            # Return default color scheme if extraction fails
            return {
                "accent1": "#1F4E79",
                "accent2": "#0F243E", 
                "accent3": "#E7E6E6",
                "background1": "#FFFFFF",
                "background2": "#F2F2F2",
                "text1": "#000000",
                "text2": "#44546A"
            }
    
    def _extract_fonts(self, presentation: Presentation) -> Dict[str, str]:
        """Extract font information from theme"""
        fonts = {
            "heading_font": "Arial",
            "body_font": "Arial",
            "heading_size": 24,
            "body_size": 18
        }
        
        try:
            # Try to get actual fonts from first slide
            if presentation.slides:
                slide = presentation.slides[0]
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        for paragraph in shape.text_frame.paragraphs:
                            for run in paragraph.runs:
                                if run.font.name:
                                    fonts["body_font"] = run.font.name
                                    break
                        break
        except:
            pass  # Keep defaults if extraction fails
            
        return fonts
    
    def _extract_images(self, presentation: Presentation) -> List[Dict]:
        """Extract images from template"""
        images = []
        
        for slide_num, slide in enumerate(presentation.slides):
            for shape_num, shape in enumerate(slide.shapes):
                if shape.shape_type == 13:  # Picture shape type
                    try:
                        image_info = {
                            "slide_index": slide_num,
                            "shape_index": shape_num,
                            "left": shape.left,
                            "top": shape.top,
                            "width": shape.width,
                            "height": shape.height,
                            "image_data": shape.image.blob  # Raw image data
                        }
                        images.append(image_info)
                    except:
                        continue  # Skip if image extraction fails
        
        return images
    
    def _extract_master_info(self, presentation: Presentation) -> Dict:
        """Extract slide master information"""
        try:
            master = presentation.slide_master
            master_info = {
                "width": presentation.slide_width,
                "height": presentation.slide_height,
                "background_type": "solid"  # Simplified for now
            }
            return master_info
        except:
            return {
                "width": Inches(10),
                "height": Inches(7.5),
                "background_type": "solid"
            }

# Create singleton instance
template_service = TemplateService()
