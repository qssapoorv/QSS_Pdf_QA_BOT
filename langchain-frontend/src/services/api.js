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
    // You can add auth tokens here if needed
    // const token = localStorage.getItem('token');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }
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
      // Server responded with error status
      const { status, data } = error.response;

      // Preserve the actual error detail from backend
      error.message = data.detail || data.message || error.message;

      // Log the full error for debugging
      console.error('API Error:', {
        status,
        message: error.message,
        data
      });
    } else if (error.request) {
      // Request made but no response received
      error.message = 'No response from server. Please check your connection.';
      console.error('No response received:', error.request);
    } else {
      // Error in request setup
      error.message = error.message || 'Error setting up request';
      console.error('Request setup error:', error.message);
    }

    return Promise.reject(error);
  }
);

// Chat API endpoints
export const chatAPI = {
  // Send a question and get answer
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

// Session API endpoints
export const sessionAPI = {
  // Get all chat sessions
  getAllSessions: async () => {
    try {
      const response = await api.get('/sessions');
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Get a specific session with messages
  getSession: async (sessionId) => {
    try {
      const response = await api.get(`/sessions/${sessionId}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Create a new session
  createSession: async (title = 'New Chat') => {
    try {
      const response = await api.post('/sessions', { title });
      return response.data;
    } catch (error) {
      throw error;
    }
  },

  // Delete a session
  deleteSession: async (sessionId) => {
    try {
      const response = await api.delete(`/sessions/${sessionId}`);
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
  deleteDocument: async (documentId) => {
    try {
      const response = await api.delete(`/documents/${documentId}`);
      return response.data;
    } catch (error) {
      throw error;
    }
  },
};

export default api;
