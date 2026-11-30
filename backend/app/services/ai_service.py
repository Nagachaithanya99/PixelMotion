
import base64
import binascii
from io import BytesIO
from uuid import uuid4

import cv2
import numpy as np
import httpx

from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import HTTPException

from app.core.config import settings
from app.utils.file_handler import store_generated_file


# ==================================================
# CLOUDFLARE ERROR HANDLING
# ==================================================

def check_cloudflare_response(response, feature_name: str):
    """Convert Cloudflare API errors into useful HTTP responses."""

    try:
        data = response.json()
    except ValueError:
        data = {}

    errors = data.get("errors", [])

    message = (
        errors[0].get("message", "Cloudflare request failed.")
        if errors
        else "Cloudflare request failed."
    )

    message_lower = message.lower()

    quota_keywords = [
        "used up your daily free allocation",
        "daily free allocation",
        "workers paid plan",
        "quota exceeded",
        "daily limit"
    ]

    quota_exceeded = any(
        keyword in message_lower
        for keyword in quota_keywords
    )

    if response.status_code == 429 or quota_exceeded:
        raise HTTPException(
            status_code=429,
            detail=(
                f"{feature_name} is temporarily unavailable "
                "because your Cloudflare AI allocation has "
                "been exhausted. Please check your Cloudflare usage."
            )
        )

    if response.is_error or data.get("success") is False:

        if response.status_code >= 500:
            raise HTTPException(
                status_code=503,
                detail="Cloudflare AI service is temporarily unavailable."
            )

        raise HTTPException(
            status_code=502,
            detail=f"{feature_name} failed: {message}"
        )


# ==================================================
# FACE DETECTION
# ==================================================

def detect_face(original_image: Image.Image):
    """Detect frontal and profile faces using Haar Cascades."""

    image_array = np.array(original_image)

    cv_image = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2BGR
    )

    gray_image = cv2.cvtColor(
        cv_image,
        cv2.COLOR_BGR2GRAY
    )

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced_image = clahe.apply(gray_image)

    cascade_files = [
        "haarcascade_frontalface_default.xml",
        "haarcascade_frontalface_alt2.xml",
        "haarcascade_frontalface_alt.xml",
        "haarcascade_profileface.xml"
    ]

    detected_faces = []

    image_width = original_image.width

    for cascade_file in cascade_files:

        cascade_path = cv2.data.haarcascades + cascade_file

        face_cascade = cv2.CascadeClassifier(cascade_path)

        if face_cascade.empty():
            continue

        flip_options = [False]

        if "profileface" in cascade_file:
            flip_options.append(True)

        for detection_image in [gray_image, enhanced_image]:

            for flip_image in flip_options:

                current_image = detection_image

                if flip_image:
                    current_image = cv2.flip(
                        detection_image,
                        1
                    )

                for scale in [1, 2, 3]:

                    if scale == 1:
                        resized = current_image
                    else:
                        resized = cv2.resize(
                            current_image,
                            None,
                            fx=scale,
                            fy=scale,
                            interpolation=cv2.INTER_CUBIC
                        )

                    faces = face_cascade.detectMultiScale(
                        resized,
                        scaleFactor=1.05,
                        minNeighbors=3,
                        minSize=(25, 25)
                    )

                    for face in faces:

                        x, y, w, h = face

                        x = int(x / scale)
                        y = int(y / scale)
                        w = int(w / scale)
                        h = int(h / scale)

                        if flip_image:
                            x = image_width - (x + w)

                        detected_faces.append((x, y, w, h))

    if not detected_faces:
        return None

    unique_faces = []

    for face in detected_faces:

        x, y, w, h = face
        duplicate = False

        for existing in unique_faces:

            ex, ey, ew, eh = existing

            overlap_x = max(
                0,
                min(x + w, ex + ew) - max(x, ex)
            )

            overlap_y = max(
                0,
                min(y + h, ey + eh) - max(y, ey)
            )

            intersection = overlap_x * overlap_y

            smaller_area = min(w * h, ew * eh)

            if smaller_area > 0:

                overlap_ratio = intersection / smaller_area

                if overlap_ratio > 0.65:
                    duplicate = True
                    break

        if not duplicate:
            unique_faces.append(face)

    return max(
        unique_faces,
        key=lambda face: face[2] * face[3]
    )


# ==================================================
# CLOUDFLARE TEXT-TO-IMAGE
# ==================================================

