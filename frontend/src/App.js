import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import SignInPage from './SignInPage';
import { API_BASE_URL } from './constants';
import MotherTongueSelection from './MotherTongueSelection';
import PracticeLanguageSelection from './PracticeLanguageSelection';
import Lobby from './Lobby';
import SessionIntro from './SessionIntro';
import Chat from './Chat';
import './App.css';

// Wrapper component to handle navigation and state
function AppContent() {
  const [userName, setUserName] = useState('');
  const [motherTongue, setMotherTongue] = useState('');
  const [practiceLanguage, setPracticeLanguage] = useState('');
  const [selectedSession, setSelectedSession] = useState(null);
  const [currentPracticeSession, setCurrentPracticeSession] = useState(null);
  const [isExistingUser, setIsExistingUser] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();
  const location = useLocation();

  // Load state from localStorage on component mount
  useEffect(() => {
    const savedState = localStorage.getItem('paroluAppState');
    if (savedState) {
      try {
        const parsedState = JSON.parse(savedState);
        setUserName(parsedState.userName || '');
        setMotherTongue(parsedState.motherTongue || '');
        setPracticeLanguage(parsedState.practiceLanguage || '');
        setSelectedSession(parsedState.selectedSession || null);
        setCurrentPracticeSession(parsedState.currentPracticeSession || null);
        setIsExistingUser(parsedState.isExistingUser || false);
      } catch (error) {
        console.error('Error parsing saved state:', error);
      }
    }
    setIsLoading(false);
  }, []);

  // Save state to localStorage whenever it changes
  useEffect(() => {
    if (!isLoading) { // Only save after initial load
      const stateToSave = {
        userName,
        motherTongue,
        practiceLanguage,
        selectedSession,
        currentPracticeSession,
        isExistingUser
      };
      localStorage.setItem('paroluAppState', JSON.stringify(stateToSave));
    }
  }, [userName, motherTongue, practiceLanguage, selectedSession, currentPracticeSession, isExistingUser, isLoading]);

  const handleStart = (name, existingUser = false) => {
    setUserName(name);
    setIsExistingUser(existingUser);
    if (existingUser) {
      setMotherTongue('English');
      setPracticeLanguage('Spanish');
      navigate('/lobby');
    } else {
      navigate('/mother-tongue');
    }
  };

  const handleMotherTongueSelect = (language) => {
    setMotherTongue(language);
    navigate('/practice-language');
  };

  const handlePracticeLanguageSelect = (language) => {
    setPracticeLanguage(language);
    navigate('/lobby');
  };

  const handleSessionSelect = (session) => {
    setSelectedSession(session);
    navigate('/session-intro');
  };

const handleStartSession = async () => {
  try {
    if (!userName || !selectedSession?.id) {
      throw new Error('Missing user or session');
    }
    const response = await fetch(`${API_BASE_URL}/practice-sessions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userName,
        session_setup_id: selectedSession.id,
      }),
    });
    if (!response.ok) {
      throw(response.status);
    }
    
    const practiceSession = await response.json();
    setCurrentPracticeSession(practiceSession);
    navigate('/chat');
  } catch (error) {
    console.warn('Error creating practice session', error);
  }
};

const handleBackToLobby = () => {
  navigate('/lobby');
};

  // Show loading state while localStorage is being read
  if (isLoading) {
    return (
      <div className="App">
        <div className="container">
          <div className="header">
            <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
            <h1>Loading...</h1>
          </div>
        </div>
      </div>
    );
  }

  // Redirect to sign-in if no user name and not on sign-in page
  if (!userName && location.pathname !== '/') {
    return <Navigate to="/" replace />;
  }

  return (
    <div className="App">
      <Routes>
        <Route path="/" element={
          <SignInPage onStart={handleStart} />
        } />
        <Route path="/mother-tongue" element={
          <MotherTongueSelection userName={userName} onLanguageSelect={handleMotherTongueSelect} />
        } />
        <Route path="/practice-language" element={
          <PracticeLanguageSelection 
            userName={userName} 
            motherTongue={motherTongue} 
            onLanguageSelect={handlePracticeLanguageSelect} 
          />
        } />
        <Route path="/lobby" element={
          <Lobby 
            userName={userName} 
            motherTongue={motherTongue} 
            practiceLanguage={practiceLanguage}
            onSessionSelect={handleSessionSelect}
            onPracticeLanguageUpdate={(language) => setPracticeLanguage(language)}
          />
        } />
        <Route path="/session-intro" element={
          <SessionIntro 
            selectedSession={selectedSession}
            userName={userName} 
            selectedLanguage={practiceLanguage} 
            motherTongue={motherTongue}
            onStartSession={handleStartSession}
            onBackToLobby={handleBackToLobby}
          />
        } />
        <Route path="/chat" element={
          <Chat 
            userName={userName} 
            selectedLanguage={practiceLanguage} 
            motherTongue={motherTongue}
            selectedSession={selectedSession}
            currentPracticeSession={currentPracticeSession}
            isExistingUser={isExistingUser}
            onBackToLobby={handleBackToLobby}
          />
        } />
      </Routes>
    </div>
  );
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
