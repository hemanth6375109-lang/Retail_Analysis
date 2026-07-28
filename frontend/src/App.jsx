import React, { useState } from 'react';
import axios from 'axios';
import PredictionForm from './components/PredictionForm';
import SalesChart from './components/SalesChart';
import './App.css';

function App() {
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [chartMeta, setChartMeta] = useState({ region: '', targetDate: '' });

  const fetchPrediction = async (formData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('http://127.0.0.1:8000/predict', formData);
      
      if (response.data.status === 'success') {
        setChartData(response.data.predictions);
        setChartMeta({
          region: formData.region,
          targetDate: formData.target_date
        });
      }
    } catch (err) {
      setError(err.response?.data?.detail || "An error occurred while fetching predictions.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Retail Sales Forecasting Dashboard</h1>
      </header>
      
      <main className="main-content">
        <div className="left-panel">
          <PredictionForm onFormSubmit={fetchPrediction} isLoading={loading} />
          {error && <div className="error-message">{error}</div>}
        </div>
        
        <div className="right-panel">
          <SalesChart 
            data={chartData} 
            region={chartMeta.region} 
            targetDate={chartMeta.targetDate} 
          />
        </div>
      </main>
    </div>
  );
}

export default App;