
from pathlib import Path
from uuid import uuid4
from fastapi import UploadFile, HTTPException

from app.core.config import settings
import cloudinary
import cloudinary.uploader


def _configure_cloudinary():
    if not all((settings.CLOUDINARY_CLOUD_NAME, settings.CLOUDINARY_API_KEY, settings.CLOUDINARY_API_SECRET)):
        raise HTTPException(status_code=503, detail="Cloudinary storage is not configured.")
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True,
    )


def upload_media(content: bytes, filename: str, resource_type: str = "image") -> dict:
    _configure_cloudinary()
    try:
        result = cloudinary.uploader.upload(
            content,
            public_id=Path(filename).stem,
            folder=settings.CLOUDINARY_FOLDER,
            resource_type=resource_type,
            overwrite=True,
            filename=filename,
            use_filename=False,
        )
        return {"filename": result["public_id"], "url": result["secure_url"], "file_size": result.get("bytes", len(content))}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=502, detail=f"Cloudinary upload failed: {error}")


def download_media(public_id: str, resource_type: str = "image") -> bytes:
    _configure_cloudinary()
    try:
        url, _ = cloudinary.utils.cloudinary_url(public_id, resource_type=resource_type, secure=True, sign_url=True)
        import httpx
        response = httpx.get(url, timeout=60.0)
        response.raise_for_status()
        return response.content
    except Exception as error:
        raise HTTPException(status_code=404, detail=f"Cloudinary media could not be retrieved: {error}")


def store_generated_file(content: bytes, filename: str, resource_type: str = "image") -> dict:
    """Keep a temporary processing copy and persist the deliverable in Cloudinary."""
    directory = settings.GENERATED_IMAGES_DIR if resource_type == "image" else settings.GENERATED_VIDEOS_DIR
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    path.write_bytes(content)
    try:
        stored = upload_media(content, filename, resource_type)
        return {**stored, "path": str(path)}
    except Exception:
        path.unlink(missing_ok=True)
        raise


async def save_uploaded_file(
    file: UploadFile,
    *,
    content: bytes | None = None,
    filename: str | None = None,
) -> dict:
    """
    Save an uploaded file with a unique filename.
    """

    # Get original extension
    original_name = Path(file.filename or "").name
    storage_name = Path(filename or original_name).name
    extension = Path(storage_name).suffix.lower()

    if not original_name or not storage_name or not extension:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    # Generate unique filename
    unique_filename = f"{uuid4().hex}{extension}"

    # Read file content
    if content is None:
        content = await file.read()

    # Check file size
    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 10 MB."
        )

    try:
        stored = upload_media(content, unique_filename)
    except HTTPException:
        raise

    finally:
        await file.close()

    return {
        "filename": stored["filename"],
        "original_filename": original_name,
        "file_path": stored["url"],
        "file_size": stored["file_size"]
    }


def delete_file(file_path: str) -> bool:
    """
    Delete a file from the upload storage folder.
    """

    if file_path.startswith(("http://", "https://")):
        return True
    try:
        upload_dir = settings.UPLOAD_DIR.resolve()
        target = Path(file_path).resolve()

        # Prevent deleting files outside upload storage
        if not target.is_relative_to(upload_dir):
            raise ValueError("Invalid file location.")

        if target.is_file():
            target.unlink()
            return True

        return False

    except OSError:
        return False
