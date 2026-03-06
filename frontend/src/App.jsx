import React, { useState, useEffect } from 'react';
import axios from 'axios';
import DiffCard from './components/DiffCard';

function App() {
  const [diffs, setDiffs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // In production, use the environment variable for API URL
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api';

    axios.get(`${API_URL}/diffs`)
      .then(response => {
        setDiffs(response.data);
        setLoading(false);
      })
      .catch(err => {
        console.error('Error fetching diffs:', err);
        setError('Failed to fetch data. Ensure backend is running.');
        setLoading(false);
      });
  }, []);

  return (
    <div className="App" style={{
        padding: '20px',
        fontFamily: "'Inter', system-ui, sans-serif",
        maxWidth: '800px',
        margin: '0 auto',
        backgroundColor: '#f5f5f5',
        minHeight: '100vh',
        boxSizing: 'border-box'
    }}>
      <header style={{
          marginBottom: '32px',
          backgroundColor: '#fff',
          padding: '24px',
          borderRadius: '12px',
          boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
      }}>
        <h1 style={{ margin: '0 0 8px 0', color: '#111827', fontSize: '1.875rem' }}>Category Intelligence Radar</h1>
        <p style={{ margin: 0, color: '#6b7280' }}>Tracking changes in SaaS categories (Frontend Dev Tools).</p>
      </header>

      <main>
        {loading && <p style={{ textAlign: 'center', color: '#6b7280' }}>Loading updates...</p>}
        {error && (
            <div style={{
                padding: '16px',
                backgroundColor: '#fee2e2',
                color: '#b91c1c',
                borderRadius: '8px',
                marginBottom: '16px',
                border: '1px solid #fecaca'
            }}>
                <p style={{ margin: 0, fontWeight: 'bold' }}>Error: {error}</p>
                <p style={{ margin: '8px 0 0 0', fontSize: '0.9em' }}>Note: Since this is a demo environment without a live database connection, the API request failed.</p>
            </div>
        )}

        {!loading && !error && diffs.length === 0 && (
          <p style={{ textAlign: 'center', color: '#6b7280' }}>No changes detected yet.</p>
        )}

        <div className="timeline">
          {diffs.map((diff, index) => (
            <DiffCard key={diff._id || index} diff={diff} />
          ))}
        </div>
      </main>
    </div>
  );
}

export default App;
