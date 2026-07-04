import React, { useState } from 'react';
import { api } from '../services/api';

function DocumentList({ documents, onDelete, onTagsUpdate }) {
  const [editingDoc, setEditingDoc] = useState(null);
  const [editTags, setEditTags] = useState('');
  const [saving, setSaving] = useState(false);

  // Debug: log documents when they change
  React.useEffect(() => {
    console.log('Documents updated:', documents);
    documents.forEach(doc => {
      console.log(`Doc ${doc.id} tags:`, doc.tags, 'type:', typeof doc.tags);
    });
  }, [documents]);

  const handleEditTags = (doc) => {
    setEditingDoc(doc.id);
    setEditTags(doc.tags.join(', '));
    console.log('Editing tags for doc:', doc.id, 'Current tags:', doc.tags);
  };

  const handleSaveTags = async (docId) => {
    setSaving(true);
    try {
      const parsedTags = editTags.split(',').map(tag => tag.trim()).filter(tag => tag.length > 0);
      console.log('Saving tags:', parsedTags);
      const updated = await api.updateDocumentTags(docId, parsedTags);
      console.log('Updated document:', updated);
      onTagsUpdate(updated);
      setEditingDoc(null);
      setEditTags('');
    } catch (error) {
      console.error('Failed to update tags:', error);
      alert('Failed to update tags. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  const handleCancelEdit = () => {
    setEditingDoc(null);
    setEditTags('');
  };


  if (documents.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-2xl font-semibold text-gray-700 mb-4">Documents</h2>
        <p className="text-gray-600">No documents found.</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-semibold text-gray-700 mb-4">Documents</h2>
      
      <table className="w-full border-collapse" style={{ border: '1px solid #d1d5db' }}>
        <thead>
          <tr className="border-b-2 border-gray-300">
            <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-r border-gray-300">Name</th>
            <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-r border-gray-300">Size</th>
            <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-r border-gray-300">Type</th>
            <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-r border-gray-300">Uploaded</th>
            <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 border-r border-gray-300">Tags</th>
            <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700">Actions</th>
          </tr>
        </thead>
        <tbody>
          {documents.map((doc, index) => (
            <tr
              key={doc.id}
              style={{ backgroundColor: index % 2 === 0 ? '#f3f4f6' : '#e5e7eb' }}
            >
              <td className="px-4 py-2 text-sm text-gray-800 border-r border-gray-300">{doc.original_filename}</td>
              <td className="px-4 py-2 text-sm text-gray-600 border-r border-gray-300">{(doc.file_size / 1024).toFixed(2)} KB</td>
              <td className="px-4 py-2 text-sm text-gray-600 border-r border-gray-300">{doc.file_type}</td>
              <td className="px-4 py-2 text-sm text-gray-600 border-r border-gray-300">{new Date(doc.uploaded_at).toLocaleString()}</td>
              <td className="px-4 py-2 text-sm border-r border-gray-300">
                {editingDoc === doc.id ? (
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={editTags}
                      onChange={(e) => setEditTags(e.target.value)}
                      className="flex-1 px-2 py-1 border rounded text-sm"
                      placeholder="Tags (comma-separated)"
                    />
                    <button
                      onClick={() => handleSaveTags(doc.id)}
                      disabled={saving}
                      className="px-2 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700"
                    >
                      {saving ? 'Saving...' : 'Save'}
                    </button>
                    <button
                      onClick={handleCancelEdit}
                      className="px-2 py-1 text-xs bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
                    >
                      Cancel
                    </button>
                  </div>
                ) : (
                  <div>
                    {Array.isArray(doc.tags) && doc.tags.length > 0 ? (
                      doc.tags.map((tag, index) => (
                        <span
                          key={`${index}-${tag}`}
                          className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded-full mr-1"
                          style={{ display: 'inline-block' }}
                        >
                          {tag}{index < doc.tags.length - 1 && ', '}
                        </span>
                      ))
                    ) : (
                      <span className="text-sm text-gray-400 italic">No tags</span>
                    )}
                    <button
                      onClick={() => handleEditTags(doc)}
                      className="ml-2 text-xs text-blue-600 hover:text-blue-800"
                    >
                      Edit
                    </button>
                  </div>
                )}
              </td>
              <td className="px-4 py-2 text-sm">
                <button
                  onClick={() => onDelete(doc.id)}
                  className="px-2 py-1 text-sm text-red-600 hover:text-red-800 hover:bg-red-50 rounded"
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default DocumentList;
