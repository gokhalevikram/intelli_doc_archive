import React, { useState } from 'react';
import { api } from '../services/api';

function FileUpload({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [tags, setTags] = useState('');
  const [tagList, setTagList] = useState([]);

  const handleFileChange = async (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
      
      // Auto-extract tags from filename
      try {
        const extractedTags = await api.extractTagsFromFilename(selectedFile.name);
        console.log('Extracted tags:', extractedTags);
        setTags(extractedTags.join(', '));
      } catch (err) {
        console.error('Failed to extract tags:', err);
        // Don't show error, just leave tags empty
      }
    }
  };

  const handleTagsChange = (e) => {
    setTags(e.target.value);
  };

  const parseTags = (tagString) => {
    if (!tagString.trim()) return [];
    return tagString.split(',').map(tag => tag.trim()).filter(tag => tag.length > 0);
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      const parsedTags = parseTags(tags);
      console.log('Uploading with tags:', parsedTags);
      const result = await api.uploadDocument(file, parsedTags);
      console.log('Upload result:', result);
      onUploadSuccess(result);
      setFile(null);
      setTags('');
      setTagList([]);
      setSuccess(true);
      // Reset file input
      document.getElementById('file-input').value = '';
      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError('Failed to upload file. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleUpload();
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-semibold text-gray-700 mb-4">Upload Document</h2>
      
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select File
          </label>
          <input
            id="file-input"
            type="file"
            onChange={handleFileChange}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            accept=".pdf,.doc,.docx,.txt,.jpg,.jpeg,.png,.gif,.xlsx,.xls"
          />
        </div>

        {file && (
          <div className="text-sm text-gray-600">
            Selected: {file.name} ({(file.size / 1024).toFixed(2)} KB)
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Tags (comma-separated)
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              value={tags}
              onChange={handleTagsChange}
              onKeyDown={handleKeyDown}
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="e.g., invoice, urgent, 2024"
            />
            <button
              onClick={handleUpload}
              disabled={!file || uploading}
              className={`px-4 py-2 rounded-md text-white font-medium ${
                !file || uploading
                  ? 'bg-gray-400 cursor-not-allowed'
                  : 'bg-green-600 hover:bg-green-700'
              }`}
            >
              Upload
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Separate multiple tags with commas. Press Enter or click Upload.
          </p>
        </div>

        {error && (
          <div className="text-sm text-red-600">
            {error}
          </div>
        )}

        {success && (
          <div className="text-sm text-green-600">
            File uploaded successfully!
          </div>
        )}
      </div>
    </div>
  );
}

export default FileUpload;
