const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = {
  async uploadDocument(file, tags = []) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('tags', JSON.stringify(tags));

    console.log('API upload - tags being sent:', JSON.stringify(tags));
    console.log('FormData entries:');
    for (let [key, value] of formData.entries()) {
      console.log(`${key}:`, value);
    }

    const response = await fetch(`${API_URL}/api/documents/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Failed to upload document');
    }

    return response.json();
  },

  async getDocuments(limit = 100) {
    const response = await fetch(`${API_URL}/api/documents?limit=${limit}`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch documents');
    }

    return response.json();
  },

  async getDocumentsByTag(tag) {
    const response = await fetch(`${API_URL}/api/documents/by-tag/${tag}`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch documents by tag');
    }

    return response.json();
  },

  async getDocument(documentId) {
    const response = await fetch(`${API_URL}/api/documents/${documentId}`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch document');
    }

    return response.json();
  },

  async deleteDocument(documentId) {
    const response = await fetch(`${API_URL}/api/documents/${documentId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error('Failed to delete document');
    }

    return response.json();
  },

  async updateDocumentTags(documentId, tags) {
    const response = await fetch(`${API_URL}/api/documents/${documentId}/tags`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ tags }),
    });

    if (!response.ok) {
      throw new Error('Failed to update document tags');
    }

    return response.json();
  },

  async getAllTags() {
    const response = await fetch(`${API_URL}/api/documents/tags/all`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch tags');
    }

    return response.json();
  },

  async extractTagsFromFilename(filename) {
    const formData = new FormData();
    formData.append('filename', filename);

    const response = await fetch(`${API_URL}/api/documents/extract-tags`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Failed to extract tags from filename');
    }

    return response.json();
  },

  async searchDocumentsByTags(tags) {
    const response = await fetch(`${API_URL}/api/documents/search`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ tags }),
    });

    if (!response.ok) {
      throw new Error('Failed to search documents');
    }

    return response.json();
  },

  async extractDocumentTags(documentId) {
    const response = await fetch(`${API_URL}/api/documents/${documentId}/extract-tags`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error('Failed to extract document tags');
    }

    return response.json();
  },

  async previewTags(file) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_URL}/api/documents/preview-tags`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Failed to preview tags');
    }

    return response.json();
  },
};
