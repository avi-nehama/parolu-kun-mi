import React, { useState } from 'react';
import './App.css';

function PracticeLanguageSelection({ userName, motherTongue, onLanguageSelect }) {
  const [selectedLanguage, setSelectedLanguage] = useState('');

  const languages = [
    // { code: 'english', name: 'English', flag: "🇬🇧" },
    { code: 'spanish', name: 'Spanish', flag: '🇪🇸' },
    { code: 'french', name: 'French', flag: '🇫🇷' },
    { code: 'german', name: 'German', flag: '🇩🇪' },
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
          <h1>Choose Language to Practice</h1>
          <p className="user-greeting">Hello, {userName}!</p>
          <p>What language would you like to practice?</p>
        </div>
        
        <div className="language-selection">
          <div className="language-grid">
            {languages.map((language) => (
              <button
                key={language.code}
                className={`language-option ${selectedLanguage === language.code ? 'selected' : ''} ${language.code === motherTongue ? 'disabled' : ''}`}
                onClick={() => language.code !== motherTongue && handleLanguageSelect(language.code)}
                disabled={language.code === motherTongue}
              >
                <span className="language-flag">{language.flag}</span>
                <span className="language-name">{language.name}</span>
                {language.code === motherTongue && <span className="mother-tongue-label">(Your language)</span>}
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
              Start Learning
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default PracticeLanguageSelection;
