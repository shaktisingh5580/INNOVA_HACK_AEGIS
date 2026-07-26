import React from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import App from './App.jsx';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error("AEGIS Dashboard Error Caught:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          padding: '40px',
          maxWidth: '600px',
          margin: '100px auto',
          background: '#ffffff',
          borderRadius: '12px',
          boxShadow: '0 8px 32px rgba(13,56,89,0.15)',
          fontFamily: 'sans-serif',
          color: '#0f172a'
        }}>
          <h2 style={{ color: '#dc2626', marginTop: 0 }}>AEGIS Dashboard Interface Recovered</h2>
          <p>A runtime render exception occurred:</p>
          <pre style={{
            background: '#f1f5f9',
            padding: '16px',
            borderRadius: '6px',
            overflowX: 'auto',
            fontSize: '12px',
            color: '#334155'
          }}>
            {this.state.error?.toString()}
          </pre>
          <button
            onClick={() => {
              this.setState({ hasError: false, error: null });
              window.location.reload();
            }}
            style={{
              background: '#007a99',
              color: '#fff',
              border: 'none',
              padding: '10px 20px',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: 'bold',
              marginTop: '16px'
            }}
          >
            Reload Dashboard
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}

createRoot(document.getElementById('root')).render(
  <ErrorBoundary>
    <App />
  </ErrorBoundary>
);
