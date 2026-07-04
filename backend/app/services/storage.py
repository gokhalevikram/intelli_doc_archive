from abc import ABC, abstractmethod
from typing import Optional
from fastapi import UploadFile
import os
import aiofiles
import shutil
from pathlib import Path
from app.core.config import settings


class StorageService(ABC):
    """Abstract base class for storage services"""
    
    @abstractmethod
    async def upload_file(self, file: UploadFile, key: str) -> str:
        """Upload a file and return the file key/identifier"""
        pass
    
    @abstractmethod
    async def download_file(self, key: str) -> bytes:
        """Download a file as bytes"""
        pass
    
    @abstractmethod
    async def delete_file(self, key: str) -> None:
        """Delete a file"""
        pass
    
    @abstractmethod
    async def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Get a URL for accessing the file"""
        pass
    
    @abstractmethod
    async def file_exists(self, key: str) -> bool:
        """Check if a file exists"""
        pass
    
    @abstractmethod
    def get_local_path(self, key: str) -> Optional[str]:
        """Get the local file path for a given key (if applicable)"""
        pass


class LocalStorageService(StorageService):
    """Local filesystem storage implementation"""
    
    def __init__(self, storage_path: str = "./uploads"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def _get_file_path(self, key: str) -> Path:
        """Get the full file path for a given key"""
        return self.storage_path / key
    
    async def upload_file(self, file: UploadFile, key: str) -> str:
        """Upload a file to local storage"""
        file_path = self._get_file_path(key)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        return key
    
    async def download_file(self, key: str) -> bytes:
        """Download a file from local storage"""
        file_path = self._get_file_path(key)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {key}")
        
        async with aiofiles.open(file_path, 'rb') as f:
            return await f.read()
    
    async def delete_file(self, key: str) -> None:
        """Delete a file from local storage"""
        file_path = self._get_file_path(key)
        
        if file_path.exists():
            file_path.unlink()
    
    async def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Get a URL for accessing the file (local file path)"""
        # For local storage, return the file path or a local URL
        # In a real app, you might serve these through a dedicated endpoint
        return f"/files/{key}"
    
    async def file_exists(self, key: str) -> bool:
        """Check if a file exists in local storage"""
        return self._get_file_path(key).exists()
    
    def get_local_path(self, key: str) -> Optional[str]:
        """Get the local file path for a given key (for local storage only)"""
        file_path = self._get_file_path(key)
        if file_path.exists():
            return str(file_path)
        return None


class S3StorageService(StorageService):
    """AWS S3 storage implementation"""
    
    def __init__(self, bucket: str, region: str, access_key: str, secret_key: str):
        import boto3
        self.bucket = bucket
        self.region = region
        self.s3_client = boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
    
    async def upload_file(self, file: UploadFile, key: str) -> str:
        """Upload a file to S3"""
        import aiofiles
        import tempfile
        
        # Read file content
        content = await file.read()
        
        # Upload to S3
        self.s3_client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=content,
            ContentType=file.content_type
        )
        
        return key
    
    async def download_file(self, key: str) -> bytes:
        """Download a file from S3"""
        response = self.s3_client.get_object(
            Bucket=self.bucket,
            Key=key
        )
        return response['Body'].read()
    
    async def delete_file(self, key: str) -> None:
        """Delete a file from S3"""
        self.s3_client.delete_object(
            Bucket=self.bucket,
            Key=key
        )
    
    async def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate a presigned URL for accessing the file"""
        from botocore.exceptions import ClientError
        
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket, 'Key': key},
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            raise Exception(f"Error generating presigned URL: {e}")
    
    async def file_exists(self, key: str) -> bool:
        """Check if a file exists in S3"""
        from botocore.exceptions import ClientError
        
        try:
            self.s3_client.head_object(
                Bucket=self.bucket,
                Key=key
            )
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                return False
            raise
    
    def get_local_path(self, key: str) -> Optional[str]:
        """Get the local file path (not applicable for S3)"""
        # S3 doesn't have local file paths
        return None


def get_storage_service() -> StorageService:
    """Factory function to get the appropriate storage service based on config"""
    if settings.USE_LOCAL_STORAGE:
        return LocalStorageService(storage_path=settings.LOCAL_STORAGE_PATH)
    else:
        if not all([settings.AWS_ACCESS_KEY_ID, settings.AWS_SECRET_ACCESS_KEY, settings.AWS_S3_BUCKET]):
            raise ValueError("AWS credentials and bucket name are required when USE_LOCAL_STORAGE is False")
        
        return S3StorageService(
            bucket=settings.AWS_S3_BUCKET,
            region=settings.AWS_REGION,
            access_key=settings.AWS_ACCESS_KEY_ID,
            secret_key=settings.AWS_SECRET_ACCESS_KEY
        )
