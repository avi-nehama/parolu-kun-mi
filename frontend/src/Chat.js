import React, { useState, useRef } from 'react';
import { API_BASE_URL } from './constants';
import './App.css';

function Chat({ userName, selectedLanguage, motherTongue, selectedSession, isExistingUser, onBackToLobby }) {
  const [text, setText] = useState('');
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [audioUrl, setAudioUrl] = useState(null);
  const [error, setError] = useState(null);
  const [showWelcomeBack, setShowWelcomeBack] = useState(isExistingUser);
  const [userMessages, setUserMessages] = useState([]);
  const [teacherResponses, setTeacherResponses] = useState([]);
  const audioRef = useRef(null);
  const chatMessagesRef = useRef(null);

  const handleTextChange = (e) => {
    const newValue = e.target.value;
    if (newValue.length <= 50) {
      setText(newValue);
    }
  };

  const handleCloseToast = () => {
    setShowWelcomeBack(false);
  };

  // Function to scroll chat to bottom
  const scrollToBottom = () => {
    if (chatMessagesRef.current) {
      chatMessagesRef.current.scrollTop = chatMessagesRef.current.scrollHeight;
    }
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

  // Initialize teacher responses with starting_message_ger when component loads
  React.useEffect(() => {
    if (selectedSession && selectedSession.starting_message_ger) {
      const initialResponse = {
        id: Date.now(),
        text: selectedSession.starting_message_ger,
        timestamp: new Date(),
        audioFilename: null
      };
      setTeacherResponses([initialResponse]);
    }
  }, [selectedSession]);

  // Scroll to bottom whenever messages change
  React.useEffect(() => {
    scrollToBottom();
  }, [userMessages, teacherResponses]);

  const handleGetReply = async () => {
    if (!text.trim()) {
      setError('Please enter some text first');
      return;
    }

    // Add user message to chat
    const userMessage = {
      id: Date.now(),
      text: text.trim(),
      timestamp: new Date()
    };
    setUserMessages(prev => [...prev, userMessage]);

    setIsChatLoading(true);
    setError(null);
    setAudioUrl(null);

    try {
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        mode: 'cors',
        body: JSON.stringify({
          text: text,
          username: userName
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      // Extract the text field from the response
      const responseText = data.text || data;
      
      // Add teacher response to chat
      const teacherResponse = {
        id: Date.now(),
        text: responseText,
        timestamp: new Date(),
        audioFilename: data.audio_filename || null
      };
      setTeacherResponses(prev => [...prev, teacherResponse]);
      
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
      setText(''); // Clear the input after sending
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
          <div className="chat-messages" ref={chatMessagesRef}>
            {error && (
              <div className="error-message">
                <p>{error}</p>
              </div>
            )}
            
            {/* All Messages Sorted by Timestamp */}
            {(() => {
              // Create welcome message if no responses exist
              const welcomeMessage = teacherResponses.length === 0 ? {
                id: 'welcome',
                text: `Welcome to Your Language Session! 👋\n\nReady to practice ${selectedLanguage}? Type your message below and I'll help you learn!`,
                timestamp: new Date(0), // Set to earliest time
                type: 'welcome'
              } : null;
              
              // Combine all messages including welcome
              const allMessages = [
                ...(welcomeMessage ? [welcomeMessage] : []),
                ...userMessages,
                ...teacherResponses
              ];
              
              // Sort by timestamp (now properly sorting Date objects)
              return allMessages
                .sort((a, b) => a.timestamp - b.timestamp)
                .map((message) => {
                  if (message.type === 'welcome') {
                    return (
                      <div key={message.id} className="teacher-message-bubble">
                        <h3>Welcome to Your Language Session! 👋</h3>
                        <div className="message-content welcome-message">
                          <p>Ready to practice {selectedLanguage}? Type your message below and I'll help you learn!</p>
                        </div>
                      </div>
                    );
                  }
                  
                  const isUserMessage = userMessages.some(um => um.id === message.id);
                  return (
                    <div key={message.id} className={isUserMessage ? "user-message-bubble" : "teacher-message-bubble"}>
                      <div className="message-content">
                        <p>{message.text}</p>
                      </div>
                      <div className="message-timestamp">{message.timestamp.toLocaleTimeString()}</div>
                    </div>
                  );
                });
            })()}

            {/* Audio for latest teacher response */}
            {teacherResponses.length > 0 && teacherResponses[teacherResponses.length - 1].audioFilename && audioUrl && (
              <div className="audio-message-bubble">
                <h4>Listen to Reply:</h4>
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
            
            {/* Typing Animation */}
            {isChatLoading && (
              <div className="typing-animation">
                <div className="typing-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                <span className="typing-text">Teacher is typing...</span>
              </div>
            )}
          </div>
          
          <div className="chat-input-section">
            <div className="input-container">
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
                placeholder="Type a message..."
                rows="1"
                maxLength="50"
                disabled={isChatLoading}
              />
              <div className="char-counter">
                {text.length}/50
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Chat;
