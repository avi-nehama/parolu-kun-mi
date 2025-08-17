import React, { useState } from 'react';
import './App.css';

function App() {
  const [text, setText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);

  const handleTextChange = (e) => {
    setText(e.target.value);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!text.trim()) {
      setError('Please enter some text');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResponse(null);

    try {
      const response = await fetch('http://localhost:8000/payloads', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: text }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setResponse(data);
      console.log('Response from server:', data);
    } catch (err) {
      setError(`Error: ${err.message}`);
      console.error('Error sending text:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <h1>Text Input Application</h1>
        <form onSubmit={handleSubmit}>
          <div className="input-group">
            <label htmlFor="textInput">Enter your text:</label>
            <textarea
              id="textInput"
              value={text}
              onChange={handleTextChange}
              placeholder="Type your text hereeeee..."
              rows="5"
              cols="50"
              disabled={isLoading}
            />
          </div>
          <button 
            type="submit" 
            className="submit-btn"
            disabled={isLoading}
          >
            {isLoading ? 'Sending...' : 'Submit'}
          </button>
        </form>
        
        {error && (
          <div className="error">
            <h3>Error:</h3>
            <p>{error}</p>
          </div>
        )}
        
        {response && (
          <div className="response">
            <h3>Server Response:</h3>
            <pre>{JSON.stringify(response, null, 2)}</pre>
          </div>
        )}
        
        {text && !isLoading && (
          <div className="preview">
            <h3>Preview:</h3>
            <p>{text}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
