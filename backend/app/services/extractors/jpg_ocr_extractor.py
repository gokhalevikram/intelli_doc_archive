from .base import DocumentExtractor
import pytesseract
from PIL import Image
from typing import Optional


class JPGOCRExtractor(DocumentExtractor):
    """Extracts text from JPG images using Tesseract OCR"""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize the JPG OCR extractor
        
        Args:
            tesseract_path: Path to tesseract executable (optional)
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a JPG image using OCR
        
        Args:
            file_path: Path to the JPG file
            
        Returns:
            Extracted text as a string
        """
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from JPG using OCR: {e}")
            return ""
    
    def can_extract(self, file_path: str) -> bool:
        """
        Check if this extractor can handle the given file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            True if the file is a JPG/JPEG, False otherwise
        """
        return file_path.lower().endswith(('.jpg', '.jpeg'))
