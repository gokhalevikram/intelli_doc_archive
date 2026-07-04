import React, { useState } from 'react';
import { api } from '../services/api';

function FileUpload({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [previewing, setPreviewing] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [tags, setTags] = useState('');
  const [previewData, setPreviewData] = useState(null);

  const handleFileChange = async (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
      setPreviewData(null);
      
      // Preview tags from both filename and content
      setPreviewing(true);
      try {
        const preview = await api.previewTags(selectedFile);
        console.log('Preview tags:', preview);
        setPreviewData(preview);
        setTags(preview.merged_tags.join(', '));
      } catch (err) {
        console.error('Failed to preview tags:', err);
        setError('Failed to extract tags from file. You can still upload with manual tags.');
      } finally {
        setPreviewing(false);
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
      setPreviewData(null);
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
          <div>
            <div className="text-sm text-gray-600 mb-2">
              Selected: {file.name} ({(file.size / 1024).toFixed(2)} KB)
            </div>
            
            {previewing && (
              <div className="text-sm text-blue-600 mb-2">
                Extracting tags from document content...
              </div>
            )}
            
            {previewData && (
              <div className="bg-gray-50 rounded-md p-4 mb-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Extracted Tags</h3>
                
                <div className="mb-3">
                  <span className="text-xs text-gray-700" style={{fontWeight: 'bold'}}>From Filename:</span>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {previewData.filename_tags.length > 0 ? (
                      previewData.filename_tags.map((tag, index) => (
                        <span key={`filename-${index}`}>
                          <span className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded-full">
                            {tag}
                          </span>
                          {index < previewData.filename_tags.length - 1 && <span className="mx-1 text-gray-400">, </span>}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-gray-400 italic">No tags found</span>
                    )}
                  </div>
                </div>
                
                <div className="mb-3">
                  <span className="text-xs text-gray-700" style={{fontWeight: 'bold'}}>From Content:</span>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {previewData.content_tags.length > 0 ? (
                      previewData.content_tags.map((tag, index) => (
                        <span key={`content-${index}`}>
                          <span className="px-2 py-1 text-xs bg-green-100 text-green-700 rounded-full">
                            {tag}
                          </span>
                          {index < previewData.content_tags.length - 1 && <span className="mx-1 text-gray-400">, </span>}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-gray-400 italic">No tags found</span>
                    )}
                  </div>
                </div>
                
                <div>
                  <span className="text-xs text-gray-700" style={{fontWeight: 'bold'}}>Merged Tags:</span>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {previewData.merged_tags.length > 0 ? (
                      previewData.merged_tags.map((tag, index) => (
                        <span key={`merged-${index}`}>
                          <span className="px-2 py-1 text-xs bg-purple-100 text-purple-700 rounded-full">
                            {tag}
                          </span>
                          {index < previewData.merged_tags.length - 1 && <span className="mx-1 text-gray-400">, </span>}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-gray-400 italic">No tags found</span>
                    )}
                  </div>
                </div>
              </div>
            )}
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
              disabled={!file || uploading || previewing}
              className={`px-4 py-2 rounded-md text-white font-medium ${
                !file || uploading || previewing
                  ? 'bg-gray-400 cursor-not-allowed'
                  : 'bg-green-600 hover:bg-green-700'
              }`}
            >
              {uploading ? 'Uploading...' : 'Upload'}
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