async def generate_cloudflare_ai_image(prompt: str) -> dict:
    """Generate an image using Cloudflare Workers AI."""

    if not settings.CLOUDFLARE_ACCOUNT_ID:
        raise HTTPException(
            status_code=500,
            detail="Cloudflare Account ID is not configured."
        )

    if not settings.CLOUDFLARE_API_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="Cloudflare API token is not configured."
        )

    prompt = prompt.strip()

    if len(prompt) < 3 or len(prompt) > 2048:
        raise HTTPException(
            status_code=400,
            detail="Prompt must contain between 3 and 2048 characters."
        )

    api_url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{settings.CLOUDFLARE_ACCOUNT_ID}/ai/run/"
        f"{settings.CLOUDFLARE_IMAGE_MODEL}"
    )

    headers = {
        "Authorization": f"Bearer {settings.CLOUDFLARE_API_TOKEN}"
    }

    try:

        async with httpx.AsyncClient(timeout=180.0) as client:

            response = await client.post(
                api_url,
                headers=headers,
                json={
                    "prompt": prompt,
                    "steps": 4
                }
            )

        check_cloudflare_response(response, "AI image generation")

        try:
            response_data = response.json()
        except ValueError:
            raise HTTPException(
                status_code=502,
                detail="Cloudflare returned an invalid response."
            )

        image_base64 = (
            response_data.get("result") or {}
        ).get("image")

        if not isinstance(image_base64, str) or not image_base64:
            raise HTTPException(
                status_code=502,
                detail="Generated image data was not found."
            )

        try:

            image_bytes = base64.b64decode(
                image_base64,
                validate=True
            )

            with Image.open(BytesIO(image_bytes)) as image:

                if image.format not in {"JPEG", "PNG", "WEBP"}:
                    raise HTTPException(
                        status_code=502,
                        detail="Unsupported generated image format."
                    )

                image.verify()

            with Image.open(BytesIO(image_bytes)) as image:

                image = ImageOps.exif_transpose(image).convert("RGB")

                output = BytesIO()

                image.save(
                    output,
                    format="JPEG",
                    quality=95
                )

                final_bytes = output.getvalue()

        except (
            ValueError,
            binascii.Error,
            UnidentifiedImageError
        ):
            raise HTTPException(
                status_code=502,
                detail="Cloudflare returned invalid image data."
            )

        filename = f"{uuid4().hex}.jpg"

        stored = store_generated_file(final_bytes, filename)

        return {
            "success": True,
            "message": "AI image generated successfully using Cloudflare!",
            "image_filename": stored["filename"],
            "image_path": stored["path"],
            "file_size": len(final_bytes),
            "image_url": stored["url"]
        }

    except HTTPException:
        raise

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Cloudflare image generation timed out."
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to Cloudflare."
        )

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Unable to save generated image."
        )


# ==================================================
# AI IMAGE PROVIDER
# ==================================================

async def generate_ai_image(prompt: str) -> dict:
    """Generate images using Cloudflare only."""

    if settings.AI_IMAGE_PROVIDER.strip().lower() != "cloudflare":
        raise HTTPException(
            status_code=500,
            detail="Only the Cloudflare AI provider is supported."
        )

    return await generate_cloudflare_ai_image(prompt)


# ==================================================
# FACE-PRESERVING IMAGE GENERATION
# ==================================================

