
from fastapi import APIRouter

from app.services.video_service import (
    get_video_info,
    delete_generated_video,
    list_generated_videos
)

router = APIRouter(
    prefix="/api/videos",
    tags=["Video Management"]
)


@router.get("/")
async def get_all_videos():
    """Get all generated videos."""

    videos = list_generated_videos()

    return {
        "success": True,
        "total_videos": len(videos),
        "videos": videos
    }


@router.get("/{filename}")
async def get_video_details(filename: str):
    """Get information about one video."""

    video = get_video_info(filename)

    return {
        "success": True,
        "video": video
    }


@router.delete("/{filename}")
async def remove_video(filename: str):
    """Delete a generated video."""

    result = delete_generated_video(filename)

    return result
