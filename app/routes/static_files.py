from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os
from typing import Optional

router = APIRouter()

@router.get("/files/{directory}/{filename}")
async def serve_file(directory: str, filename: str):
    """Serve files from specific directories"""
    
    allowed_directories = ["html", "css", "js", "img", "audio", "workspace", "uploads"]
    
    if directory not in allowed_directories:
        raise HTTPException(status_code=404, detail="Directory not found")
    
    file_path = os.path.join("static", directory, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path)

@router.get("/files/{directory}")
async def list_files(directory: str):
    """List files in a specific directory"""
    
    allowed_directories = ["html", "css", "js", "img", "audio", "workspace", "uploads"]
    
    if directory not in allowed_directories:
        raise HTTPException(status_code=404, detail="Directory not found")
    
    dir_path = os.path.join("static", directory)
    
    if not os.path.exists(dir_path):
        raise HTTPException(status_code=404, detail="Directory not found")
    
    try:
        files = []
        for filename in os.listdir(dir_path):
            file_path = os.path.join(dir_path, filename)
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                files.append({
                    "filename": filename,
                    "file_path": f"/static/{directory}/{filename}",
                    "file_size": stat.st_size,
                    "created_at": stat.st_ctime
                })
        
        return {"directory": directory, "files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")
