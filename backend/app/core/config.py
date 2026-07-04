from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Intelli Doc Archive"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/intelli_doc_archive"
    
    # Storage
    USE_LOCAL_STORAGE: bool = True
    LOCAL_STORAGE_PATH: str = "C:\\Users\\gokha\\OneDrive\\Documents\\intelli_doc_archive"
    
    # AWS S3
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_S3_BUCKET: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    
    # OCR
    OCR_ENGINE: str = "tesseract"  # or "textract"
    TESSERACT_PATH: Optional[str] = None
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES: list = [
        ".pdf", ".doc", ".docx", ".txt", 
        ".jpg", ".jpeg", ".png", ".gif", 
        ".xlsx", ".xls"
    ]
    
    # Tag Extraction
    MAX_EXTRACTED_TAGS: int = 5
    
    # Security (for future multi-user)
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
