import React, { useState } from 'react';
import WelcomePage from './WelcomePage';
import MotherTongueSelection from './MotherTongueSelection';
import PracticeLanguageSelection from './PracticeLanguageSelection';
import Chat from './Chat';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('welcome');
  const [userName, setUserName] = useState('');
  const [motherTongue, setMotherTongue] = useState('');
  const [practiceLanguage, setPracticeLanguage] = useState('');
  const [isExistingUser, setIsExistingUser] = useState(false);

  const handleStart = (name, existingUser = false) => {
    setUserName(name);
    setIsExistingUser(existingUser);
    if (existingUser) {
      // Skip to chat page for existing users
      setCurrentPage('chat');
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
    setCurrentPage('chat');
  };

  return (
    <div className="App">
      {currentPage === 'welcome' ? (
        <WelcomePage onStart={handleStart} />
      ) : currentPage === 'motherTongue' ? (
        <MotherTongueSelection userName={userName} onLanguageSelect={handleMotherTongueSelect} />
      ) : currentPage === 'practiceLanguage' ? (
        <PracticeLanguageSelection 
          userName={userName} 
          motherTongue={motherTongue} 
          onLanguageSelect={handlePracticeLanguageSelect} 
        />
      ) : (
        <Chat 
          userName={userName} 
          selectedLanguage={practiceLanguage} 
          motherTongue={motherTongue}
          isExistingUser={isExistingUser}
        />
      )}
    </div>
  );
}

export default App;
