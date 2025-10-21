import axios from 'axios';

const API_BASE = '/api';

export const uploadPDF = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await axios.post(`${API_BASE}/upload`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return response.data;
};

export const sendMessage = async (question) => {
  const response = await axios.post(`${API_BASE}/chat`, { question });
  return response.data;
};

export const getDocuments = async () => {
  const response = await axios.get(`${API_BASE}/documents`);
  return response.data;
};

export const deleteDocument = async (filename) => {
  const response = await axios.delete(`${API_BASE}/documents/${filename}`);
  return response.data;
};
