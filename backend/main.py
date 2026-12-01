
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

from app.api.upload import router as upload_router
from app.api.animation import router as animation_router
from app.api.downloads import router as downloads_router
from app.api.video_management import router as video_management_router
from app.api.ai_generation import router as ai_generation_router
from app.api.images import router as images_router
from app.api.face_generation import router as face_generation_router
from app.api.background_removal import router as background_removal_router
from app.api.image_composition import router as image_composition_router


# Create FastAPI application
app = FastAPI(
    title="PixelMotion AI",
    description=(
        "AI Image Generation, Face Reference Generation, "
        "Background Removal, Image Composition and Photo Animation"
    ),
    version="1.2.0"
)


# Frontend connection
# `FRONTEND_ORIGIN` is configurable for custom deployments. Keep the Render
# static-site origin here as well so it works even when the environment
# variable has not been set in the Render dashboard.
allowed_origins = {
    origin.strip().rstrip("/")
    for origin in settings.FRONTEND_ORIGIN.split(",")
    if origin.strip()
}
allowed_origins.update({
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://pixelmotion-1.onrender.com",
})

app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(upload_router)
app.include_router(animation_router)
app.include_router(downloads_router)
app.include_router(video_management_router)
app.include_router(ai_generation_router)
app.include_router(images_router)
app.include_router(face_generation_router)
app.include_router(background_removal_router)
app.include_router(image_composition_router)


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to PixelMotion AI Backend!",
        "status": "Running"
    }


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "PixelMotion AI"
    }


# API overview
@app.get("/api")
def api_overview():
    return {
        "application": "PixelMotion AI",
        "version": "1.2.0",
        "features": {
            "image_upload": "/api/upload/",
            "ai_image_generation": "/api/ai/generate",
            "face_reference_generation": "/api/face-generation/generate",
            "background_removal": "/api/background-removal/remove",
            "image_composition": "/api/image-composition/generate",
            "image_viewing": "/api/images/{filename}",
            "photo_animation": "/api/animation/generate",
            "video_download": "/api/download/video/{filename}",
            "video_management": "/api/videos/"
        },
        "documentation": "/docs"
    }
