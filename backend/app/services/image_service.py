
from fastapi import UploadFile, HTTPException
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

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

    # Validate the safe filename and upload size. The image type itself is
    # verified from its bytes below because MIME types and extensions vary.
    validate_image_file(
        filename=filename,
        content_type=content_type,
        file_size=file_size
    )

    saved_file = None
    try:
        with Image.open(BytesIO(content)) as image:
            image_format = image.format
            image.verify()
        with Image.open(BytesIO(content)) as image:
            normalized_image = ImageOps.exif_transpose(image).convert("RGBA")
            width, height = normalized_image.size
            if not width or not height or width * height > 40_000_000:
                raise HTTPException(status_code=400, detail="Image resolution is too large.")

            normalized_buffer = BytesIO()
            normalized_image.save(normalized_buffer, format="PNG", optimize=True)
            normalized_content = normalized_buffer.getvalue()

        saved_file = await save_uploaded_file(
            file,
            content=normalized_content,
            filename=f"{Path(filename).stem or 'image'}.png",
        )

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

    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid image.")
    except Exception:
        # Remove invalid image from storage
        if saved_file:
            delete_file(saved_file["file_path"])
        raise
