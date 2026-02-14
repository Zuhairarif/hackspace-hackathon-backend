from pydantic_settings import BaseSettings
from typing import List, Optional

class Settings(BaseSettings):
    # Google Earth Engine
    GEE_PROJECT_ID: str
    GEE_SERVICE_ACCOUNT: Optional[str] = None  # For production: service-account@project.iam.gserviceaccount.com
    GEE_PRIVATE_KEY_BASE64: Optional[str] = None  # For production: base64 encoded service account JSON

    # Application
    APP_NAME: str = "Hyperspace Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ENVIRONMENT: str = "development"  # development or production

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Rate Limiting
    RATE_LIMIT_PER_HOUR: int = 100

    # Analysis Limits
    MAX_AREA_KM2: float = 10000.0
    MAX_DATE_RANGE_DAYS: int = 730
    PROCESSING_TIMEOUT_SECONDS: int = 120

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"

settings = Settings()
