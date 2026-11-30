
from typing import Optional, Literal

from pydantic import BaseModel, Field


# Image upload response
class ImageUploadResponse(BaseModel):
    message: str
    filename: str
    file_path: str
    file_size: int


# Animation settings
class AnimationRequest(BaseModel):

    filename: str

    animation_style: Literal[
        "pixel_reveal",
        "particle_explosion",
        "neon_flow",
        "pixel_disintegration",
        "cinematic_reveal"
    ] = "pixel_reveal"

    duration: float = Field(
        default=12.0,
        ge=3.0,
        le=30.0
    )

    cell_size: int = Field(
        default=4,
        ge=2,
        le=20
    )

    movement_speed: float = Field(
        default=1.0,
        ge=0.1,
        le=3.0
    )

    background_color: str = Field(
        default="#000000",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )


# Animation response
class AnimationResponse(BaseModel):
    message: str
    video_filename: Optional[str] = None
    video_url: Optional[str] = None
    status: str


# AI image generation request
class AIImageRequest(BaseModel):

    prompt: str = Field(
        min_length=3,
        max_length=1000
    )

    negative_prompt: Optional[str] = None

    image_size: str = "1024x1024"

    style: str = "cinematic"


# AI image generation response
class AIImageResponse(BaseModel):
    message: str
    image_filename: Optional[str] = None
    image_url: Optional[str] = None
    status: str


# General API response
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None
