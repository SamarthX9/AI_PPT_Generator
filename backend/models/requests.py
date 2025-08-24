from pydantic import BaseModel
from typing import Optional

class PPTGenerationRequest(BaseModel):
    text_content: str
    guidance: Optional[str] = None
    llm_provider: str  # "openai", "anthropic", "gemini"
    api_key: str

class TemplateUploadResponse(BaseModel):
    template_id: str
    message: str
