import React, { useState } from 'react';

function Search({ onSearch }) {
  const [searchQuery, setSearchQuery] = useState('');

  const handleSearch = () => {
    // Tokenize by comma, trim whitespace, preserve spaces within tags
    const tags = searchQuery
      .split(',')
      .map(tag => tag.trim())
      .filter(tag => tag.length > 0);
    onSearch(tags);
  };

  const handleClear = () => {
    setSearchQuery('');
    onSearch([]);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleSearch();
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-semibold text-gray-700 mb-4">Search Documents</h2>
      
      <div className="flex gap-2">
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          onKeyDown={handleKeyDown}
          className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="e.g., tax, W2, statement"
        />
        <button
          onClick={handleSearch}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-md"
        >
          Search
        </button>
        {searchQuery && (
          <button
            onClick={handleClear}
            className="px-4 py-2 bg-gray-400 hover:bg-gray-500 text-white font-medium rounded-md"
          >
            Clear
          </button>
        )}
      </div>
      <p className="text-xs text-gray-500 mt-1">
        Separate multiple tags with commas. Spaces within tags are preserved.
      </p>
    </div>
  );
}

export default Search;
