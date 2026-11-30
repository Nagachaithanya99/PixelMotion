
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.background_service import remove_image_background


router = APIRouter(
    prefix="/api/background-removal",
    tags=["AI Background Removal"]
)


@router.post("/remove")
async def remove_background(
    image: UploadFile = File(...)
):
    """Remove the background from an uploaded image."""

    # Validate image format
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

        # Validate empty upload
        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Please upload an image."
            )

        # Validate file size
        if len(image_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Image cannot exceed 10 MB."
            )

        # Remove background
        result = await remove_image_background(
            image_bytes
        )

        return {
            "success": True,
            "message": result["message"],
            "image_filename": result["image_filename"],
            "image_url": result["image_url"],
            "file_size": result["file_size"],
            "format": result["format"],
            "background_removed": result["background_removed"]
        }

    finally:
        await image.close()
