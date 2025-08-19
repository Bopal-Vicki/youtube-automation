from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Body
from fastapi.responses import JSONResponse
import os
import uuid
from typing import List, Dict, Any
import aiofiles
from PIL import Image
import io
import asyncio
from ..config import settings
from ..utils.template1 import process1

router = APIRouter()

@router.post("/processtemplate")
async def process_image(request_body: Dict[str, Any] = Body(...)) -> Dict[str, str]:
    """
    API endpoint to trigger the image generation process.
    """
    print("Received request for image generation.")
    print("Request body:", request_body)
    selected_template = request_body.get("selectedTemplate")
    
    if selected_template == "Template1":
        print("Template1 selected, calling process1")

        text = request_body.get("text")
        image_info = request_body.get("imageInfo", {})
        relative_path = image_info.get("file_path")
        filename_with_ext = image_info.get("filename", "")  # e.g., "image123.png"
        filename_without_ext = os.path.splitext(filename_with_ext)[0]

        if not text or not relative_path:
            raise HTTPException(status_code=400, detail="Missing 'text' or 'imageInfo.file_path' in request.")

        full_path = f"/root/boopalan/youtube{relative_path}"
        print(f"Using full image path: {full_path} and text: {text}")
        output_path = f"/root/boopalan/youtube/static/workspace/{filename_without_ext}.png"

        ffmpeg_cmd = [
            "ffmpeg",
            "-i", full_path,
            "-vf", "scale=1030:820",
            "-y", output_path  # or your desired intermediate path
        ]

        print("Running FFmpeg command:", " ".join(ffmpeg_cmd))
        process = await asyncio.create_subprocess_exec(
            *ffmpeg_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        print("FFmpeg processing completed successfully.")

        result = await process1(output_path, text)  # Make sure process1 accepts (file_path, text)
        return result

    if result["status"] == "success":
        print("Image generation successful, returning success response.")
        return result
    else:
        print(f"Image generation failed: {result['message']}")
        raise HTTPException(status_code=500, detail=result["message"])
