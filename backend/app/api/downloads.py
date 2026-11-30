
from fastapi import APIRouter
from fastapi.responses import Response
from app.utils.file_handler import download_media

router = APIRouter(
    prefix="/api/download",
    tags=["Downloads"]
)


@router.get("/video/{filename:path}")
async def download_video(filename: str):

    return Response(download_media(filename, "video"), media_type="video/mp4")
