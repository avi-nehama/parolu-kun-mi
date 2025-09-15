import React, { useState } from 'react';
import './App.css';

function SessionIntro({ selectedSession, userName, motherTongue, selectedLanguage, onStartSession, onBackToLobby }) {
  const [vocabularyIndex, setVocabularyIndex] = useState(0);

  const vocabularyItems = selectedSession && selectedSession.vocabulary ? selectedSession.vocabulary : [];
  const hasVocabulary = vocabularyItems.length > 0;
  const currentVocabulary = hasVocabulary ? vocabularyItems[Math.min(vocabularyIndex, vocabularyItems.length - 1)] : null;

  const goPrev = () => {
    if (vocabularyIndex > 0) {
      setVocabularyIndex(vocabularyIndex - 1);
    }
  };

  const goNext = () => {
    if (vocabularyIndex < vocabularyItems.length - 1) {
      setVocabularyIndex(vocabularyIndex + 1);
    }
  };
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
              <p className="session-description-text">
                <span className="objective-caption">Your objective: </span>
                {selectedSession.user_objective}
              </p>
            </div>

            {hasVocabulary && (
              <div className="vocabulary-section">
                <h4>Useful Vocabulary & Phrases</h4>
                {currentVocabulary && (
                  <div className="vocabulary-grid">
                    <div className="vocabulary-item">
                      <div className="word">{currentVocabulary.word}</div>
                      <div className="translation">{currentVocabulary.German}</div>
                    </div>
                  </div>
                )}
                <div className="vocabulary-controls">
                  <button
                    className="px-4 py-2 rounded-md bg-gray-200 text-gray-800 hover:bg-gray-300 disabled:bg-gray-100 disabled:text-gray-400 disabled:cursor-not-allowed transition"
                    onClick={goPrev}
                    disabled={vocabularyIndex === 0}
                  >
                    Previous
                  </button>
                  <span className="vocabulary-counter">{vocabularyIndex + 1} / {vocabularyItems.length}</span>
                  <button
                    className="px-4 py-2 rounded-md bg-indigo-600 text-white hover:bg-indigo-700 disabled:bg-indigo-300 disabled:cursor-not-allowed transition"
                    onClick={goNext}
                    disabled={vocabularyIndex >= vocabularyItems.length - 1}
                  >
                    Next
                  </button>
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
