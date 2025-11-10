import axios from 'axios';

// Create axios instance with default config
const api = axios.create({
  baseURL: '/api',
  timeout: 120000, // Increased to 120 seconds for LangChain processing
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle errors globally
    if (error.response) {
      const { status, data } = error.response;
      error.message = data.detail || data.message || error.message;
      console.error('API Error:', { status, message: error.message, data });
    } else if (error.request) {
      error.message = 'No response from server. Please check your connection.';
      console.error('No response received:', error.request);
    } else {
      error.message = error.message || 'Error setting up request';
      console.error('Request setup error:', error.message);
    }
    return Promise.reject(error);
  }
);

// Session API endpoints
export const sessionAPI = {
  // Create new session
  createSession: async (title = null) => {
    try {
      const response = await api.post('/sessions', title ? { title } : {});
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get all sessions
  getSessions: async (limit = 50) => {
    try {
      const response = await api.get(`/sessions?limit=${limit}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get session by ID
  getSession: async (sessionId) => {
    try {
      const response = await api.get(`/sessions/${sessionId}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get session messages
  getSessionMessages: async (sessionId, limit = 100) => {
    try {
      const response = await api.get(`/sessions/${sessionId}/messages?limit=${limit}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Update session title
  updateSessionTitle: async (sessionId, title) => {
    try {
      const response = await api.put(`/sessions/${sessionId}/title`, { title });
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Delete session
  deleteSession: async (sessionId) => {
    try {
      const response = await api.delete(`/sessions/${sessionId}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

// Chat API endpoints
export const chatAPI = {
  // Send a question and get answer with session support
  sendMessage: async (message, sessionId = null) => {
    try {
      const response = await api.post('/chat', {
        question: message,
        session_id: sessionId
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Optional: Stream response (if implementing WebSocket/SSE)
  streamMessage: async (message, onChunk, onComplete, onError) => {
    try {
      const response = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: message }),
      });

      if (!response.ok) {
        throw new Error('Stream request failed');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();

        if (done) {
          if (onComplete) onComplete();
          break;
        }

        const chunk = decoder.decode(value, { stream: true });
        if (onChunk) onChunk(chunk);
      }
    } catch (error) {
      if (onError) onError(error);
      throw error;
    }
  },
};

// Document API endpoints
export const documentAPI = {
  // Upload documents
  uploadDocument: async (file, onProgress) => {
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await api.post('/documents/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress) {
            const percentCompleted = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            onProgress(percentCompleted);
          }
        },
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get all documents
  getDocuments: async () => {
    try {
      const response = await api.get('/documents');
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Delete a document
  deleteDocument: async (filename) => {
    try {
      const response = await api.delete(`/documents/${filename}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

export default api;
