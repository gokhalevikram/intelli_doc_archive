import React, { useState, useEffect } from 'react';
import { api } from '../services/api';

function TagList({ selectedTag, onTagSelect, searchTags, refreshTrigger }) {
  const [tags, setTags] = useState([]);
  const [loading, setLoading] = useState(false);

  console.log('TagList rendered with selectedTag:', selectedTag, 'searchTags:', searchTags, 'refreshTrigger:', refreshTrigger);

  const fetchTags = async () => {
    setLoading(true);
    try {
      const data = await api.getAllTags();
      console.log('Fetched tags:', data);
      setTags(data);
    } catch (error) {
      console.error('Failed to fetch tags:', error);
      setTags([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTags();
  }, [refreshTrigger]);

  // Filter tags based on search query
  const filteredTags = tags.filter(tag => {
    if (searchTags.length === 0) return true;
    const tagLower = tag.toLowerCase();
    return searchTags.some(searchTag => 
      tagLower.includes(searchTag.toLowerCase())
    );
  });

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-semibold text-gray-700 mb-4">Tags</h2>
      
      {loading ? (
        <p className="text-gray-600">Loading tags...</p>
      ) : filteredTags.length === 0 ? (
        <p className="text-gray-600">No tags yet. Add tags to documents to see them here.</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <button
            onClick={() => {
              console.log('All Documents clicked');
              onTagSelect(null);
            }}
            className="px-3 py-2 rounded text-sm text-left"
            style={{
              backgroundColor: selectedTag === null ? '#2563eb' : '#e5e7eb',
              color: selectedTag === null ? 'white' : '#374151'
            }}
          >
            All Documents
          </button>
          {filteredTags.map((tag) => (
            <button
              key={tag}
              onClick={() => {
                console.log('Tag clicked:', tag);
                onTagSelect(tag);
              }}
              className="px-3 py-2 rounded text-sm text-left"
              style={{
                backgroundColor: selectedTag === tag ? '#2563eb' : '#e5e7eb',
                color: selectedTag === tag ? 'white' : '#374151'
              }}
            >
              {tag}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export default TagList;
