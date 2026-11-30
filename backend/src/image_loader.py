
from pathlib import Path
import cv2
from fastapi import HTTPException


SUPPORTED_FORMATS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


def load_image(image_path: str):
    """
    Load an image using OpenCV.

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

    # Check file extension
    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format."
        )

    # Read image using OpenCV
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)

    if image is None:
        raise HTTPException(
            status_code=400,
            detail="Unable to load image."
        )

    # Convert BGR to RGB
    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    print("Image loaded successfully!")
    print(f"Image dimensions: {image.shape[1]}x{image.shape[0]}")

    return image
