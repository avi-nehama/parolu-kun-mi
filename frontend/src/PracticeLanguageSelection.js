import React, { useState } from 'react';
import { API_BASE_URL } from './constants';
import './App.css';

function PracticeLanguageSelection({ userName, motherTongue, onLanguageSelect }) {
  const [selectedLanguage, setSelectedLanguage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const languages = [
    // { code: 'english', name: 'English', flag: "🇬🇧" },
    { code: 'spanish', name: 'Spanish', flag: '🇪🇸' },
    { code: 'french', name: 'French', flag: '🇫🇷' },
    { code: 'german', name: 'German', flag: '🇩🇪' },
  ];

  const handleLanguageSelect = (languageCode) => {
    setSelectedLanguage(languageCode);
    setError(null); // Clear any previous errors
  };

  const handleContinue = async () => {
    if (selectedLanguage) {
      setIsLoading(true);
      setError(null);
      
      try {
        // Update user settings with the selected practice language
        const userSettings = {
          user_id: userName, // Using username as user_id
          mother_tongue: motherTongue,
          practice_language: selectedLanguage,
          gender: 'not_specified' // Keep existing value
        };

        const response = await fetch(`${API_BASE_URL}/user-settings`, {
          method: 'PUT',
          mode: 'cors',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(userSettings),
        });

        if (response.ok) {
          console.log('User settings updated successfully');
          onLanguageSelect(selectedLanguage);
        } else {
          const errorData = await response.json();
          throw new Error(errorData.detail || 'Failed to update user settings');
        }
      } catch (err) {
        console.error('Error updating user settings:', err);
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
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
                disabled={language.code === motherTongue || isLoading}
              >
                <span className="language-flag">{language.flag}</span>
                <span className="language-name">{language.name}</span>
                {language.code === motherTongue && <span className="mother-tongue-label">(Your language)</span>}
              </button>
            ))}
          </div>
          
          {error && (
            <div className="error">
              <p>{error}</p>
            </div>
          )}
          
          <div className="button-group">
            <button 
              type="button" 
              className="continue-btn"
              onClick={handleContinue}
              disabled={!selectedLanguage || isLoading}
            >
              {isLoading ? 'Saving...' : 'Start Learning'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default PracticeLanguageSelection;
