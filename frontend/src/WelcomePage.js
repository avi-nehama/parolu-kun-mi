import React, { useState } from 'react';
import './App.css';

function WelcomePage({ onStart }) {
  const [name, setName] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (name.trim()) {
      setIsLoading(true);
      setError(null);
      
      try {
        const response = await fetch('https://nx2ek47j8e.execute-api.us-east-1.amazonaws.com/dev/users', {
          method: 'POST',
          mode: 'cors',
          credentials: 'include',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            username: name.trim(),
            password: 'default_password', // You might want to add a password field later
            email: `${name.trim().toLowerCase()}@example.com`, // Default email
            first_name: name.trim(),
            last_name: ''
          }),
        });

        if (response.ok) {
          const data = await response.json();
          console.log('User created successfully:', data);
          onStart(name);
        } else if (response.status === 202) {
          // User already exists
          const data = await response.json();
          console.log('User already exists:', data);
          onStart(name); // Still proceed to next page
        } else {
          const errorData = await response.json();
          throw new Error(errorData.detail || 'Failed to create user');
        }
      } catch (err) {
        console.error('Error creating user:', err);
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
                disabled={isLoading}
              />
            </div>
            
            {error && (
              <div className="error">
                <p>{error}</p>
              </div>
            )}
            
            <div className="button-group">
              <button 
                type="submit" 
                className="lets-go-btn"
                disabled={!name.trim() || isLoading}
              >
                {isLoading ? 'Creating User...' : 'Let\'s go!'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default WelcomePage;
