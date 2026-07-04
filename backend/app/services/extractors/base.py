from abc import ABC, abstractmethod
from typing import Optional


class DocumentExtractor(ABC):
    """Abstract base class for document text extractors"""
    
    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a document file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text as a string
        """
        pass
    
    @abstractmethod
    def can_extract(self, file_path: str) -> bool:
        """
        Check if this extractor can handle the given file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            True if this extractor can handle the file, False otherwise
        """
        pass
