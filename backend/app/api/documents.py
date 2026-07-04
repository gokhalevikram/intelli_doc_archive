from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.document import DocumentService
from pydantic import BaseModel, field_validator, field_serializer
from typing import Optional, List, Union
from datetime import datetime
import json
import uuid


router = APIRouter(prefix="/api/documents", tags=["documents"])


class DocumentResponse(BaseModel):
    id: str
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    uploaded_at: datetime
    tags: Union[List[str], str]
    ocr_processed: bool
    
    @field_validator('tags', mode='before')
    @classmethod
    def parse_tags(cls, v):
        """Parse tags from JSON string or return as-is if already a list"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return []
        return v if isinstance(v, list) else []
    
    @field_serializer('tags')
    def serialize_tags(self, tags: List[str]):
        """Ensure tags are always returned as a list"""
        return tags if isinstance(tags, list) else []
    
    class Config:
        from_attributes = True


class UpdateTagsRequest(BaseModel):
    tags: List[str]


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    tags: str = Form(None),
    db: Session = Depends(get_db)
):
    """Upload a single document"""
    document_service = DocumentService(db)
    
    try:
        # Parse tags from JSON string if provided
        parsed_tags = []
        if tags:
            import json
            try:
                parsed_tags = json.loads(tags)
            except json.JSONDecodeError:
                parsed_tags = []
        
        print(f"Upload request - file: {file.filename}, raw tags: {tags}, parsed tags: {parsed_tags}")
        document = await document_service.upload_document(file, tags=parsed_tags)
        print(f"Upload response - document tags: {document.tags}")
        return document
    except Exception as e:
        print(f"Upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all documents"""
    document_service = DocumentService(db)
    documents = document_service.list_documents(limit=limit)
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific document by ID"""
    document_service = DocumentService(db)
    document = document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Delete a document"""
    document_service = DocumentService(db)
    success = await document_service.delete_document(document_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document deleted successfully"}


@router.put("/{document_id}/tags", response_model=DocumentResponse)
async def update_document_tags(
    document_id: str,
    request: UpdateTagsRequest,
    db: Session = Depends(get_db)
):
    """Update tags for a document"""
    document_service = DocumentService(db)
    document = document_service.update_tags(document_id, request.tags)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return document


@router.get("/by-tag/{tag}", response_model=List[DocumentResponse])
async def get_documents_by_tag(
    tag: str,
    db: Session = Depends(get_db)
):
    """Get documents filtered by tag"""
    document_service = DocumentService(db)
    documents = document_service.get_documents_by_tag(tag)
    return documents


@router.get("/tags/all", response_model=List[str])
async def get_all_tags(
    db: Session = Depends(get_db)
):
    """Get all unique tags from all documents"""
    document_service = DocumentService(db)
    tags = document_service.get_all_tags()
    return tags


@router.post("/extract-tags", response_model=List[str])
async def extract_tags_from_filename(
    filename: str = Form(...),
    db: Session = Depends(get_db)
):
    """Extract tags from a filename using the tag dictionary"""
    document_service = DocumentService(db)
    tags = document_service.tag_dictionary.extract_tags_from_filename(filename)
    return tags


@router.post("/search", response_model=List[DocumentResponse])
async def search_documents_by_tags(
    request: UpdateTagsRequest,
    db: Session = Depends(get_db)
):
    """Search documents by tags using partial, case-insensitive matching"""
    document_service = DocumentService(db)
    documents = document_service.search_documents_by_tags(request.tags)
    return documents


@router.post("/{document_id}/extract-tags", response_model=DocumentResponse)
async def extract_document_tags(
    document_id: str,
    db: Session = Depends(get_db)
):
    """Extract tags from document content and update the document"""
    document_service = DocumentService(db)
    document = document_service.get_document(document_id)
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    try:
        # Get local file path for extraction
        local_file_path = document_service.storage.get_local_path(document.s3_key)
        if not local_file_path:
            raise HTTPException(status_code=400, detail="Cannot extract tags from non-local storage")
        
        # Extract tags from document content
        content_tags = document_service.tag_extractor.extract_tags_with_fallback(local_file_path)
        
        # Get existing tags
        existing_tags = json.loads(document.tags) if document.tags else []
        
        # Merge tags (avoid duplicates)
        merged_tags = list(set(existing_tags + content_tags))
        
        # Update document with merged tags
        document = document_service.update_tags(document_id, merged_tags)
        
        return document
    except Exception as e:
        print(f"Error extracting tags from document: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


class PreviewTagsResponse(BaseModel):
    filename_tags: List[str]
    content_tags: List[str]
    merged_tags: List[str]


@router.post("/preview-tags", response_model=PreviewTagsResponse)
async def preview_document_tags(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Preview tags from filename and document content before final upload"""
    document_service = DocumentService(db)
    
    try:
        # Extract tags from filename
        filename_tags = document_service.tag_dictionary.extract_tags_from_filename(file.filename)
        
        # Upload file temporarily for content extraction
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
        temp_filename = f"temp_{uuid.uuid4()}.{file_extension}"
        temp_s3_key = f"temp/{temp_filename}"
        
        await document_service.storage.upload_file(file, temp_s3_key)
        
        # Extract tags from document content
        local_file_path = document_service.storage.get_local_path(temp_s3_key)
        content_tags = []
        
        if local_file_path:
            content_tags = document_service.tag_extractor.extract_tags_with_fallback(local_file_path)
        
        # Clean up temporary file
        await document_service.storage.delete_file(temp_s3_key)
        
        # Merge tags (avoid duplicates)
        merged_tags = list(set(filename_tags + content_tags))
        
        return PreviewTagsResponse(
            filename_tags=filename_tags,
            content_tags=content_tags,
            merged_tags=merged_tags
        )
    except Exception as e:
        print(f"Error previewing tags: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
