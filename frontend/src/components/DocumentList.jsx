import { useState, useEffect } from 'react';
import { getDocuments, deleteDocument } from '../services/api';

export default function DocumentList({ refresh }) {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadDocuments = async () => {
    try {
      const data = await getDocuments();
      setDocuments(data.documents);
    } catch (error) {
      console.error('Error loading documents:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, [refresh]);

  const handleDelete = async (filename) => {
    if (!confirm(`Delete ${filename}?`)) return;

    try {
      await deleteDocument(filename);
      loadDocuments();
    } catch (error) {
      alert('Error deleting document');
    }
  };

  if (loading) return <div>Loading documents...</div>;

  return (
    <div className="document-list">
      <h3>Uploaded Documents ({documents.length})</h3>
      {documents.map(doc => (
        <div key={doc.filename} className="document-item">
          <span>{doc.filename}</span>
          <button onClick={() => handleDelete(doc.filename)}>Delete</button>
        </div>
      ))}
    </div>
  );
}
