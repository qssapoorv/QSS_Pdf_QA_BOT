import { useState } from 'react';
import { uploadPDF } from '../services/api';

export default function FileUpload({ onUploadSuccess }) {
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    setMessage('');

    try {
      const result = await uploadPDF(file);
      setMessage(`✓ ${result.message} (${result.chunks_created} chunks)`);
      onUploadSuccess && onUploadSuccess();
    } catch (error) {
      setMessage(`✗ ${error.response?.data?.detail || 'Upload failed'}`);
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  return (
    <div className="upload-section">
      <input
        type="file"
        accept=".pdf"
        onChange={handleFileChange}
        disabled={uploading}
        id="file-input"
      />
      <label htmlFor="file-input" className="upload-btn">
        {uploading ? 'Uploading...' : 'Upload PDF'}
      </label>
      {message && <p className="message">{message}</p>}
    </div>
  );
}
