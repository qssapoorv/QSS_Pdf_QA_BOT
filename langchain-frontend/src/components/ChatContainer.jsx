import React, { useState, useEffect, useRef } from 'react';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import TypingIndicator from './TypingIndicator';
import ErrorMessage from './ErrorMessage';
import Sidebar from './Sidebar';
import SuggestedQuestions from './SuggestedQuestions';
import { chatAPI, sessionAPI } from '../services/api';
import { FaBars, FaTimes } from 'react-icons/fa';
import logo from '../images/logo.png';

const ChatContainer = () => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [latestMessageId, setLatestMessageId] = useState(null);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [refreshSidebar, setRefreshSidebar] = useState(0);
  const messagesEndRef = useRef(null);
  const messagesContainerRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  // Add welcome message on mount (only when no session is selected)
  useEffect(() => {
    if (!currentSessionId) {
      setMessages([]);
    }
  }, [currentSessionId]);

  // Load session messages when session is selected
  const loadSession = async (sessionId) => {
    try {
      const session = await sessionAPI.getSession(sessionId);
      const loadedMessages = session.messages.map(msg => ({
        id: msg.id,
        text: msg.content,
        isUser: msg.is_user,
        timestamp: msg.created_at,
        sources: msg.sources || [],
      }));
      setMessages(loadedMessages);
      setCurrentSessionId(sessionId);
    } catch (error) {
      console.error('Error loading session:', error);
      setError('Failed to load chat session');
    }
  };

  const handleNewChat = (sessionId = null) => {
    setCurrentSessionId(sessionId);
    setMessages([]);
  };

  const handleSuggestedQuestion = (question) => {
    handleSendMessage(question);
  };

  const handleSendMessage = async (messageText) => {
    // Clear any previous errors
    setError(null);

    // Add user message
    const userMessage = {
      id: Date.now(),
      text: messageText,
      isUser: true,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // Set loading state
    setIsLoading(true);

    console.log('Sending message:', messageText);

    try {
      // Call API with session ID
      console.log('Calling chatAPI.sendMessage...');
      const response = await chatAPI.sendMessage(messageText, currentSessionId);
      console.log('Received response:', response);

      // Update session ID if it's a new chat
      if (!currentSessionId && response.session_id) {
        setCurrentSessionId(response.session_id);
        // Trigger sidebar refresh to show the new session
        setRefreshSidebar(prev => prev + 1);
      }

      // Add assistant response
      const assistantMessageId = Date.now() + 1;
      const assistantMessage = {
        id: assistantMessageId,
        text: response.answer || response.message || 'I apologize, but I could not generate a response.',
        isUser: false,
        timestamp: new Date().toISOString(),
        sources: response.sources || [],
      };

      setLatestMessageId(assistantMessageId);
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      debugger;
      console.error('Error sending message:', err);
      if(err.response?.status != 404) {
        console.error('Error details:', {
          message: err.message,
          response: err.response,
          status: err.response?.status,
          data: err.response?.data
        });
        setError(err.message || 'Failed to send message. Please try again.');
      }

      // Optionally add error message to chat
      const errorMessage = {
        id: Date.now() + 1,
        text: err.response?.data?.detail || 'I apologize, but I encountered an error processing your request. Please try again.',
        isUser: false,
        timestamp: new Date().toISOString(),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      console.log('Request completed, setting isLoading to false');
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <div
        className={`${
          sidebarOpen ? 'w-64' : 'w-0'
        } transition-all duration-300 overflow-hidden`}
      >
        <Sidebar
          currentSessionId={currentSessionId}
          onSessionSelect={loadSession}
          onNewChat={handleNewChat}
          refreshTrigger={refreshSidebar}
        />
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Sticky Header */}
        <div className="sticky top-0 z-10 bg-white border-b border-gray-200 shadow-sm">
          <div className="px-4 py-4">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                {sidebarOpen ? <FaTimes size={20} /> : <FaBars size={20} />}
              </button>
              <img
                src={logo}
                alt="QSS Technosoft Logo"
                className="h-12 w-auto object-contain"
              />
              <div>
                <h1 className="text-xl font-bold text-gray-900">QSSense</h1>
                <p className="text-sm text-gray-500">Ask questions about QSS Technosoft</p>
              </div>
            </div>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <ErrorMessage message={error} onClose={() => setError(null)} />
        )}

        {/* Messages Container */}
        <div
          ref={messagesContainerRef}
          className="flex-1 overflow-y-auto scrollbar-thin px-4 py-6"
        >
          <div className="max-w-4xl mx-auto space-y-2">
            {messages.length === 0 && !isLoading && (
              <SuggestedQuestions onQuestionClick={handleSuggestedQuestion} />
            )}

            {messages.map((msg) => (
              <ChatMessage
                key={msg.id}
                message={msg.text}
                isUser={msg.isUser}
                timestamp={msg.timestamp}
                enableTyping={msg.id === latestMessageId}
              />
            ))}

            {isLoading && <TypingIndicator />}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <ChatInput
          onSendMessage={handleSendMessage}
          disabled={isLoading}
          placeholder="Ask a question about QSS Technosoft..."
        />
      </div>
    </div>
  );
};

export default ChatContainer;
