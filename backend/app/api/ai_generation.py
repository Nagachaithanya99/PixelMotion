
from fastapi import APIRouter

from app.models.schemas import AIImageRequest, AIImageResponse
from app.services.ai_service import generate_ai_image

router = APIRouter(
    prefix="/api/ai",
    tags=["AI Image Generation"]
)


@router.post("/generate", response_model=AIImageResponse)
async def create_ai_image(request: AIImageRequest):

    result = await generate_ai_image(
        prompt=request.prompt
    )

    return {
        "message": result["message"],
        "image_filename": result["image_filename"],
        "image_url": result["image_url"],
        "status": "completed"
    }
