import React, { useState } from 'react';
import './App.css';

function MotherTongueSelection({ userName, onLanguageSelect }) {
  const [selectedLanguage, setSelectedLanguage] = useState('');

  const languages = [
    { code: 'english', name: 'English', flag: "🇬🇧", disabled: false },
    { code: 'spanish', name: 'Spanish', flag: '🇪🇸', disabled: true },
    { code: 'french', name: 'French', flag: '🇫🇷', disabled: true },
    { code: 'german', name: 'German', flag: '🇩🇪', disabled: true },
    // { code: 'italian', name: 'Italian', flag: '🇮🇹' },
    // { code: 'portuguese', name: 'Portuguese', flag: '🇵🇹' },
    // { code: 'japanese', name: 'Japanese', flag: '🇯🇵' },
    // { code: 'korean', name: 'Korean', flag: '🇰🇷' },
    // { code: 'chinese', name: 'Chinese', flag: '🇨🇳' },
  ];

  const handleLanguageSelect = (languageCode) => {
    setSelectedLanguage(languageCode);
  };

  const handleContinue = () => {
    if (selectedLanguage) {
      onLanguageSelect(selectedLanguage);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
          <h1>Choose Your Mother Tongue</h1>
          <p className="user-greeting">Hello, {userName}!</p>
          <p>What is your native language?</p>
        </div>
        
        <div className="language-selection">
          <div className="language-grid">
            {languages.map((language) => (
              <button
                key={language.code}
                className={`language-option ${selectedLanguage === language.code ? 'selected' : ''} ${language.disabled ? 'disabled' : ''}`}
                onClick={() => !language.disabled && handleLanguageSelect(language.code)}
                disabled={language.disabled}
              >
                <span className="language-flag">{language.flag}</span>
                <span className="language-name">{language.name}</span>
              </button>
            ))}
          </div>
          
          <div className="button-group">
            <button 
              type="button" 
              className="continue-btn"
              onClick={handleContinue}
              disabled={!selectedLanguage}
            >
              Continue
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default MotherTongueSelection;
