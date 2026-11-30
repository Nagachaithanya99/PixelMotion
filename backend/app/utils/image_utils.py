
from pathlib import Path
from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import HTTPException


ALLOWED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP"
}


def validate_image(image_path: str) -> dict:
    """
    Validate an image and return its information.
    """

    path = Path(image_path)

    if not path.exists() or not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Image file not found."
        )

    try:
        # Verify image structure
        with Image.open(path) as image:
            image_format = image.format

            if image_format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported image format."
                )

            image.verify()

        # Reopen image after verification
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image)

            width, height = image.size

            if width <= 0 or height <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid image dimensions."
                )

            if width * height > 40_000_000:
                raise HTTPException(
                    status_code=400,
                    detail="Image resolution is too large."
                )

            return {
                "valid": True,
                "format": image_format,
                "width": width,
                "height": height,
                "mode": image.mode
            }

    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        )

    except OSError:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the image."
        )


def convert_to_rgb(image_path: str) -> Image.Image:
    """
    Open an image, correct orientation and convert it to RGB.
    """

    try:
        with Image.open(image_path) as image:
            image = ImageOps.exif_transpose(image)
            return image.convert("RGB")

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Unable to process the image."
        )
