import React from 'react';
import './App.css';

function SessionIntro({ selectedSession, userName, motherTongue, selectedLanguage, onStartSession, onBackToLobby }) {
  return (
    <div className="App">
      {/* Top Navigation Strip (same as Chat) */}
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
        <div className="header">
          <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
          <h1>Session Introduction: {selectedSession ? selectedSession.title : 'Language Learning'}</h1>
        </div>

        {selectedSession && (
          <div className="session-intro-content">
            <div className="session-info">
              <span className="session-level-badge">{selectedSession.level}</span>
              <p className="session-description-text">{selectedSession.description}</p>
            </div>

            {selectedSession.vocabulary && (
              <div className="vocabulary-section">
                <h3>Useful Vocabulary & Phrases</h3>
                <div className="vocabulary-grid">
                  {selectedSession.vocabulary.map((item, index) => (
                    <div key={index} className="vocabulary-item">
                      <div className="word">{item.word}</div>
                      <div className="translation">{item.German}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="session-actions">
              <button className="start-session-btn" onClick={onStartSession}>
                Start Chat Session
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default SessionIntro;
