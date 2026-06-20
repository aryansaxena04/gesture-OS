import os

class Settings:
    CAMERA_ID: int = int(os.getenv("CAMERA_ID", "0"))
    CAMERA_WIDTH: int = int(os.getenv("CAMERA_WIDTH", "640"))
    CAMERA_HEIGHT: int = int(os.getenv("CAMERA_HEIGHT", "480"))
    CAMERA_FPS: int = int(os.getenv("CAMERA_FPS", "30"))

    GESTURE_COOLDOWN: float = float(os.getenv("GESTURE_COOLDOWN", "0.8"))
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.85"))
    SMOOTHING_FACTOR: float = float(os.getenv("SMOOTHING_FACTOR", "0.6"))

    DESKTOP_CONTROL_ENABLED: bool = os.getenv("DESKTOP_CONTROL_ENABLED", "true").lower() == "true"

    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()
