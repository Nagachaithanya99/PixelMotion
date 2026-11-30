
from io import BytesIO
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import settings
from app.utils.file_handler import store_generated_file
from app.services.ai_service import generate_ai_image
from app.services.background_service import remove_image_background


async def generate_composite_image(
    prompt: str,
    image_bytes: bytes
) -> dict:
    """
    Keep the original person and place them over an AI-generated background.
    """

    prompt = prompt.strip()

    # Validate prompt
    if len(prompt) < 3:
        raise HTTPException(
            status_code=400,
            detail="Please provide a background description."
        )

    if len(prompt) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Background description cannot exceed 1000 characters."
        )

    # Validate uploaded image
    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Please upload a reference photo."
        )

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image cannot exceed 10 MB."
        )

    try:
        # Step 1: Verify and normalize the uploaded image.
        with Image.open(BytesIO(image_bytes)) as uploaded_file:
            if uploaded_file.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPG, PNG, and WEBP images are supported."
                )

            uploaded_file.verify()

        # Step 2: Remove the original photo background.
        person_result = await remove_image_background(image_bytes)

        person_path = person_result["image_path"]

        # Step 3: Generate a new background without people.
        background_prompt = (
            f"Create a beautiful photorealistic background: {prompt}. "
            "Background scenery only, no people, no humans, no faces, "
            "no characters. Leave the central area visually suitable "
            "for placing a person. Professional lighting and realistic details."
        )

        background_result = await generate_ai_image(
            background_prompt
        )

        background_path = background_result["image_path"]

        # Step 4: Open the transparent person image.
        with Image.open(person_path) as person_file:
            person = ImageOps.exif_transpose(
                person_file
            ).convert("RGBA")

        # Step 5: Open the generated background.
        with Image.open(background_path) as background_file:
            background = ImageOps.exif_transpose(
                background_file
            ).convert("RGB")

        # Step 6: Match background dimensions to the person image.
        background = ImageOps.fit(
            background,
            person.size,
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5)
        ).convert("RGBA")

        # Step 7: Place the original extracted person over the background.
        background.alpha_composite(person)

        # Step 8: Convert final image to RGB.
        final_image = background.convert("RGB")

        # Step 9: Save final composition.
        output_buffer = BytesIO()

        final_image.save(
            output_buffer,
            format="JPEG",
            quality=95,
            optimize=True
        )

        final_bytes = output_buffer.getvalue()

        filename = f"{uuid4().hex}.jpg"

        stored = store_generated_file(final_bytes, filename)

        return {
            "success": True,
            "message": "AI background composition created successfully!",
            "image_filename": stored["filename"],
            "image_path": stored["path"],
            "image_url": stored["url"],
            "file_size": len(final_bytes),
            "width": final_image.width,
            "height": final_image.height,
            "format": "JPEG",
            "face_preserved": True
        }

    except HTTPException:
        raise

    except (UnidentifiedImageError, OSError) as error:
        raise HTTPException(
            status_code=400,
            detail="Unable to process the uploaded or generated image."
        ) from error
