import React, { useState } from 'react';
import ChatContainer from './components/chat/ChatContainer';
import ChatHistorySidebar from './components/layout/ChatHistorySidebar';
import PDFUpload from './components/common/PDFUpload';

function App() {
  const [currentSession, setCurrentSession] = useState(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [refreshSidebar, setRefreshSidebar] = useState(0);

  const handleSelectSession = (session) => {
    setCurrentSession(session);
  };

  const handleNewChat = () => {
    setCurrentSession(null);
  };

  const handleSessionCreated = async (sessionId) => {
    // Fetch the full session object and set it as current
    try {
      const { sessionAPI } = await import('./api/api');
      const session = await sessionAPI.getSession(sessionId);
      setCurrentSession(session);
      // Trigger sidebar refresh to show new session
      setRefreshSidebar(prev => prev + 1);
    } catch (err) {
      console.error('Error fetching new session:', err);
      // Trigger sidebar refresh anyway
      setRefreshSidebar(prev => prev + 1);
    }
  };

  const handleUploadComplete = (result) => {
    console.log('PDF uploaded successfully:', result);
    alert(`PDF uploaded successfully: ${result.filename}\n\nYou can now ask questions about this document!`);
  };

  const handleToggleSidebar = () => {
    setSidebarCollapsed(!sidebarCollapsed);
  };

  return (
    <div className="App flex h-screen overflow-hidden bg-gray-900">
      {/* Chat History Sidebar */}
      <ChatHistorySidebar
        currentSessionId={currentSession?.id}
        onSelectSession={handleSelectSession}
        onNewChat={handleNewChat}
        isCollapsed={sidebarCollapsed}
        onToggleCollapse={handleToggleSidebar}
        key={refreshSidebar} // Force re-render when refreshSidebar changes
      />

      {/* Main Chat Area */}
      <div className="flex-1 overflow-hidden">
        <ChatContainer
          currentSession={currentSession}
          onSessionCreated={handleSessionCreated}
        />
      </div>

      {/* PDF Upload Button */}
      <PDFUpload onUploadComplete={handleUploadComplete} />
    </div>
  );
}

export default App;
