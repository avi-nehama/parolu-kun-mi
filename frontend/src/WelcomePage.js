import React, { useState } from 'react';
import './App.css';

function WelcomePage({ onStart }) {
  const [name, setName] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (name.trim()) {
      onStart(name);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <div className="header">
          <img src="/parolu.svg" alt="Parolu Logo" className="logo" width="300"/>
          <h1>Welcome to Parolu</h1>
          <p>Your language learning partner</p>
        </div>
        
        <div className="welcome-section">
          <form onSubmit={handleSubmit}>
            <div className="input-group">
              <label htmlFor="nameInput">What's your name?</label>
              <input
                id="nameInput"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Enter your name..."
                maxLength="30"
                required
                className="name-input"
              />
            </div>
            <div className="button-group">
              <button 
                type="submit" 
                className="lets-go-btn"
                disabled={!name.trim()}
              >
                Let's go!
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default WelcomePage;
