
import asyncio
import threading

from io import BytesIO
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import settings
from app.utils.file_handler import store_generated_file


# Human segmentation model
_rembg_session = None

# Prevent multiple simultaneous model initializations.
_session_lock = threading.Lock()


def _get_rembg_session():
    global _rembg_session

    # Load ONNX Runtime only when background removal is first requested.
    from rembg import new_session

    if _rembg_session is None:
        with _session_lock:
            if _rembg_session is None:
                _rembg_session = new_session(
                    "u2net_human_seg"
                )

    return _rembg_session


def _remove_background_sync(image_bytes: bytes) -> dict:
    try:
        from rembg import remove

        # Step 1: Load human segmentation model.
        session = _get_rembg_session()

        # Step 2: Remove image background.
        output_bytes = remove(
            image_bytes,
            session=session
        )

        # Step 3: Verify generated image.
        with Image.open(BytesIO(output_bytes)) as image:
            image.verify()

        # Step 4: Convert output to transparent RGBA.
        with Image.open(BytesIO(output_bytes)) as image:
            result_image = ImageOps.exif_transpose(
                image
            ).convert("RGBA")

        # Step 5: Save transparent PNG in memory.
        output_buffer = BytesIO()

        result_image.save(
            output_buffer,
            format="PNG",
            optimize=True
        )

        final_bytes = output_buffer.getvalue()

        # Step 6: Create output filename.
        filename = f"{uuid4().hex}.png"

        stored = store_generated_file(final_bytes, filename)

        return {
            "success": True,
            "message": "Human background removed successfully!",
            "image_filename": stored["filename"],
            "image_path": stored["path"],
            "file_size": len(final_bytes),
            "image_url": stored["url"],
            "format": "PNG",
            "background_removed": True
        }

    except (UnidentifiedImageError, OSError) as error:
        raise HTTPException(
            status_code=400,
            detail="Unable to process the uploaded image."
        ) from error

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Background removal failed. Please try another image."
        ) from error


async def remove_image_background(image_bytes: bytes) -> dict:
    """Remove the background from an uploaded image."""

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

    try:
        # Step 1: Validate uploaded image.
        with Image.open(BytesIO(image_bytes)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPG, PNG, and WEBP images are supported."
                )

            image.verify()

    except HTTPException:
        raise

    except (UnidentifiedImageError, OSError) as error:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        ) from error

    # Step 2: Run CPU-intensive processing outside the event loop.
    return await asyncio.to_thread(
        _remove_background_sync,
        image_bytes
    )
