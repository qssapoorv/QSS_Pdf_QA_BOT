export default function Message({ message }) {
  const getLabel = () => {
    if (message.role === 'user') return 'You';
    if (message.role === 'error') return 'Error';
    return 'AI';
  };

  return (
    <div className={`message ${message.role}`}>
      <div className="message-content">
        <strong>{getLabel()}:</strong>
        <p style={{ whiteSpace: 'pre-wrap' }}>{message.content}</p>
      </div>
    </div>
  );
}