async def generate_face_preserving_image(
    prompt: str,
    image_bytes: bytes,
    image_filename: str
) -> dict:
    """Generate a reference-based image using Cloudflare."""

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
            detail="Image cannot exceed 10 MB."
        )

    if settings.AI_IMAGE_PROVIDER.strip().lower() != "cloudflare":
        raise HTTPException(
            status_code=500,
            detail="Only the Cloudflare AI provider is supported."
        )

    if not settings.CLOUDFLARE_ACCOUNT_ID:
        raise HTTPException(
            status_code=500,
            detail="Cloudflare Account ID is not configured."
        )

    if not settings.CLOUDFLARE_API_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="Cloudflare API token is not configured."
        )

    # Validate and prepare uploaded image.

    try:

        with Image.open(BytesIO(image_bytes)) as uploaded:

            if uploaded.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported image format."
                )

            uploaded.verify()

        with Image.open(BytesIO(image_bytes)) as uploaded:

            uploaded = ImageOps.exif_transpose(uploaded)
            original_image = uploaded.convert("RGB")

            full_image = original_image.copy()
            full_image.thumbnail((511, 511))

            full_buffer = BytesIO()

            full_image.save(
                full_buffer,
                format="JPEG",
                quality=92
            )

            full_reference_bytes = full_buffer.getvalue()

            detected_face = detect_face(original_image)

            if detected_face is None:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "No face detected. Please upload "
                        "a clear photo with a visible face."
                    )
                )

            x, y, w, h = detected_face

            padding_x = int(w * 0.6)
            padding_y = int(h * 0.8)

            left = max(0, x - padding_x)
            top = max(0, y - padding_y)

            right = min(
                original_image.width,
                x + w + padding_x
            )

            bottom = min(
                original_image.height,
                y + h + padding_y
            )

            face_crop = original_image.crop(
                (left, top, right, bottom)
            )

            face_crop.thumbnail((511, 511))

            face_buffer = BytesIO()

            face_crop.save(
                face_buffer,
                format="JPEG",
                quality=95
            )

            face_reference_bytes = face_buffer.getvalue()

    except HTTPException:
        raise

    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        )

    except OSError:
        raise HTTPException(
            status_code=400,
            detail="Unable to process the uploaded image."
        )

    # Cloudflare reference-image generation.

    api_url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{settings.CLOUDFLARE_ACCOUNT_ID}/ai/run/"
        "@cf/black-forest-labs/flux-2-klein-9b"
    )

    headers = {
        "Authorization": f"Bearer {settings.CLOUDFLARE_API_TOKEN}"
    }

    enhanced_prompt = (
        "Use the supplied reference photographs as the identity "
        "reference for the main person. Preserve the person's "
        "recognizable facial structure, face shape, eyes, nose, "
        "mouth, skin tone, and existing hair and facial hair. "
        "Do not invent grey hair, a beard, or other physical "
        "features that are not visible in the references. "
        "Do not change the person's identity. "
        "Apply the requested clothing, pose, lighting, and "
        "environment while keeping the person recognizable. "
        "Creative direction: "
        + prompt
    )

    form_data = {
        "prompt": enhanced_prompt,
        "width": "1024",
        "height": "1024",
        "guidance": "4"
    }

    files = {
        "input_image_0": (
            "full_reference.jpg",
            full_reference_bytes,
            "image/jpeg"
        ),
        "input_image_1": (
            "face_reference.jpg",
            face_reference_bytes,
            "image/jpeg"
        )
    }

    try:

        async with httpx.AsyncClient(timeout=240.0) as client:

            response = await client.post(
                api_url,
                headers=headers,
                data=form_data,
                files=files
            )

        check_cloudflare_response(response, "AI Face Generation")

        try:
            response_data = response.json()
        except ValueError:
            raise HTTPException(
                status_code=502,
                detail="Cloudflare returned an invalid response."
            )

        result = response_data.get("result") or {}
        generated_base64 = result.get("image")

        if not isinstance(generated_base64, str) or not generated_base64:
            raise HTTPException(
                status_code=502,
                detail="Cloudflare did not return generated image data."
            )

        try:

            generated_bytes = base64.b64decode(
                generated_base64,
                validate=True
            )

            with Image.open(BytesIO(generated_bytes)) as image:

                if image.format not in {"JPEG", "PNG", "WEBP"}:
                    raise HTTPException(
                        status_code=502,
                        detail="Unsupported generated image format."
                    )

                image.verify()

            with Image.open(BytesIO(generated_bytes)) as image:

                image = ImageOps.exif_transpose(image).convert("RGB")

                output = BytesIO()

                image.save(
                    output,
                    format="JPEG",
                    quality=95
                )

                final_bytes = output.getvalue()

        except (
            ValueError,
            binascii.Error,
            UnidentifiedImageError
        ):
            raise HTTPException(
                status_code=502,
                detail="Generated image data is invalid."
            )

        filename = f"{uuid4().hex}.jpg"

        stored = store_generated_file(final_bytes, filename)

        return {
            "success": True,
            "message": "Reference-based AI image generated successfully!",
            "image_filename": stored["filename"],
            "image_path": stored["path"],
            "file_size": len(final_bytes),
            "image_url": stored["url"],
            "reference_filename": image_filename
        }

    except HTTPException:
        raise

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Cloudflare face generation timed out."
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to Cloudflare."
        )
