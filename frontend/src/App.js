import React, { useState, useRef } from 'react';
import './App.css';

function App() {
  const [text, setText] = useState('');
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [chatResponse, setChatResponse] = useState(null);
  const [audioUrl, setAudioUrl] = useState(null);
  const [error, setError] = useState(null);
  const audioRef = useRef(null);

  const handleTextChange = (e) => {
    setText(e.target.value);
  };

  const handleGetReply = async () => {
    if (!text.trim()) {
      setError('Please enter some text first');
      return;
    }

    setIsChatLoading(true);
    setError(null);
    setChatResponse(null);
    setAudioUrl(null);

    try {
      const response = await fetch('https://nx2ek47j8e.execute-api.us-east-1.amazonaws.com/dev/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        mode: 'cors',
        body: JSON.stringify({ text: text }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Extract the text field from the response
      const responseText = data.text || data;
      setChatResponse(responseText);
      
      console.log('Chat response received:', data);

      // If there's an audio_filename in the response, fetch the audio file
      if (data.audio_filename) {
        try {
          const audioResponse = await fetch(`http://localhost:8000/speech?audio_filename=${data.audio_filename}`);
          
          if (audioResponse.ok) {
            const audioBlob = await audioResponse.blob();
            const audioUrl = URL.createObjectURL(audioBlob);
            setAudioUrl(audioUrl);
            console.log('Audio file loaded successfully');
            
            // Auto-play the audio after a short delay to ensure it's loaded
            setTimeout(() => {
              if (audioRef.current) {
                audioRef.current.play().catch(error => {
                  console.warn('Auto-play failed:', error);
                });
              }
            }, 100);
          } else {
            console.warn('Failed to load audio file:', audioResponse.status);
          }
        } catch (audioError) {
          console.error('Error loading audio file:', audioError);
        }
      }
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
        <div className="input-section">
          <div className="input-group">
            <label htmlFor="textInput">Enter your text:</label>
            <textarea
              id="textInput"
              value={text}
              onChange={handleTextChange}
              placeholder="Type your text here..."
              rows="5"
              cols="50"
              disabled={isChatLoading}
            />
          </div>
          <div className="button-group">
            <button 
              type="button" 
              className="chat-btn"
              onClick={handleGetReply}
              disabled={isChatLoading}
            >
              {isChatLoading ? 'Getting Reply...' : 'Get Reply'}
            </button>
          </div>
        </div>
        
        {error && (
          <div className="error">
            <h3>Error:</h3>
            <p>{error}</p>
          </div>
        )}
        
        {chatResponse && (
          <div className="chat-response">
            <h3>Teacher's Reply:</h3>
            <div className="response-content">
              <p>{chatResponse}</p>
            </div>
          </div>
        )}

        {audioUrl && (
          <div className="audio-player">
            <h3>Listen to Reply:</h3>
            <audio ref={audioRef} controls className="audio-element">
              <source src={audioUrl} type="audio/mpeg" />
              Your browser does not support the audio element.
            </audio>
            <div className="audio-actions">
              <a 
                href={audioUrl} 
                download="teacher-reply.mp3"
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
