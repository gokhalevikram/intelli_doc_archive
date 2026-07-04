from .base import DocumentExtractor
import PyPDF2
from typing import Optional


class PDFTextExtractor(DocumentExtractor):
    """Extracts text from text-based PDFs using PyPDF2"""
    
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a PDF file
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text as a string
        """
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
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
