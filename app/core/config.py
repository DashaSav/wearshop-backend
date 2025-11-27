from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "WearShop Recommendation System"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "postgresql://wearshop_user:wearshop_password@db:5432/wearshop_db"
    SECRET_KEY: str = "65876790ff9d2bb6b0c51fcc2bf4e5a9134cf1c6adfbe54d540d5ae262d31834"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
