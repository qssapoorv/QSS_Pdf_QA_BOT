import { useState, useRef } from 'react';
import { FiUpload, FiFile, FiX, FiCheck, FiAlertCircle } from 'react-icons/fi';
import { documentAPI } from '../../api/api';

const PDFUpload = ({ onUploadComplete }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadStatus, setUploadStatus] = useState(null); // 'success' | 'error' | null
  const [statusMessage, setStatusMessage] = useState('');
  const fileInputRef = useRef(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (file.type !== 'application/pdf') {
        setUploadStatus('error');
        setStatusMessage('Please select a PDF file');
        return;
      }

      if (file.size > 50 * 1024 * 1024) { // 50MB limit
        setUploadStatus('error');
        setStatusMessage('File size must be less than 50MB');
        return;
      }

      setSelectedFile(file);
      setUploadStatus(null);
      setStatusMessage('');
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    setUploading(true);
    setUploadStatus(null);
    setUploadProgress(0);

    try {
      const result = await documentAPI.uploadDocument(selectedFile, (progress) => {
        setUploadProgress(progress);
      });

      setUploadStatus('success');
      setStatusMessage(`Successfully uploaded: ${result.filename}`);

      // Reset after 2 seconds
      setTimeout(() => {
        setSelectedFile(null);
        setUploadProgress(0);
        setIsOpen(false);
        setUploadStatus(null);
        if (onUploadComplete) onUploadComplete(result);
      }, 2000);
    } catch (error) {
      setUploadStatus('error');
      setStatusMessage(error.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const resetUpload = () => {
    setSelectedFile(null);
    setUploadProgress(0);
    setUploadStatus(null);
    setStatusMessage('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-24 right-6 flex items-center gap-2 px-3 py-2 bg-green-600 hover:bg-green-700 text-white rounded-full shadow-lg transition-all hover:shadow-xl text-sm"
        title="Upload PDF"
      >
        <FiUpload size={16} />
        <span className="font-medium">Upload PDF</span>
      </button>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-gray-800 rounded-lg shadow-xl max-w-md w-full overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-gray-700">
          <h3 className="text-lg font-semibold text-white">Upload PDF Document</h3>
          <button
            onClick={() => {
              setIsOpen(false);
              resetUpload();
            }}
            className="p-1 hover:bg-gray-700 rounded text-gray-400 hover:text-white transition-colors"
          >
            <FiX size={20} />
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {/* File Input */}
          {!selectedFile && !uploading && uploadStatus !== 'success' && (
            <div
              onClick={() => fileInputRef.current?.click()}
              className="border-2 border-dashed border-gray-600 rounded-lg p-8 text-center cursor-pointer hover:border-blue-500 hover:bg-gray-700 transition-all"
            >
              <FiFile className="mx-auto mb-4 text-gray-400" size={48} />
              <p className="text-white mb-2">Click to select PDF file</p>
              <p className="text-sm text-gray-400">or drag and drop here</p>
              <p className="text-xs text-gray-500 mt-2">Maximum file size: 50MB</p>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,application/pdf"
                onChange={handleFileSelect}
                className="hidden"
              />
            </div>
          )}

          {/* Selected File */}
          {selectedFile && !uploading && uploadStatus !== 'success' && (
            <div className="bg-gray-700 rounded-lg p-4">
              <div className="flex items-center gap-3 mb-4">
                <FiFile className="text-blue-400 flex-shrink-0" size={24} />
                <div className="flex-1 min-w-0">
                  <p className="text-white font-medium truncate">{selectedFile.name}</p>
                  <p className="text-sm text-gray-400">
                    {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
                <button
                  onClick={resetUpload}
                  className="p-1 hover:bg-gray-600 rounded text-gray-400 hover:text-white transition-colors"
                >
                  <FiX size={18} />
                </button>
              </div>

              <button
                onClick={handleUpload}
                className="w-full py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
              >
                Upload Document
              </button>
            </div>
          )}

          {/* Uploading Progress */}
          {uploading && (
            <div className="bg-gray-700 rounded-lg p-4">
              <div className="flex items-center gap-3 mb-3">
                <FiFile className="text-blue-400 flex-shrink-0" size={24} />
                <div className="flex-1 min-w-0">
                  <p className="text-white font-medium truncate">{selectedFile?.name}</p>
                  <p className="text-sm text-gray-400">Uploading... {uploadProgress}%</p>
                </div>
              </div>

              <div className="w-full bg-gray-600 rounded-full h-2 overflow-hidden">
                <div
                  className="bg-blue-500 h-full transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
            </div>
          )}

          {/* Status Messages */}
          {uploadStatus === 'success' && (
            <div className="bg-green-900 border border-green-700 rounded-lg p-4 flex items-center gap-3">
              <FiCheck className="text-green-400 flex-shrink-0" size={24} />
              <div className="flex-1">
                <p className="text-green-100 font-medium">Upload Successful!</p>
                <p className="text-sm text-green-200 mt-1">{statusMessage}</p>
              </div>
            </div>
          )}

          {uploadStatus === 'error' && (
            <div className="bg-red-900 border border-red-700 rounded-lg p-4">
              <div className="flex items-center gap-3 mb-3">
                <FiAlertCircle className="text-red-400 flex-shrink-0" size={24} />
                <div className="flex-1">
                  <p className="text-red-100 font-medium">Upload Failed</p>
                  <p className="text-sm text-red-200 mt-1">{statusMessage}</p>
                </div>
              </div>
              <button
                onClick={resetUpload}
                className="w-full py-2 bg-red-700 hover:bg-red-600 text-white rounded-lg font-medium transition-colors"
              >
                Try Again
              </button>
            </div>
          )}

          {/* Info */}
          <div className="mt-4 p-3 bg-blue-900 bg-opacity-30 border border-blue-700 rounded-lg">
            <p className="text-sm text-blue-200">
              <strong>Note:</strong> After upload, the document will be processed and indexed.
              You'll be able to ask questions about its content immediately.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PDFUpload;
