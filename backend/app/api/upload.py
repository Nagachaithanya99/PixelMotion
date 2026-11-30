
from fastapi import APIRouter, UploadFile, File

from app.services.image_service import process_image_upload
from app.models.schemas import ImageUploadResponse


router = APIRouter(
    prefix="/api/upload",
    tags=["Image Upload"]
)


@router.post("/", response_model=ImageUploadResponse)
async def upload_image(
    file: UploadFile = File(...)
):
    """
    Upload and process a user image.
    """

    result = await process_image_upload(file)

    return {
        "message": result["message"],
        "filename": result["filename"],
        "file_path": result["file_path"],
        "file_size": result["file_size"]
    }
