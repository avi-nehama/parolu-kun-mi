import React, { useState } from 'react';
import './App.css';

function App() {
  const [text, setText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [audioUrl, setAudioUrl] = useState(null);
  const [chatResponse, setChatResponse] = useState(null);
  const [error, setError] = useState(null);

  const handleTextChange = (e) => {
    setText(e.target.value);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!text.trim()) {
      setError('Please enter some text');
      return;
    }

    setIsLoading(true);
    setError(null);
    setAudioUrl(null);

    try {
      const response = await fetch('http://localhost:8000/speech', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: text }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // Get the audio blob from the response
      const audioBlob = await response.blob();
      const audioUrl = URL.createObjectURL(audioBlob);
      setAudioUrl(audioUrl);
      
      console.log('Audio generated successfully');
    } catch (err) {
      setError(`Error: ${err.message}`);
      console.error('Error sending text:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleGetReply = async () => {
    if (!text.trim()) {
      setError('Please enter some text first');
      return;
    }

    setIsChatLoading(true);
    setError(null);
    setChatResponse(null);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: text }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setChatResponse(data);
      console.log('Chat response received:', data);
    } catch (err) {
      setError(`Error: ${err.message}`);
      console.error('Error getting chat reply:', err);
    } finally {
      setIsChatLoading(false);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
          <h1>Parolu: your language learning partner</h1>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="input-group">
            <label htmlFor="textInput">Enter your text:</label>
            <textarea
              id="textInput"
              value={text}
              onChange={handleTextChange}
              placeholder="Type your text here..."
              rows="5"
              cols="50"
              disabled={isLoading || isChatLoading}
            />
          </div>
          <div className="button-group">
            <button 
              type="submit" 
              className="submit-btn"
              disabled={isLoading || isChatLoading}
            >
              {isLoading ? 'Generating Audio...' : 'Generate Speech'}
            </button>
            <button 
              type="button" 
              className="chat-btn"
              onClick={handleGetReply}
              disabled={isLoading || isChatLoading}
            >
              {isChatLoading ? 'Getting Reply...' : 'Get Reply'}
            </button>
          </div>
        </form>
        
        {error && (
          <div className="error">
            <h3>Error:</h3>
            <p>{error}</p>
          </div>
        )}
        
        {chatResponse && (
          <div className="chat-response">
            <h3>Chat Reply:</h3>
            <div className="response-content">
              {typeof chatResponse === 'string' ? (
                <p>{chatResponse}</p>
              ) : (
                <pre>{JSON.stringify(chatResponse, null, 2)}</pre>
              )}
            </div>
          </div>
        )}
        
        {audioUrl && (
          <div className="audio-player">
            <h3>Generated Audio:</h3>
            <audio controls className="audio-element">
              <source src={audioUrl} type="audio/mpeg" />
              Your browser does not support the audio element.
            </audio>
            <div className="audio-actions">
              <a 
                href={audioUrl} 
                download="generated-speech.mp3"
                className="download-btn"
              >
                Download Audio
              </a>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
