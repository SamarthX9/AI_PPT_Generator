import openai
import anthropic
import google.generativeai as genai
from typing import Dict, List, Any
import json
import re

class LLMService:
    
    def __init__(self):
        self.providers = {
            "openai": self._call_openai,
            "anthropic": self._call_anthropic,
            "gemini": self._call_gemini
        }
    
    def structure_content_to_slides(self, text_content: str, guidance: str, provider: str, api_key: str) -> Dict[str, Any]:
        """Convert text content into structured slide data"""
        
        if provider not in self.providers:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        # Create the prompt
        prompt = self._create_structuring_prompt(text_content, guidance)
        
        try:
            # Call the appropriate LLM
            response = self.providers[provider](prompt, api_key)
            
            # Parse the response
            slide_structure = self._parse_llm_response(response)
            
            return slide_structure
            
        except Exception as e:
            raise Exception(f"LLM processing failed: {str(e)}")
    
    def _create_structuring_prompt(self, text_content: str, guidance: str) -> str:
        """Create a structured prompt for the LLM"""
        base_prompt = f"""Convert the following text into a structured PowerPoint presentation.

TEXT CONTENT:
{text_content}

GUIDANCE: {guidance if guidance else "Create a professional presentation"}

Please respond with a JSON structure containing:
1. A suggested number of slides (3-10 slides max)
2. For each slide, provide:
   - slide_type: "title", "content", "bullet_points", "conclusion"
   - title: Clear, concise slide title
   - content: Main content for the slide (bullet points or paragraphs)
   - notes: Optional speaker notes

Format your response as valid JSON only, no other text:

{{
  "total_slides": 5,
  "slides": [
    {{
      "slide_number": 1,
      "slide_type": "title",
      "title": "Presentation Title",
      "content": "Subtitle or main point",
      "notes": "Introduction overview"
    }}
  ]
}}"""
        return base_prompt
    
    def _call_openai(self, prompt: str, api_key: str) -> str:
        """Call OpenAI API"""
        client = openai.OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a presentation expert. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    
    def _call_anthropic(self, prompt: str, api_key: str) -> str:
        """Call Anthropic API"""
        client = anthropic.Anthropic(api_key=api_key)
        
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return response.content.text.strip()
    
    def _call_gemini(self, prompt: str, api_key: str) -> str:
        """Call Google Gemini API"""
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        response = model.generate_content(prompt)
        return response.text.strip()
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into structured data with better error handling"""
        try:
            # Clean the response more thoroughly
            cleaned_response = response.strip()
            
            # Remove markdown code blocks
            cleaned_response = re.sub(r'```json\s*', '', cleaned_response)
            cleaned_response = re.sub(r'```\s*', '', cleaned_response)
            
            # Remove any leading/trailing text that's not JSON
            # Find the first { and last }
            start_idx = cleaned_response.find('{')
            end_idx = cleaned_response.rfind('}')
            
            if start_idx != -1 and end_idx != -1:
                cleaned_response = cleaned_response[start_idx:end_idx+1]
            
            # Try to parse JSON
            slide_structure = json.loads(cleaned_response)
            
            # Validate structure
            if "slides" not in slide_structure:
                raise ValueError("Invalid response structure: missing 'slides' key")
            
            return slide_structure
            
        except json.JSONDecodeError as e:
            # If JSON parsing fails, create a fallback structure
            print(f"JSON parsing failed: {e}")
            print(f"Raw response: {response[:500]}...")
            
            # Create a simple fallback structure
            return self._create_fallback_structure(response)
            
        except Exception as e:
            print(f"General parsing error: {e}")
            return self._create_fallback_structure(response)

    def _create_fallback_structure(self, response: str) -> Dict[str, Any]:
        """Create a fallback slide structure when parsing fails"""
        # Simple text-based slide creation
        lines = response.split('\n')
        clean_lines = [line.strip() for line in lines if line.strip()]
        
        # Create basic slide structure
        slides = []
        
        # Title slide
        slides.append({
            "slide_number": 1,
            "slide_type": "title",
            "title": "Presentation Overview",
            "content": "Generated from your content",
            "notes": "Auto-generated presentation"
        })
        
        # Content slides (split content into chunks)
        content_chunks = [clean_lines[i:i+3] for i in range(0, len(clean_lines), 3)]
        
        for i, chunk in enumerate(content_chunks[:4]):  # Max 4 content slides
            slides.append({
                "slide_number": i + 2,
                "slide_type": "content",
                "title": f"Key Points {i + 1}",
                "content": "\n".join(chunk),
                "notes": f"Content section {i + 1}"
            })
        
        return {
            "total_slides": len(slides),
            "slides": slides
        }


# Create singleton
llm_service = LLMService()
