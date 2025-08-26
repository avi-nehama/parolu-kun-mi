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

  const handleStart = (name) => {
    setUserName(name);
    setCurrentPage('motherTongue');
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
        <Chat userName={userName} selectedLanguage={practiceLanguage} motherTongue={motherTongue} />
      )}
    </div>
  );
}

export default App;
