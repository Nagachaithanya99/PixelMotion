
from pathlib import Path
from uuid import uuid4

import cv2
from fastapi import HTTPException

from app.core.config import settings
from app.utils.file_handler import download_media, store_generated_file
from src.image_loader import load_image
from src.image_processor import process_image
from src.particle_engine import create_particles
from src.animation import run_animation


ALLOWED_STYLES = {
    "pixel_reveal",
    "particle_explosion",
    "neon_flow",
    "pixel_disintegration",
    "cinematic_reveal"
}


def generate_animation(
    filename: str,
    duration: float = 12.0,
    cell_size: int = 4,
    animation_style: str = "pixel_reveal",
    movement_speed: float = 1.0,
    background_color: str = "#000000"
):
    if not filename or not filename.startswith(f"{settings.CLOUDINARY_FOLDER}/") or ".." in filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid image filename."
        )

    if animation_style not in ALLOWED_STYLES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported animation style."
        )

    if not 0.1 <= movement_speed <= 3.0:
        raise HTTPException(
            status_code=400,
            detail="Movement speed must be between 0.1 and 3.0."
        )

    if (
        len(background_color) != 7
        or not background_color.startswith("#")
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid background color."
        )

    try:
        source_bytes = download_media(filename)
    except HTTPException:
        raise
    image_path = settings.UPLOAD_DIR / f"{Path(filename).name}.tmp"
    image_path.parent.mkdir(parents=True, exist_ok=True)
    image_path.write_bytes(source_bytes)

    video_filename = (
        f"{image_path.stem}_{uuid4().hex[:8]}_animation.mp4"
    )

    output_path = settings.GENERATED_VIDEOS_DIR / video_filename

    try:
        original_image = load_image(str(image_path))

        original_height, original_width = original_image.shape[:2]

        # Limit processing dimensions to reduce particle count
        max_width = 960
        max_height = 540

        scale = min(
            max_width / original_width,
            max_height / original_height,
            1.0
        )

        if scale < 1.0:
            processing_image = cv2.resize(
                original_image,
                (
                    int(original_width * scale),
                    int(original_height * scale)
                ),
                interpolation=cv2.INTER_AREA
            )
        else:
            processing_image = original_image

        image_height, image_width = processing_image.shape[:2]

        print(f"Animation style: {animation_style}")
        print(f"Processing image: {image_width} x {image_height}")

        cells = process_image(
            processing_image,
            cell_size=cell_size
        )

        particles = create_particles(
            cells=cells,
            screen_width=1280,
            screen_height=720,
            image_width=image_width,
            image_height=image_height
        )

        generated_video = run_animation(
            particles=particles,
            original_image=processing_image,
            output_path=output_path,
            screen_width=1280,
            screen_height=720,
            duration=duration,
            fps=24,
            animation_style=animation_style,
            movement_speed=movement_speed,
            background_color=background_color
        )

        stored_video = store_generated_file(generated_video.read_bytes(), video_filename, "video")
        generated_video.unlink(missing_ok=True)
        image_path.unlink(missing_ok=True)
        return {
            "success": True,
            "message": "Animation generated successfully!",
            "source_image": filename,
            "video_filename": video_filename,
            "video_path": stored_video["url"],
            "video_url": stored_video["url"],
            "duration": duration,
            "total_particles": len(particles),
            "animation_style": animation_style,
            "resolution": "1280x720",
            "fps": 24
        }

    except HTTPException:
        raise

    except Exception as error:
        if output_path.exists():
            output_path.unlink()
        image_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=f"Animation generation failed: {str(error)}"
        )
