import React, { useState, useRef } from 'react';
import { API_BASE_URL } from './constants';
import './App.css';

function Chat({ userName, selectedLanguage, motherTongue, selectedSession, isExistingUser, onBackToLobby }) {
  const [text, setText] = useState('');
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [chatResponse, setChatResponse] = useState(null);
  const [audioUrl, setAudioUrl] = useState(null);
  const [error, setError] = useState(null);
  const [showWelcomeBack, setShowWelcomeBack] = useState(isExistingUser);
  const audioRef = useRef(null);

  const handleTextChange = (e) => {
    const newValue = e.target.value;
    if (newValue.length <= 50) {
      setText(newValue);
    }
  };

  const handleCloseToast = () => {
    setShowWelcomeBack(false);
  };

  // Auto-hide toast after 5 seconds
  React.useEffect(() => {
    if (showWelcomeBack) {
      const timer = setTimeout(() => {
        setShowWelcomeBack(false);
      }, 5000);
      return () => clearTimeout(timer);
    }
  }, [showWelcomeBack]);

  // Initialize chatResponse with starting_message_ger when component loads
  React.useEffect(() => {
    if (selectedSession && selectedSession.starting_message_ger) {
      setChatResponse(selectedSession.starting_message_ger);
    }
  }, [selectedSession]);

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
      const response = await fetch(`${API_BASE_URL}/chat`, {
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
          const audioResponse = await fetch(`${API_BASE_URL}/speech?audio_filename=${data.audio_filename}`);
          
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
      {/* Top Navigation Strip */}
      <div className="top-nav-strip">
        <div className="nav-content">
          <button className="back-to-lobby-btn" onClick={onBackToLobby}>
            ← Back to Lobby
          </button>
          <div className="user-info">
            <span className="user-name">{userName}</span>
          </div>
          {motherTongue && selectedLanguage && (
            <div className="nav-language-display">
              Learning: {selectedLanguage.charAt(0).toUpperCase() + selectedLanguage.slice(1)} 
              (Native: {motherTongue.charAt(0).toUpperCase() + motherTongue.slice(1)})
            </div>
          )}
        </div>
      </div>
      
      <div className="container">
        {/* Welcome Back Toast */}
        {showWelcomeBack && (
          <div className="welcome-back-toast">
            <div className="toast-content">
              <span className="toast-message">Welcome back, {userName}! 👋</span>
              <button className="toast-close" onClick={handleCloseToast}>×</button>
            </div>
          </div>
        )}
        
        <div className="header">
          <div className="header-content">
            <h1>Parolu: {selectedSession ? selectedSession.title : 'Language Learning'}</h1>
            {selectedSession && (
              <span className="session-level-badge">{selectedSession.level}</span>
            )}
          </div>
        </div>
        
        <div className="chat-layout">
          <div className="chat-response-section">
            {error && (
              <div className="error">
                <h3>Error:</h3>
                <p>{error}</p>
              </div>
            )}
            
            <div className="chat-response">
              <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
              {chatResponse ? (
                <>
                  <div className="response-content">
                    <p>{chatResponse}</p>
                  </div>
                </>
              ) : (
                <>
                  <h3>Welcome to Your Language Session! 👋</h3>
                  <div className="response-content welcome-message">
                    <p>Ready to practice {selectedLanguage}? Type your message in the input field on the right and I'll help you learn!</p>
                  </div>
                </>
              )}
            </div>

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
          
          <div className="input-section">
            <div className="input-group">
              <label htmlFor="textInput">Enter your text:</label>
              <textarea
                id="textInput"
                value={text}
                onChange={handleTextChange}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    if (text.trim() && !isChatLoading) {
                      handleGetReply();
                    }
                  }
                }}
                placeholder="Type your text here... (Press Enter to send)"
                rows="2"
                cols="50"
                maxLength="50"
                disabled={isChatLoading}
              />
              <div className="char-counter">
                {text.length}/50 characters
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Chat;
