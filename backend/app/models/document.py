from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text
from sqlalchemy.sql import func
import uuid
import json
from app.core.database import Base


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=True)  # Nullable for single-user mode
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(50), nullable=False)
    s3_key = Column(String(500), nullable=False)
    s3_bucket = Column(String(255), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    content_text = Column(Text, nullable=True)
    tags = Column(Text, nullable=True)  # JSON string stored as text for SQLite compatibility
    ocr_processed = Column(Boolean, default=False)
    
    @property
    def tags_list(self):
        """Deserialize tags from JSON string to list"""
        if self.tags:
            try:
                return json.loads(self.tags)
            except (json.JSONDecodeError, TypeError):
                return []
        return []
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename={self.filename}, file_type={self.file_type})>"
