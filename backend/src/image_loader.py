
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import HTTPException


def load_image(image_path: str):
    """
    Load an image based on its contents, regardless of its filename extension.

    Returns:
        image: Loaded image in RGB format.
    """

    path = Path(image_path)

    # Check whether the image exists
    if not path.exists() or not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Image not found."
        )

    try:
        with Image.open(path) as source:
            image = np.asarray(ImageOps.exif_transpose(source).convert("RGB"))
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Unable to load image."
        )

    print("Image loaded successfully!")
    print(f"Image dimensions: {image.shape[1]}x{image.shape[0]}")

    return image
