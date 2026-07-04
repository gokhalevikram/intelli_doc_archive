from app.services.tag_dictionary import TagDictionaryService
from app.services.extractors import ExtractorFactory
from app.core.config import settings
from typing import List
import re


class DocumentTagExtractor:
    """Service for extracting tags from document content"""
    
    def __init__(self, max_tags: int = None):
        """
        Initialize the document tag extractor
        
        Args:
            max_tags: Maximum number of tags to extract (default from settings)
        """
        self.tag_dictionary = TagDictionaryService()
        self.extractor_factory = ExtractorFactory(
            tesseract_path=settings.TESSERACT_PATH
        )
        self.max_tags = max_tags if max_tags is not None else settings.MAX_EXTRACTED_TAGS
    
    def extract_tags_from_file(self, file_path: str, use_ocr: bool = False) -> List[str]:
        """
        Extract tags from a document file
        
        Args:
            file_path: Path to the document file
            use_ocr: If True, use OCR extraction even for text-based files
            
        Returns:
            List of matching tags from the tag dictionary
        """
        # Get appropriate extractor
        extractor = self.extractor_factory.get_extractor(file_path, use_ocr)
        
        # Extract text from document
        text = extractor.extract_text(file_path)
        
        if not text:
            return []
        
        # Extract tags from text using tag dictionary
        tags = self._extract_tags_from_text(text)
        
        return tags
    
    def _extract_tags_from_text(self, text: str) -> List[str]:
        """
        Extract tags from text by matching against tag dictionary
        
        Uses word boundary matching and prioritizes more specific tags
        
        Args:
            text: Extracted text from document
            
        Returns:
            List of matching tags (limited to max_tags)
        """
        all_tags = self.tag_dictionary.get_all_tags()
        text_lower = text.lower()
        
        # Count tag occurrences with word boundaries
        tag_scores = {}
        for tag in all_tags:
            # Use word boundary matching to avoid partial matches
            # Escape special regex characters in tag
            escaped_tag = re.escape(tag.lower())
            pattern = r'\b' + escaped_tag + r'\b'
            matches = re.findall(pattern, text_lower)
            count = len(matches)
            
            if count > 0:
                # Score based on count and tag length (longer tags get bonus)
                score = count + (len(tag.split()) * 0.5)
                tag_scores[tag] = score
        
        # Sort by score (descending) and tag length (descending for ties)
        sorted_tags = sorted(
            tag_scores.keys(),
            key=lambda x: (-tag_scores[x], -len(x))
        )
        
        # Return top N tags
        return sorted_tags[:self.max_tags]
    
    def extract_tags_with_fallback(self, file_path: str) -> List[str]:
        """
        Extract tags from file with OCR fallback
        
        First tries text extraction, falls back to OCR if no text found
        
        Args:
            file_path: Path to the document file
            
        Returns:
            List of matching tags from the tag dictionary
        """
        # Try text extraction first
        tags = self.extract_tags_from_file(file_path, use_ocr=False)
        
        # If no tags found, try OCR
        if not tags:
            tags = self.extract_tags_from_file(file_path, use_ocr=True)
        
        return tags
