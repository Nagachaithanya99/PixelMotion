
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.ai_service import generate_face_preserving_image


router = APIRouter(
    prefix="/api/face-generation",
    tags=["AI Face Generation"]
)


@router.post("/generate")
async def create_face_generation(
    prompt: str = Form(...),
    image: UploadFile = File(...)
):
    # Validate prompt
    prompt = prompt.strip()

    if len(prompt) < 3:
        raise HTTPException(
            status_code=400,
            detail="Prompt must contain at least 3 characters."
        )

    if len(prompt) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Prompt cannot exceed 1000 characters."
        )

    # Validate uploaded file type
    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG, and WEBP images are supported."
        )

    # Read a maximum of 10 MB plus one byte
    image_bytes = await image.read(10 * 1024 * 1024 + 1)

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image cannot exceed 10 MB."
        )

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Please upload a reference image."
        )

    try:
        result = await generate_face_preserving_image(
            prompt=prompt,
            image_bytes=image_bytes,
            image_filename=image.filename or "reference.jpg"
        )

        return {
            "success": True,
            "message": result["message"],
            "image_filename": result["image_filename"],
            "image_url": result["image_url"],
            "file_size": result["file_size"]
        }

    finally:
        await image.close()
