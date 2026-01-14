import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import 'chartjs-adapter-date-fns';
import './App.css';

// Components
import Navbar from './components/Navbar';
import ErrorBoundary from './components/ErrorBoundary';
import Dashboard from './pages/Dashboard';
import StockAnalysis from './pages/StockAnalysis';
import AnomalyDetection from './pages/AnomalyDetection';
import PricePrediction from './pages/PricePrediction';
import RiskAnalysis from './pages/RiskAnalysis';

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <div className="App">
          <Navbar />
          <main className="main-content">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/analysis" element={<StockAnalysis />} />
              <Route path="/anomalies" element={<AnomalyDetection />} />
              <Route path="/predictions" element={<PricePrediction />} />
              <Route path="/risk" element={<RiskAnalysis />} />
            </Routes>
          </main>
          <Toaster 
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: {
                background: '#363636',
                color: '#fff',
              },
              success: {
                style: {
                  background: '#10b981',
                },
              },
              error: {
                style: {
                  background: '#ef4444',
                },
              },
            }}
          />
        </div>
      </Router>
    </ErrorBoundary>
  );
}

export default App;