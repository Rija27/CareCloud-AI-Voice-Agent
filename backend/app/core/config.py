from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application configuration from environment variables."""

    # Database
    database_url: str = "postgresql+psycopg://postgres:root@localhost:5432/carecloud"
    
    # Vapi
    vapi_api_key: Optional[str] = None
    vapi_assistant_id: Optional[str] = "9c4b8576-0faf-4885-9504-1b34db764658"
    vapi_webhook_secret: Optional[str] = "bc2903f0e64a4be89e59114c8734ddd11d7e6ff7524a4ed3b1274eb615871db9"
    
    # Frontend
    frontend_origin: str = "http://localhost:5173"
    
    # Application
    app_env: str = "development"
    log_level: str = "INFO"
    
    # API
    api_title: str = "CareCloud Patient Registration API"
    api_version: str = "1.0.0"

    class Config:
        # Resolve this independently of the process working directory.
        env_file = BACKEND_ROOT / ".env"
        case_sensitive = False


settings = Settings()
 
