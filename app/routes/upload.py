from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
import os
import uuid
from typing import List
import aiofiles
from PIL import Image
import io
from ..config import settings
#from ..utils.image_processing import ImageProcessor

router = APIRouter()
#image_processor = ImageProcessor()

def validate_file_extension(filename: str) -> bool:
    """Validate file extension"""
    if not filename:
        return False
    extension = filename.split('.')[-1].lower()
    return extension in settings.allowed_extensions_list

def validate_file_size(file_size: int) -> bool:
    """Validate file size"""
    return file_size <= settings.max_file_size

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    #Upload a single image file
    
    # Validate file extension
    if not validate_file_extension(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(settings.allowed_extensions_list)}"
        )
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if not validate_file_size(len(content)):
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {settings.max_file_size / 1024 / 1024:.1f}MB"
        )
    
    # Validate that it's actually an image
    try:
        image = Image.open(io.BytesIO(content))
        image.verify()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image file")
    
    # Generate unique filename
    file_extension = file.filename.split('.')[-1].lower()
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(settings.upload_dir, unique_filename)
    
    # Save file
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)

        return JSONResponse(
            status_code=200,
            content={
                "message": "File uploaded successfully",
                "filename": unique_filename,
                "original_filename": file.filename,
                "file_path": f"/static/uploads/{unique_filename}",
                "file_size": len(content)
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

@router.post("/upload/multiple")
async def upload_multiple_files(files: List[UploadFile] = File(...)):
    """Upload multiple image files"""
    
    if len(files) > 10:  # Limit to 10 files per request
        raise HTTPException(status_code=400, detail="Too many files. Maximum 10 files per request")
    
    results = []
    
    for file in files:
        try:
            # Validate file extension
            if not validate_file_extension(file.filename):
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "error": f"Invalid file type. Allowed types: {', '.join(settings.allowed_extensions_list)}"
                })
                continue
            
            # Read file content
            content = await file.read()
            
            # Validate file size
            if not validate_file_size(len(content)):
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "error": f"File too large. Maximum size: {settings.max_file_size / 1024 / 1024:.1f}MB"
                })
                continue
            
            # Validate that it's actually an image
            try:
                image = Image.open(io.BytesIO(content))
                image.verify()
            except Exception:
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "error": "Invalid image file"
                })
                continue
            
            # Generate unique filename
            file_extension = file.filename.split('.')[-1].lower()
            unique_filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = os.path.join(settings.upload_dir, unique_filename)
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(content)
            
            # Get image info
            image_info = image_processor.get_image_info(file_path)
            
            results.append({
                "filename": file.filename,
                "status": "success",
                "unique_filename": unique_filename,
                "file_path": f"/static/uploads/{unique_filename}",
                "file_size": len(content),
                "image_info": image_info
            })
            
        except Exception as e:
            results.append({
                "filename": file.filename,
                "status": "error",
                "error": str(e)
            })
    
    return JSONResponse(
        status_code=200,
        content={
            "message": f"Processed {len(files)} files",
            "results": results
        }
    )

@router.delete("/upload/{filename}")
async def delete_uploaded_file(filename: str):
    """Delete an uploaded file"""
    
    file_path = os.path.join(settings.upload_dir, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        os.remove(file_path)
        return {"message": f"File {filename} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")

@router.get("/uploads")
async def list_uploaded_files():
    """List all uploaded files"""
    
    try:
        files = []
        for filename in os.listdir(settings.upload_dir):
            file_path = os.path.join(settings.upload_dir, filename)
            if os.path.isfile(file_path):
                stat = os.stat(file_path)
                files.append({
                    "filename": filename,
                    "file_path": f"/static/uploads/{filename}",
                    "file_size": stat.st_size,
                    "created_at": stat.st_ctime
                })
        
        return {"files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")
