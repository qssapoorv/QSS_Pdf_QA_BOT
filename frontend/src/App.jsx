import Chat from './components/Chat';
import './App.css';

function App() {
  return (
    <div className="app">
      <header>
        <h1>PDF Chatbot</h1>
        <p>Ask questions about the documents</p>
      </header>

      <div className="container">
        <Chat />
      </div>
    </div>
  );
}

export default App;
