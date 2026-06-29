import json
import os
from typing import List, Set
from pathlib import Path


class TagDictionaryService:
    """Service for managing tag dictionary in a separate text file"""
    
    def __init__(self, tag_file_path: str = None):
        if tag_file_path is None:
            # Default to backend directory
            backend_dir = Path(__file__).parent.parent.parent
            tag_file_path = backend_dir / "tag_dictionary.json"
        
        self.tag_file_path = Path(tag_file_path)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create the tag dictionary file if it doesn't exist"""
        if not self.tag_file_path.exists():
            self.tag_file_path.parent.mkdir(parents=True, exist_ok=True)
            self._write_tags(set())
    
    def _read_tags(self) -> Set[str]:
        """Read tags from the file"""
        try:
            with open(self.tag_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('tags', []))
        except (json.JSONDecodeError, FileNotFoundError):
            return set()
    
    def _write_tags(self, tags: Set[str]):
        """Write tags to the file"""
        with open(self.tag_file_path, 'w', encoding='utf-8') as f:
            json.dump({'tags': sorted(list(tags))}, f, indent=2)
    
    def add_tags(self, new_tags: List[str]) -> List[str]:
        """Add new tags to the dictionary"""
        if not new_tags:
            return []
        
        current_tags = self._read_tags()
        added_tags = []
        
        for tag in new_tags:
            tag = tag.strip()
            if tag and tag not in current_tags:
                current_tags.add(tag)
                added_tags.append(tag)
        
        if added_tags:
            self._write_tags(current_tags)
        
        return added_tags
    
    def remove_tag(self, tag: str) -> bool:
        """Remove a tag from the dictionary"""
        current_tags = self._read_tags()
        if tag in current_tags:
            current_tags.remove(tag)
            self._write_tags(current_tags)
            return True
        return False
    
    def get_all_tags(self) -> List[str]:
        """Get all tags from the dictionary"""
        return sorted(list(self._read_tags()))
    
    def sync_tags_from_documents(self, document_tags: List[List[str]]) -> List[str]:
        """Sync tag dictionary with all document tags"""
        all_tags = set()
        for tags in document_tags:
            if tags:
                all_tags.update(tags)
        
        current_tags = self._read_tags()
        current_tags.update(all_tags)
        self._write_tags(current_tags)
        
        return sorted(list(current_tags))
    
    def clear_all(self):
        """Clear all tags from the dictionary"""
        self._write_tags(set())
    
    def extract_tags_from_filename(self, filename: str) -> List[str]:
        """Extract matching tags from a filename"""
        if not filename:
            return []
        
        # Remove file extension
        filename_without_ext = filename.rsplit('.', 1)[0] if '.' in filename else filename
        
        # Check if filename has common separators (dash, space, underscore)
        has_separators = any(sep in filename_without_ext for sep in ['-', ' ', '_'])
        
        if has_separators:
            # Split by common separators and use as tags
            import re
            # Split by dash, space, or underscore
            parts = re.split(r'[-_\s]+', filename_without_ext)
            # Filter out empty strings but keep short parts like I94
            tags = [part.strip() for part in parts if part.strip()]
            return sorted(list(set(tags)))
        else:
            # No separators - use dictionary matching
            filename_lower = filename_without_ext.lower()
            all_tags = self._read_tags()
            
            matched_tags = []
            for tag in all_tags:
                tag_lower = tag.lower()
                if tag_lower in filename_lower:
                    matched_tags.append(tag)
            
            return sorted(list(set(matched_tags)))
