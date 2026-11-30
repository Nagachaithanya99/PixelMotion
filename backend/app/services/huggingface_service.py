
import asyncio
from uuid import uuid4
from io import BytesIO

from fastapi import HTTPException
from huggingface_hub import InferenceClient
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import settings
from app.utils.file_handler import store_generated_file


# --------------------------------------------------
# IMAGE SAVING HELPER
# --------------------------------------------------

def save_generated_image(image: Image.Image, prefix: str = "hf") -> dict:

    filename = f"{prefix}_{uuid4().hex}.jpg"

    image = ImageOps.exif_transpose(image).convert("RGB")
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=95)
    stored = store_generated_file(buffer.getvalue(), filename)

    return {
        "success": True,
        "image_filename": stored["filename"],
        "image_path": stored["path"],
        "image_url": stored["url"],
        "file_size": stored["file_size"]
    }


# --------------------------------------------------
# HUGGING FACE CLIENT
# --------------------------------------------------

def get_huggingface_client():

    if not settings.HUGGINGFACE_API_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="Hugging Face API token is not configured."
        )

    return InferenceClient(
        provider="auto",
        api_key=settings.HUGGINGFACE_API_TOKEN,
        timeout=180
    )


# --------------------------------------------------
# TEXT-TO-IMAGE GENERATION
# --------------------------------------------------

def _generate_image_sync(prompt: str) -> dict:

    try:

        client = get_huggingface_client()

        image = client.text_to_image(
            prompt=prompt,
            model=settings.HUGGINGFACE_IMAGE_MODEL
        )

        if not isinstance(image, Image.Image):
            raise HTTPException(
                status_code=502,
                detail="Hugging Face returned an invalid image."
            )

        result = save_generated_image(image)

        result["message"] = (
            "Image generated successfully using Hugging Face."
        )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Hugging Face image generation failed: {str(error)}"
        )


async def generate_huggingface_image(prompt: str) -> dict:

    prompt = prompt.strip()

    if len(prompt) < 3 or len(prompt) > 2048:
        raise HTTPException(
            status_code=400,
            detail="Prompt must contain between 3 and 2048 characters."
        )

    return await asyncio.to_thread(
        _generate_image_sync,
        prompt
    )


# --------------------------------------------------
# REFERENCE IMAGE GENERATION
# --------------------------------------------------

def _generate_reference_image_sync(
    prompt: str,
    image_bytes: bytes
) -> dict:

    model = getattr(
        settings,
        "HUGGINGFACE_IMAGE_TO_IMAGE_MODEL",
        ""
    )

    if not model:
        raise HTTPException(
            status_code=500,
            detail=(
                "Hugging Face image-to-image model is not configured."
            )
        )

    try:

        client = get_huggingface_client()

        with Image.open(BytesIO(image_bytes)) as uploaded:

            if uploaded.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported reference image format."
                )

            uploaded.verify()

        with Image.open(BytesIO(image_bytes)) as uploaded:

            reference_image = ImageOps.exif_transpose(
                uploaded
            ).convert("RGB")

            reference_image.thumbnail((1024, 1024))

        generated_image = client.image_to_image(
            image=reference_image,
            prompt=prompt,
            model=model
        )

        if not isinstance(generated_image, Image.Image):
            raise HTTPException(
                status_code=502,
                detail="Hugging Face returned an invalid edited image."
            )

        result = save_generated_image(
            generated_image,
            prefix="hf_reference"
        )

        result["message"] = (
            "Reference-based image generated successfully using Hugging Face."
        )

        return result

    except HTTPException:
        raise

    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="The reference image is invalid."
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=(
                "Hugging Face reference-image generation failed: "
                f"{str(error)}"
            )
        )


async def generate_huggingface_reference_image(
    prompt: str,
    image_bytes: bytes
) -> dict:

    prompt = prompt.strip()

    if len(prompt) < 3 or len(prompt) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Prompt must contain between 3 and 1000 characters."
        )

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Reference image is empty."
        )

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Reference image cannot exceed 10 MB."
        )

    return await asyncio.to_thread(
        _generate_reference_image_sync,
        prompt,
        image_bytes
    )
