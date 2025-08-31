import React, { useState } from 'react';
import SignInPage from './SignInPage';
import MotherTongueSelection from './MotherTongueSelection';
import PracticeLanguageSelection from './PracticeLanguageSelection';
import Lobby from './Lobby';
import Chat from './Chat';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('signIn');
  const [userName, setUserName] = useState('');
  const [motherTongue, setMotherTongue] = useState('');
  const [practiceLanguage, setPracticeLanguage] = useState('');
  const [selectedSession, setSelectedSession] = useState(null);
  const [isExistingUser, setIsExistingUser] = useState(false);

  const handleStart = (name, existingUser = false) => {
    setUserName(name);
    setIsExistingUser(existingUser);
    if (existingUser) {
      // For existing users, go directly to lobby with default language preferences
      // They can update their preferences later if needed
      setMotherTongue('English'); // Default mother tongue
      setPracticeLanguage('Spanish'); // Default practice language
      setCurrentPage('lobby');
    } else {
      setCurrentPage('motherTongue');
    }
  };

  const handleMotherTongueSelect = (language) => {
    setMotherTongue(language);
    setCurrentPage('practiceLanguage');
  };

  const handlePracticeLanguageSelect = (language) => {
    setPracticeLanguage(language);
    setCurrentPage('lobby');
  };

  const handleSessionSelect = (session) => {
    setSelectedSession(session);
    setCurrentPage('chat');
  };

  const handleBackToLobby = () => {
    setCurrentPage('lobby');
  };

  return (
    <div className="App">
      {currentPage === 'signIn' ? (
        <SignInPage onStart={handleStart} />
      ) : currentPage === 'motherTongue' ? (
        <MotherTongueSelection userName={userName} onLanguageSelect={handleMotherTongueSelect} />
      ) : currentPage === 'practiceLanguage' ? (
        <PracticeLanguageSelection 
          userName={userName} 
          motherTongue={motherTongue} 
          onLanguageSelect={handlePracticeLanguageSelect} 
        />
      ) : currentPage === 'lobby' ? (
        <Lobby 
          userName={userName} 
          motherTongue={motherTongue} 
          practiceLanguage={practiceLanguage}
          onSessionSelect={handleSessionSelect}
        />
      ) : (
        <Chat 
          userName={userName} 
          selectedLanguage={practiceLanguage} 
          motherTongue={motherTongue}
          selectedSession={selectedSession}
          isExistingUser={isExistingUser}
          onBackToLobby={handleBackToLobby}
        />
      )}
    </div>
  );
}

export default App;
