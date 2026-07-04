from .base import DocumentExtractor
from .pdf_text_extractor import PDFTextExtractor
from .pdf_ocr_extractor import PDFOCRExtractor
from .jpg_ocr_extractor import JPGOCRExtractor
from typing import Optional


class ExtractorFactory:
    """Factory for creating appropriate document extractors"""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize the extractor factory
        
        Args:
            tesseract_path: Path to tesseract executable (for OCR extractors)
        """
        self.tesseract_path = tesseract_path
        self.pdf_text_extractor = PDFTextExtractor()
        self.pdf_ocr_extractor = PDFOCRExtractor(tesseract_path)
        self.jpg_ocr_extractor = JPGOCRExtractor(tesseract_path)
    
    def get_extractor(self, file_path: str, use_ocr: bool = False) -> DocumentExtractor:
        """
        Get the appropriate extractor for the given file
        
        Args:
            file_path: Path to the document file
            use_ocr: If True, use OCR extractor even for text-based files
            
        Returns:
            Appropriate DocumentExtractor instance
        """
        file_ext = file_path.lower()
        
        if file_ext.endswith('.pdf'):
            if use_ocr:
                return self.pdf_ocr_extractor
            return self.pdf_text_extractor
        elif file_ext.endswith(('.jpg', '.jpeg')):
            return self.jpg_ocr_extractor
        else:
            raise ValueError(f"Unsupported file type: {file_path}")
    
    def get_text_extractor(self, file_path: str) -> DocumentExtractor:
        """
        Get the text-based extractor (no OCR) for the given file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Appropriate text-based DocumentExtractor instance
        """
        return self.get_extractor(file_path, use_ocr=False)
    
    def get_ocr_extractor(self, file_path: str) -> DocumentExtractor:
        """
        Get the OCR extractor for the given file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Appropriate OCR DocumentExtractor instance
        """
        return self.get_extractor(file_path, use_ocr=True)
