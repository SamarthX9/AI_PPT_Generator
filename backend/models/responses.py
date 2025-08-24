from pydantic import BaseModel
from typing import List, Optional

class PPTGenerationResponse(BaseModel):
    success: bool
    download_url: Optional[str] = None
    slide_count: Optional[int] = None
    error_message: Optional[str] = None
