from .base import DocumentExtractor
import pytesseract
from pdf2image import convert_from_path
from typing import Optional
import os


class PDFOCRExtractor(DocumentExtractor):
    """Extracts text from scanned PDFs using Tesseract OCR"""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize the PDF OCR extractor
        
        Args:
            tesseract_path: Path to tesseract executable (optional)
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a scanned PDF using OCR
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text as a string
        """
        try:
            # Convert PDF to images
            images = convert_from_path(file_path)
            text = ""
            
            # Run OCR on each image
            for image in images:
                page_text = pytesseract.image_to_string(image)
                text += page_text + "\n"
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from PDF using OCR: {e}")
            return ""
    
    def can_extract(self, file_path: str) -> bool:
        """
        Check if this extractor can handle the given file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            True if the file is a PDF, False otherwise
        """
        return file_path.lower().endswith('.pdf')
