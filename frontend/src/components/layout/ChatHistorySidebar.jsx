import { useState, useEffect } from 'react';
import { FiMessageSquare, FiTrash2, FiPlus, FiChevronLeft, FiChevronRight } from 'react-icons/fi';
import { sessionAPI } from '../../api/api';

const ChatHistorySidebar = ({ currentSessionId, onSelectSession, onNewChat, isCollapsed, onToggleCollapse }) => {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Load sessions on mount
  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await sessionAPI.getSessions(50);
      setSessions(data);
    } catch (err) {
      console.error('Error loading sessions:', err);
      setError('Failed to load chat history');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSession = async (sessionId, event) => {
    event.stopPropagation(); // Prevent session selection when deleting

    if (!window.confirm('Delete this chat session?')) {
      return;
    }

    try {
      await sessionAPI.deleteSession(sessionId);
      setSessions(sessions.filter(s => s.id !== sessionId));

      // If deleted session was current, trigger new chat
      if (sessionId === currentSessionId) {
        onNewChat();
      }
    } catch (err) {
      console.error('Error deleting session:', err);
      alert('Failed to delete session');
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;

    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  if (isCollapsed) {
    return (
      <div className="w-16 bg-gray-900 border-r border-gray-700 flex flex-col items-center py-4">
        <button
          onClick={onToggleCollapse}
          className="p-3 hover:bg-gray-800 rounded-lg mb-4 text-gray-400 hover:text-white transition-colors"
          title="Expand sidebar"
        >
          <FiChevronRight size={20} />
        </button>

        <button
          onClick={onNewChat}
          className="p-3 bg-blue-600 hover:bg-blue-700 rounded-lg mb-4 text-white transition-colors"
          title="New chat"
        >
          <FiPlus size={20} />
        </button>

        <div className="flex-1 flex flex-col gap-2 overflow-y-auto w-full px-2">
          {sessions.slice(0, 10).map((session) => (
            <button
              key={session.id}
              onClick={() => onSelectSession(session)}
              className={`p-2 rounded-lg transition-colors ${
                currentSessionId === session.id
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-400 hover:bg-gray-800 hover:text-white'
              }`}
              title={session.title}
            >
              <FiMessageSquare size={20} />
            </button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="w-80 bg-gray-900 border-r border-gray-700 flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold text-white">Chat History</h2>
          <button
            onClick={onToggleCollapse}
            className="p-2 hover:bg-gray-800 rounded-lg text-gray-400 hover:text-white transition-colors"
            title="Collapse sidebar"
          >
            <FiChevronLeft size={18} />
          </button>
        </div>

        <button
          onClick={onNewChat}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors font-medium"
        >
          <FiPlus size={18} />
          New Chat
        </button>
      </div>

      {/* Sessions List */}
      <div className="flex-1 overflow-y-auto">
        {loading ? (
          <div className="p-4 text-center text-gray-400">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500 mx-auto"></div>
            <p className="mt-2 text-sm">Loading...</p>
          </div>
        ) : error ? (
          <div className="p-4 text-center">
            <p className="text-red-400 text-sm">{error}</p>
            <button
              onClick={loadSessions}
              className="mt-2 text-blue-400 hover:text-blue-300 text-sm"
            >
              Try again
            </button>
          </div>
        ) : sessions.length === 0 ? (
          <div className="p-4 text-center text-gray-400 text-sm">
            No chat history yet.
            <br />
            Start a new conversation!
          </div>
        ) : (
          <div className="p-2">
            {sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => onSelectSession(session)}
                className={`group relative p-3 rounded-lg cursor-pointer transition-all mb-1 ${
                  currentSessionId === session.id
                    ? 'bg-blue-600 text-white'
                    : 'hover:bg-gray-800 text-gray-300'
                }`}
              >
                <div className="flex items-start gap-2">
                  <FiMessageSquare className="mt-1 flex-shrink-0" size={16} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">
                      {session.title || 'New Chat'}
                    </p>
                    <p className={`text-xs mt-1 ${
                      currentSessionId === session.id ? 'text-blue-100' : 'text-gray-500'
                    }`}>
                      {formatDate(session.updated_at)}
                      {session.message_count > 0 && ` • ${session.message_count} msgs`}
                    </p>
                  </div>

                  <button
                    onClick={(e) => handleDeleteSession(session.id, e)}
                    className={`opacity-0 group-hover:opacity-100 p-1 rounded transition-opacity ${
                      currentSessionId === session.id
                        ? 'hover:bg-blue-700 text-white'
                        : 'hover:bg-gray-700 text-gray-400 hover:text-red-400'
                    }`}
                    title="Delete chat"
                  >
                    <FiTrash2 size={14} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-3 border-t border-gray-700 text-xs text-gray-500 text-center">
        {sessions.length} chat{sessions.length !== 1 ? 's' : ''}
      </div>
    </div>
  );
};

export default ChatHistorySidebar;
