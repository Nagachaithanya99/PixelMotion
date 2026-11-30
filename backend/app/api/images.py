
from fastapi import APIRouter

router = APIRouter(
    prefix="/api/images",
    tags=["Generated Images"]
)


@router.get("/{filename:path}")
async def get_generated_image(filename: str):
    from app.utils.file_handler import download_media
    from fastapi.responses import Response
    return Response(download_media(filename), media_type="image/jpeg")
