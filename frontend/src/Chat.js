import React, { useState, useRef } from 'react';
import { API_BASE_URL } from './constants';
import './App.css';

function Chat({ userName, selectedLanguage, motherTongue, selectedSession, currentPracticeSession, isExistingUser, onBackToLobby }) {
  const [text, setText] = useState('');
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [audioUrl, setAudioUrl] = useState(null);
  const [error, setError] = useState(null);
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

  // Function to scroll chat to bottom
  const scrollToBottom = () => {
    if (chatMessagesRef.current) {
      chatMessagesRef.current.scrollTop = chatMessagesRef.current.scrollHeight;
    }
  };

  // POST to /chat endpoint when component loads
  const hasInitialized = useRef(false);
  React.useEffect(() => {
    const initializeChat = async () => {
      if (userName && currentPracticeSession?.id && !hasInitialized.current) {
        hasInitialized.current = true;
        try {
          const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            mode: 'cors',
            body: JSON.stringify({
              user_id: userName,
              session_id: currentPracticeSession.id,
              practice_language: selectedLanguage,
              text: "" // Add empty text field as expected by backend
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
            audioFilename: data.audio_filename || null,
            audioUrl: data.audio_url || null
          };
          setTeacherResponses([teacherResponse]);
          
          console.log('Chat initialized successfully with response:', data);

          // If there's an audio_url in the response, fetch and play it
          if (data.audio_url) {
            try {
              console.log('Fetching audio from URL:', data.audio_url);
              const audioResponse = await fetch(data.audio_url);
              
              if (audioResponse.ok) {
                const audioBlob = await audioResponse.blob();
                const audioUrl = URL.createObjectURL(audioBlob);
                setAudioUrl(audioUrl);
                console.log('Initial audio file loaded successfully from presigned URL');
              } else {
                console.warn('Failed to load initial audio file from presigned URL:', audioResponse.status);
              }
            } catch (audioError) {
              console.error('Error loading initial audio from presigned URL:', audioError);
            }
          }
        } catch (err) {
          console.error('Error initializing chat:', err);
          hasInitialized.current = false; // Reset on error to allow retry
        }
      }
    };

    initializeChat();
  }, [userName, currentPracticeSession, selectedLanguage]);


  // Scroll to bottom whenever messages change
  React.useEffect(() => {
    scrollToBottom();
  }, [userMessages, teacherResponses]);

  // Handle audio playback when audioUrl changes
  React.useEffect(() => {
    if (audioUrl && audioRef.current) {
      audioRef.current.src = audioUrl;
      audioRef.current.load(); // Reload the audio element with new source
      
      // Auto-play the audio
      const playAudio = async () => {
        try {
          await audioRef.current.play();
          console.log('Audio played successfully');
        } catch (error) {
          console.warn('Auto-play failed:', error);
        }
      };
      
      playAudio();
    }
  }, [audioUrl]);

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
          user_id: userName,
          session_id: currentPracticeSession?.id,
          practice_language: selectedLanguage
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
        audioFilename: data.audio_filename || null,
        audioUrl: data.audio_url || null
      };
      setTeacherResponses(prev => [...prev, teacherResponse]);
      
      console.log('Chat response received:', data);

      // If there's an audio_url in the response, fetch and play it
      if (data.audio_url) {
        try {
          console.log('Fetching audio from URL:', data.audio_url);
          const audioResponse = await fetch(data.audio_url);
          
          if (audioResponse.ok) {
            const audioBlob = await audioResponse.blob();
            const audioUrl = URL.createObjectURL(audioBlob);
            setAudioUrl(audioUrl);
            console.log('Audio file loaded successfully from presigned URL');
          } else {
            console.warn('Failed to load audio file from presigned URL:', audioResponse.status);
          }
        } catch (audioError) {
          console.error('Error loading audio from presigned URL:', audioError);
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
    <div className="App chat-page">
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
            </div>
          )}
        </div>
      </div>
      
      <div className="container">
        
        <div className="chat-layout">
          <div className="chat-main">
            <div className="chat-messages" ref={chatMessagesRef}>
            {error && (
              <div className="error-message">
                <p>{error}</p>
              </div>
            )}
            
            {/* Show spinner when no responses exist */}
            {teacherResponses.length === 0 && (
              <div className="spinner-container">
                <div className="spinner"></div>
                <p className="spinner-text">Loading your language session...</p>
              </div>
            )}

            {/* All Messages Sorted by Timestamp */}
            {(() => {
              // Combine all messages
              const allMessages = [
                ...userMessages,
                ...teacherResponses
              ];
              
              // Sort by timestamp (now properly sorting Date objects)
              return allMessages
                .sort((a, b) => a.timestamp - b.timestamp)
                .map((message) => {
                  const isUserMessage = userMessages.some(um => um.id === message.id);
                  return (
                    <div key={message.id} className={isUserMessage ? "user-message-bubble" : "teacher-message-bubble"}>
                      <div className="message-content">
                        <p>{message.text}</p>
                      </div>
                      <div className="message-footer">
                        <div className="message-timestamp">{message.timestamp.toLocaleTimeString()}</div>
                        {!isUserMessage && (
                          <div className="speaker-icon">
                            <img 
                              src="/ear-icon.png" 
                              alt="Speaker" 
                              className="speaker-icon-img"
                            />
                          </div>
                        )}
                      </div>
                    </div>
                  );
                });
            })()}

            {/* Hidden audio element for programmatic playback */}
            <audio ref={audioRef} style={{ display: 'none' }} preload="auto">
              Your browser does not support the audio element.
            </audio>
            
            {/* Typing Animation */}
            {isChatLoading && (
              <div className="typing-animation">
                <div className="typing-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                <span className="typing-text">Parolu is typing...</span>
              </div>
            )}
          </div>
          
          <div className="chat-input-section">
            <div className="input-container">
              <div className="input-row">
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
                  rows="2"
                  maxLength="50"
                  disabled={isChatLoading}
                />
                <div className="input-icons">
                  <img 
                    src="/microphone-342.png" 
                    alt="Microphone" 
                    className="input-icon microphone-icon"
                  />
                  <img 
                    src="/teacher-5537.png" 
                    alt="Teacher" 
                    className="input-icon teacher-icon"
                  />
                </div>
              </div>
              <div className="char-counter">
                {text.length}/50
              </div>
            </div>
          </div>
          </div>
        </div>
      </div>
      <div>----</div>
      {/* Roadmap Sidebar */}
      <div className="roadmap-sidebar">
      <div className="header">
          <div className="header-content">
            <h3>Parolu: {selectedSession ? selectedSession.title : 'Language Learning'}</h3>
          </div>
        </div>

        <div className="roadmap-header">
          <h3>Session Objectives</h3>
        </div>
        <div className="roadmap-content">
          <div className="objective-item">
            <div className="objective-icon">🎯</div>
            <div className="objective-text">
              <p>{selectedSession?.user_objective || 'Complete the conversation practice'}</p>
            </div>
          </div>
          
          <div className="objective-section">
            <h4>Useful Vocab</h4>
            <div className="skills-list">
              {selectedSession?.vocabulary?.slice(0, 5).map((item, index) => (
                <div key={index} className="skill-item">
                  <span className="skill-word">{item.word}</span>
                  <span className="skill-translation">{item[selectedLanguage] || item.German}</span>
                </div>
              )) || (
                <div className="skill-item">
                  <span className="skill-word">Conversation</span>
                  <span className="skill-translation">Practice speaking</span>
                </div>
              )}
            </div>
          </div>
          
          <div className="objective-section">
            <h4>Tip of the Day</h4>
            <ul className="tips-list">
              <li>Don't worry about making mistakes - keep practicing!</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Chat;
