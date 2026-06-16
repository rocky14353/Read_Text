/**
 * main.tsx — React entry point.
 */
import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import App from './App';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
      {/* Global toast notifications, child-friendly styling */}
      <Toaster
        position="top-center"
        toastOptions={{
          style: { borderRadius: '1rem', fontWeight: 600, fontSize: '1rem' },
          success: { iconTheme: { primary: '#22c55e', secondary: '#fff' } },
        }}
      />
    </BrowserRouter>
  </React.StrictMode>
);
