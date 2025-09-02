import React from 'react';
import './App.css';

function SessionIntro({ selectedSession, userName, motherTongue, selectedLanguage, onStartSession }) {
  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
          <h1>Session Introduction: {selectedSession ? selectedSession.title : 'Language Learning'}</h1>
          {userName && <p className="user-greeting">Hello, {userName}!</p>}
          {motherTongue && selectedLanguage && (
            <p className="language-display">
              Learning: {selectedLanguage.charAt(0).toUpperCase() + selectedLanguage.slice(1)} 
              (Native: {motherTongue.charAt(0).toUpperCase() + motherTongue.slice(1)})
            </p>
          )}
        </div>

        {selectedSession && (
          <div className="session-intro-content">
            <div className="session-info">
              <span className="session-level-badge">{selectedSession.level}</span>
              <p className="session-description-text">{selectedSession.description}</p>
              {selectedSession.starting_message_eng && (
                <div className="starting-message">
                  <h4>Session Introduction:</h4>
                  <p className="starting-message-text">
                    {selectedSession.starting_message_ger && selectedLanguage === 'German' 
                      ? selectedSession.starting_message_ger 
                      : selectedSession.starting_message_eng}
                  </p>
                </div>
              )}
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
