import React, { useState, useEffect } from 'react';
import { FaPlus, FaTrash, FaEdit, FaCheck, FaTimes } from 'react-icons/fa';
import { sessionAPI } from '../services/api';

const Sidebar = ({ currentSessionId, onSessionSelect, onNewChat, refreshTrigger }) => {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [editingSessionId, setEditingSessionId] = useState(null);
  const [editTitle, setEditTitle] = useState('');

  useEffect(() => {
    loadSessions();
  }, []);

  // Refresh sessions when refreshTrigger changes
  useEffect(() => {
    if (refreshTrigger > 0) {
      loadSessions();
    }
  }, [refreshTrigger]);

  const loadSessions = async () => {
    try {
      setLoading(true);
      const data = await sessionAPI.getAllSessions();
      setSessions(data);
    } catch (error) {
      console.error('Error loading sessions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleNewChat = async () => {
    onNewChat(null);
  };

  const handleDeleteSession = async (sessionId, e) => {
    e.stopPropagation();
    if (!window.confirm('Are you sure you want to delete this chat?')) {
      return;
    }

    try {
      await sessionAPI.deleteSession(sessionId);
      setSessions(sessions.filter(s => s.id !== sessionId));
      if (currentSessionId === sessionId) {
        onNewChat(null);
      }
    } catch (error) {
      console.error('Error deleting session:', error);
    }
  };

  const startEditing = (session, e) => {
    e.stopPropagation();
    setEditingSessionId(session.id);
    setEditTitle(session.title);
  };

  const saveTitle = async (sessionId, e) => {
    e.stopPropagation();
    try {
      await sessionAPI.updateSessionTitle(sessionId, editTitle);
      setSessions(sessions.map(s =>
        s.id === sessionId ? { ...s, title: editTitle } : s
      ));
      setEditingSessionId(null);
    } catch (error) {
      console.error('Error updating title:', error);
    }
  };

  const cancelEditing = (e) => {
    e.stopPropagation();
    setEditingSessionId(null);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (days === 0) return 'Today';
    if (days === 1) return 'Yesterday';
    if (days < 7) return `${days} days ago`;
    return date.toLocaleDateString();
  };

  return (
    <div className="h-full bg-gray-900 text-white flex flex-col">
      {/* New Chat Button */}
      <div className="p-4 border-b border-gray-700">
        <button
          onClick={handleNewChat}
          className="w-full flex items-center gap-2 px-4 py-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors duration-200"
        >
          <FaPlus size={16} />
          <span className="font-medium">New Chat</span>
        </button>
      </div>

      {/* Sessions List */}
      <div className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-gray-900">
        {loading ? (
          <div className="p-4 text-center text-gray-400">Loading...</div>
        ) : sessions.length === 0 ? (
          <div className="p-4 text-center text-gray-400 text-sm">
            No chat history yet
          </div>
        ) : (
          <div className="p-2">
            {sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => onSessionSelect(session.id)}
                className={`group relative p-3 mb-2 rounded-lg cursor-pointer transition-all duration-200 ${
                  currentSessionId === session.id
                    ? 'bg-gray-700'
                    : 'hover:bg-gray-800'
                }`}
              >
                {editingSessionId === session.id ? (
                  <div className="flex items-center gap-2" onClick={(e) => e.stopPropagation()}>
                    <input
                      type="text"
                      value={editTitle}
                      onChange={(e) => setEditTitle(e.target.value)}
                      className="flex-1 bg-gray-600 text-white px-2 py-1 rounded text-sm outline-none"
                      autoFocus
                    />
                    <button
                      onClick={(e) => saveTitle(session.id, e)}
                      className="text-green-400 hover:text-green-300"
                    >
                      <FaCheck size={14} />
                    </button>
                    <button
                      onClick={cancelEditing}
                      className="text-red-400 hover:text-red-300"
                    >
                      <FaTimes size={14} />
                    </button>
                  </div>
                ) : (
                  <>
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex-1 min-w-0">
                        <h3 className="text-sm font-medium truncate">
                          {session.title}
                        </h3>
                        {session.last_message && (
                          <p className="text-xs text-gray-400 truncate mt-1">
                            {session.last_message}
                          </p>
                        )}
                        <p className="text-xs text-gray-500 mt-1">
                          {formatDate(session.updated_at)}
                        </p>
                      </div>

                      <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        <button
                          onClick={(e) => startEditing(session, e)}
                          className="p-1 hover:bg-gray-600 rounded"
                          title="Edit title"
                        >
                          <FaEdit size={12} />
                        </button>
                        <button
                          onClick={(e) => handleDeleteSession(session.id, e)}
                          className="p-1 hover:bg-gray-600 rounded text-red-400"
                          title="Delete chat"
                        >
                          <FaTrash size={12} />
                        </button>
                      </div>
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Sidebar;
