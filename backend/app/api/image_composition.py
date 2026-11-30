
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.composition_service import generate_composite_image


router = APIRouter(
    prefix="/api/image-composition",
    tags=["AI Image Composition"]
)


@router.post("/generate")
async def create_image_composition(
    prompt: str = Form(...),
    image: UploadFile = File(...)
):
    """
    Preserve the original person and generate a new AI background.
    """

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

    # Validate uploaded image type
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

    try:
        # Read maximum 10 MB plus one byte
        image_bytes = await image.read(
            10 * 1024 * 1024 + 1
        )

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Please upload an image."
            )

        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Image cannot exceed 10 MB."
            )

        # Generate composition
        result = await generate_composite_image(
            prompt=prompt,
            image_bytes=image_bytes
        )

        return {
            "success": True,
            "message": result["message"],
            "image_filename": result["image_filename"],
            "image_url": result["image_url"],
            "file_size": result["file_size"],
            "width": result["width"],
            "height": result["height"],
            "format": result["format"],
            "face_preserved": result["face_preserved"]
        }

    finally:
        await image.close()
