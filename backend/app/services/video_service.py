
from pathlib import Path

from fastapi import HTTPException

from app.core.config import settings


def get_video_info(filename: str) -> dict:
    """Return information about a generated video."""

    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid video filename."
        )

    if Path(filename).suffix.lower() != ".mp4":
        raise HTTPException(
            status_code=400,
            detail="Only MP4 videos are supported."
        )

    video_path = settings.GENERATED_VIDEOS_DIR / filename

    if not video_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Video not found."
        )

    return {
        "filename": filename,
        "file_path": str(video_path),
        "file_size": video_path.stat().st_size,
        "format": "MP4"
    }


def delete_generated_video(filename: str) -> dict:
    """Delete a generated video."""

    video_info = get_video_info(filename)
    video_path = Path(video_info["file_path"])

    try:
        video_path.unlink()

        return {
            "success": True,
            "message": "Video deleted successfully!",
            "filename": filename
        }

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete video."
        )


def list_generated_videos() -> list:
    """Return all generated MP4 videos."""

    video_directory = settings.GENERATED_VIDEOS_DIR

    videos = []

    for video_path in video_directory.glob("*.mp4"):
        if video_path.is_file():
            videos.append({
                "filename": video_path.name,
                "file_size": video_path.stat().st_size,
                "format": "MP4"
            })

    return videos
