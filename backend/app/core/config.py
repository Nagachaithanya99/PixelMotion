
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    # Application settings
    APP_NAME: str = "PixelMotion AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Ephemeral processing directories. Persistent media is stored in Cloudinary.
    UPLOAD_DIR: Path = BASE_DIR / "storage" / "uploads"
    GENERATED_IMAGES_DIR: Path = BASE_DIR / "storage" / "generated_images"
    GENERATED_VIDEOS_DIR: Path = BASE_DIR / "storage" / "generated_videos"

    # Upload settings
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024

    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""
    CLOUDINARY_FOLDER: str = "pixelmotion"
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # AI provider
    AI_IMAGE_PROVIDER: str = "cloudflare"

    # Cloudflare Workers AI settings
    CLOUDFLARE_ACCOUNT_ID: str = ""
    CLOUDFLARE_API_TOKEN: str = ""
    CLOUDFLARE_IMAGE_MODEL: str = "@cf/black-forest-labs/flux-1-schnell"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Initialize application settings
settings = Settings()


# These directories are temporary working space on Render.
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.GENERATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
settings.GENERATED_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
