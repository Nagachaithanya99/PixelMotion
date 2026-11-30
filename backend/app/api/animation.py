
from fastapi import APIRouter
from fastapi.concurrency import run_in_threadpool

from app.services.animation_service import generate_animation
from app.models.schemas import AnimationRequest

router = APIRouter(
    prefix="/api/animation",
    tags=["Photo Animation"]
)


@router.post("/generate")
async def create_animation(request: AnimationRequest):

    result = await run_in_threadpool(
        generate_animation,
        filename=request.filename,
        duration=request.duration,
        cell_size=request.cell_size,
        animation_style=request.animation_style,
        movement_speed=request.movement_speed,
        background_color=request.background_color
    )

    return {
        "success": True,
        "message": result["message"],
        "source_image": result["source_image"],
        "video_filename": result["video_filename"],
        "video_path": result["video_path"],
        "video_url": result["video_url"],
        "duration": result["duration"],
        "total_particles": result["total_particles"],
        "animation_style": request.animation_style
    }
