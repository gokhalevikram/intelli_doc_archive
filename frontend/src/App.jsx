import React, { useState, useEffect } from 'react'
import FileUpload from './components/FileUpload'
import Search from './components/Search'
import TagList from './components/TagList'
import DocumentList from './components/DocumentList'
import { api } from './services/api'

function App() {
  const [documents, setDocuments] = useState([])
  const [selectedTag, setSelectedTag] = useState(null)
  const [searchTags, setSearchTags] = useState([])
  const [loading, setLoading] = useState(false)
  const [tagListRefresh, setTagListRefresh] = useState(0)

  const fetchDocuments = async (tag = null, searchTags = []) => {
    setLoading(true)
    try {
      let data
      if (searchTags.length > 0) {
        // Search takes precedence over single tag selection
        data = await api.searchDocumentsByTags(searchTags)
      } else if (tag) {
        data = await api.getDocumentsByTag(tag)
      } else {
        data = await api.getDocuments()
      }
      setDocuments(data)
    } catch (error) {
      console.error('Failed to fetch documents:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleUploadSuccess = (uploadedDoc) => {
    // Refresh documents to show the new one
    fetchDocuments(selectedTag, searchTags)
    // Refresh tags to include new tags from uploaded document
    setTagListRefresh(prev => prev + 1)
  }

  const handleDeleteDocument = async (documentId) => {
    try {
      await api.deleteDocument(documentId)
      fetchDocuments(selectedTag, searchTags)
      // Refresh tags to remove tags from deleted document
      setTagListRefresh(prev => prev + 1)
    } catch (error) {
      console.error('Failed to delete document:', error)
    }
  }

  const handleTagsUpdate = (updatedDoc) => {
    console.log('handleTagsUpdate received:', updatedDoc);
    console.log('Tags from API:', updatedDoc.tags);
    console.log('Tags type:', typeof updatedDoc.tags);
    console.log('Tags is array:', Array.isArray(updatedDoc.tags));
    // Refresh documents to get fresh data
    fetchDocuments(selectedTag, searchTags);
    // Refresh tags to include updated tags
    setTagListRefresh(prev => prev + 1)
  }

  const handleTagSelect = (tag) => {
    console.log('handleTagSelect called with tag:', tag);
    setSelectedTag(tag)
    setSearchTags([]) // Clear search when selecting a tag
    fetchDocuments(tag, [])
  }

  const handleSearch = (tags) => {
    console.log('handleSearch called with tags:', tags);
    setSearchTags(tags)
    setSelectedTag(null) // Clear single tag selection when searching
    fetchDocuments(null, tags)
  }

  useEffect(() => {
    fetchDocuments()
  }, [])

  return (
    <div className="min-h-screen bg-gray-100">
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-4xl font-bold text-gray-800 mb-4">Intelli Doc Archive</h1>
        <p className="text-gray-600 mb-8">Document storage system with automatic tagging and OCR</p>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Top - Upload (full width) */}
          <div style={{ width: '100%' }}>
            <FileUpload onUploadSuccess={handleUploadSuccess} />
          </div>
          
          {/* Search (full width) */}
          <div style={{ width: '100%' }}>
            <Search onSearch={handleSearch} />
          </div>
          
          {/* Bottom - Tags (left) and Documents (right) */}
          <div style={{ display: 'flex', flexDirection: 'row', gap: '24px' }}>
            {/* Left pane - Tags */}
            <div style={{ width: '25%' }}>
              <TagList 
                selectedTag={selectedTag} 
                onTagSelect={handleTagSelect}
                searchTags={searchTags}
                refreshTrigger={tagListRefresh}
              />
            </div>
            
            {/* Right pane - Documents */}
            <div style={{ width: '75%' }}>
              {loading ? (
                <div className="bg-white rounded-lg shadow-md p-6">
                  <p className="text-gray-600">Loading documents...</p>
                </div>
              ) : (
                <DocumentList
                  documents={documents}
                  onDelete={handleDeleteDocument}
                  onTagsUpdate={handleTagsUpdate}
                />
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
