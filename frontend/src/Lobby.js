import React, { useState, useEffect, useCallback } from 'react';
import { API_BASE_URL } from './constants';
import './App.css';

function Lobby({ userName, motherTongue, practiceLanguage, onSessionSelect, onPracticeLanguageUpdate }) {
  const [sessionSetups, setSessionSetups] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentPracticeLanguage, setCurrentPracticeLanguage] = useState(practiceLanguage);


  const fetchSessionSetups = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      const response = await fetch(`${API_BASE_URL}/session-setups`, {
        method: 'GET',
        mode: 'cors',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const data = await response.json();
        setSessionSetups(data);
      } else {
        throw new Error('Failed to fetch session setups');
      }
    } catch (err) {
      console.error('Error fetching session setups:', err);
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const fetchUserSettings = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/user-settings?user_id=${encodeURIComponent(userName)}`, {
        method: 'GET',
        mode: 'cors',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (response.ok) {
        const userSettings = await response.json();
        if (userSettings.practice_language) {
          setCurrentPracticeLanguage(userSettings.practice_language);
          onPracticeLanguageUpdate(userSettings.practice_language);
        }
      } else if (response.status !== 404) {
        console.warn('Failed to fetch user settings:', response.status);
      }
    } catch (err) {
      console.warn('Error fetching user settings:', err);
    }
  }, [userName, onPracticeLanguageUpdate]);

  useEffect(() => {
    fetchSessionSetups();
    fetchUserSettings();
  }, [fetchSessionSetups, fetchUserSettings]);

  const handleSessionSelect = (sessionSetup) => {
    onSessionSelect(sessionSetup);
  };

  if (isLoading) {
    return (
      <div className="App">
        <div className="container">
          <div className="header">
            <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
            <h1>Loading Sessions...</h1>
            <p>Please wait while we prepare your learning sessions</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="App">
        <div className="container">
          <div className="header">
            <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
            <h1>Error Loading Sessions</h1>
            <p>{error}</p>
            <button onClick={fetchSessionSetups} className="lets-go-btn">
              Try Again
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
          <p>Choose a practice session to begin your {currentPracticeLanguage} journey</p>
        </div>
        
        <div className="lobby-section">
          <div className="filters-strip">
            <div className="filter-options">
              <button className="filter-btn active">All</button>
              <button className="filter-btn">Beginner</button>
              <button className="filter-btn">Intermediate</button>
              <button className="filter-btn">Advanced</button>
            </div>
          </div>
          <div className="session-grid">
            {sessionSetups.map((session) => (
              <div 
                key={session.id} 
                className="session-option"
                onClick={() => handleSessionSelect(session)}
              >
                <div className="session-header">
                  <h3>{session.title}</h3>
                  <span className="session-level">{session.level}</span>
                </div>
                <p className="session-description">{session.description}</p>
                <div className="session-footer">
                  <button className="start-session-btn">
                    Start Session
                  </button>
                </div>
              </div>
            ))}
          </div>
          
          {sessionSetups.length === 0 && (
            <div className="no-sessions">
              <p>No sessions available at the moment.</p>
              <button onClick={fetchSessionSetups} className="lets-go-btn">
                Refresh
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Lobby;
