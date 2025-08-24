import os
import tempfile
import uuid
from fastapi import UploadFile
import shutil

class FileManager:
    
    def __init__(self):
        self.temp_dir = "temp"
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def save_uploaded_file(self, file: UploadFile) -> tuple[str, str]:
        """Save uploaded file and return (file_path, file_id)"""
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1]
        file_path = os.path.join(self.temp_dir, f"{file_id}{file_extension}")
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return file_path, file_id
    
    def cleanup_file(self, file_path: str):
        """Remove temporary file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except:
            pass  # Ignore cleanup errors

# Create singleton
file_manager = FileManager()
