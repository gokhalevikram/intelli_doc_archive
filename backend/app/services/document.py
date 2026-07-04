from sqlalchemy.orm import Session
from app.models.document import Document
from app.services.storage import get_storage_service
from app.services.tag_dictionary import TagDictionaryService
from app.services.document_tag_extractor import DocumentTagExtractor
from app.core.config import settings
from fastapi import UploadFile
import uuid
from datetime import datetime
import json


class DocumentService:
    """Service for document operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.storage = get_storage_service()
        self.tag_dictionary = TagDictionaryService()
        self.tag_extractor = DocumentTagExtractor(max_tags=settings.MAX_EXTRACTED_TAGS)
    
    async def upload_document(
        self, 
        file: UploadFile, 
        user_id: str = None,
        tags: list = None
    ) -> Document:
        """Upload a document and save metadata to database"""
        
        print(f"Starting upload for file: {file.filename}")
        
        # Generate unique file key
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        s3_key = f"documents/{unique_filename}"
        
        print(f"Generated s3_key: {s3_key}")
        
        # Upload file to storage
        await self.storage.upload_file(file, s3_key)
        
        print(f"File uploaded to storage")
        
        # Extract tags from filename and content only if no tags provided
        if not tags:
            # Extract tags from filename
            tags = self.tag_dictionary.extract_tags_from_filename(file.filename)
            print(f"Extracted tags from filename: {tags}")
            
            # Extract tags from document content
            print(f"Starting content tag extraction for s3_key: {s3_key}")
            try:
                # Get local file path for extraction
                local_file_path = self.storage.get_local_path(s3_key)
                print(f"Local file path: {local_file_path}")
                if local_file_path:
                    content_tags = self.tag_extractor.extract_tags_with_fallback(local_file_path)
                    print(f"Extracted tags from content: {content_tags}")
                    
                    # Merge tags (avoid duplicates)
                    if content_tags:
                        merged_tags = list(set(tags + content_tags))
                        tags = merged_tags
                        print(f"Merged tags: {tags}")
                else:
                    print("No local file path available for extraction")
            except Exception as e:
                print(f"Error extracting tags from content: {e}")
                import traceback
                traceback.print_exc()
                # Continue with filename tags only
        else:
            print(f"Using user-provided tags: {tags}")
        
        # Create document record
        document = Document(
            id=str(uuid.uuid4()),
            user_id=user_id if user_id else None,
            filename=unique_filename,
            original_filename=file.filename,
            file_size=file.size,
            file_type=file.content_type or f"application/{file_extension}",
            s3_key=s3_key,
            s3_bucket=self.storage.bucket if hasattr(self.storage, 'bucket') else "local",
            uploaded_at=datetime.utcnow(),
            tags=json.dumps(tags or []),
            ocr_processed=False
        )
        
        print(f"Document object created, saving to DB")
        
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        
        print(f"Document saved to DB with ID: {document.id}")
        
        return document
    
    def get_document(self, document_id: str) -> Document:
        """Get a document by ID"""
        return self.db.query(Document).filter(Document.id == document_id).first()
    
    def list_documents(self, user_id: str = None, limit: int = 100) -> list[Document]:
        """List all documents, optionally filtered by user"""
        query = self.db.query(Document)
        if user_id:
            query = query.filter(Document.user_id == user_id)
        return query.limit(limit).all()
    
    async def delete_document(self, document_id: str) -> bool:
        """Delete a document from storage and database"""
        document = self.get_document(document_id)
        if not document:
            return False
        
        # Delete from storage
        await self.storage.delete_file(document.s3_key)
        
        # Delete from database
        self.db.delete(document)
        self.db.commit()
        
        return True
    
    def update_tags(self, document_id: str, tags: list[str]) -> Document:
        """Update tags for a document"""
        document = self.get_document(document_id)
        if not document:
            return None
        
        document.tags = json.dumps(tags)
        self.db.commit()
        self.db.refresh(document)
        
        print(f"Updated tags for document {document_id}: {document.tags}")
        
        return document
    
    def get_documents_by_tag(self, tag: str) -> list[Document]:
        """Get documents filtered by tag"""
        # For SQLite, we need to filter in Python since JSON support is limited
        documents = self.db.query(Document).all()
        filtered = []
        for doc in documents:
            try:
                doc_tags = json.loads(doc.tags) if doc.tags else []
                if tag in doc_tags:
                    filtered.append(doc)
            except (json.JSONDecodeError, TypeError):
                continue
        return filtered
    
    def get_all_tags(self) -> list[str]:
        """Get all unique tags from all documents in database"""
        documents = self.db.query(Document).all()
        print(f"Found {len(documents)} documents in database")
        all_tags = set()
        for doc in documents:
            try:
                doc_tags = json.loads(doc.tags) if doc.tags else []
                print(f"Document {doc.id} tags: {doc_tags}")
                all_tags.update(doc_tags)
            except (json.JSONDecodeError, TypeError):
                continue
        result = sorted(list(all_tags))
        print(f"Returning tags from database: {result}")
        return result
    
    def search_documents_by_tags(self, search_tags: list[str]) -> list[Document]:
        """Search documents by tags using partial, case-insensitive matching"""
        if not search_tags:
            return self.list_documents()
        
        documents = self.db.query(Document).all()
        search_tags_lower = [tag.lower() for tag in search_tags]
        
        filtered = []
        for doc in documents:
            try:
                doc_tags = json.loads(doc.tags) if doc.tags else []
                # Check if any document tag partially matches any search tag (case-insensitive)
                for doc_tag in doc_tags:
                    doc_tag_lower = doc_tag.lower()
                    for search_tag in search_tags_lower:
                        if search_tag in doc_tag_lower or doc_tag_lower in search_tag:
                            filtered.append(doc)
                            break
                    if doc in filtered:
                        break
            except (json.JSONDecodeError, TypeError):
                continue
        
        print(f"Search tags: {search_tags}, Found {len(filtered)} matching documents")
        return filtered
