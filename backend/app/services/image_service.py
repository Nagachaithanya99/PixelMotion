
from fastapi import UploadFile, HTTPException
from io import BytesIO
from PIL import Image, ImageOps

from app.core.security import validate_image_file
from app.utils.file_handler import save_uploaded_file, delete_file


async def process_image_upload(file: UploadFile) -> dict:
    """
    Complete image upload and validation workflow.
    """

    # Check file details
    content_type = file.content_type or ""
    filename = file.filename or ""

    # Read image content to check its size
    content = await file.read()

    file_size = len(content)

    # Validate filename, content type and size
    validate_image_file(
        filename=filename,
        content_type=content_type,
        file_size=file_size
    )

    # Reset file position so the storage function can read it
    await file.seek(0)

    saved_file = None
    try:
        with Image.open(BytesIO(content)) as image:
            image_format = image.format
            if image_format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(status_code=400, detail="Unsupported image format.")
            image.verify()
        with Image.open(BytesIO(content)) as image:
            width, height = ImageOps.exif_transpose(image).size
            if not width or not height or width * height > 40_000_000:
                raise HTTPException(status_code=400, detail="Image resolution is too large.")
        saved_file = await save_uploaded_file(file)

        return {
            "success": True,
            "message": "Image uploaded successfully!",
            "filename": saved_file["filename"],
            "original_filename": saved_file["original_filename"],
            "file_path": saved_file["file_path"],
            "file_size": saved_file["file_size"],
            "width": width,
            "height": height,
            "format": image_format
        }

    except Exception:
        # Remove invalid image from storage
        if saved_file:
            delete_file(saved_file["file_path"])
        raise
