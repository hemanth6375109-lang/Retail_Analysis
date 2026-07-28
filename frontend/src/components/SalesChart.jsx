import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

function SalesChart({ data, region, targetDate }) {
  if (!data || data.length === 0) {
    return <div className="no-data">Fill the form to see predictions.</div>;
  }

  const title = `Total Sales in ${region} from 13-04-2023 to ${targetDate}`;

  return (
    <div className="chart-container">
      <h3>{title}</h3>
      <div style={{ width: '100%', height: 400 }}>
        <ResponsiveContainer>
          <LineChart
            data={data}
            margin={{ top: 20, right: 30, left: 20, bottom: 10 }}
          >
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="Date" tick={{fontSize: 12}} />
            <YAxis tick={{fontSize: 12}} domain={['auto', 'auto']} />
            <Tooltip 
              formatter={(value) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)}
            />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="Predicted_Total_Sales" 
              name="Predicted Sales" 
              stroke="#8884d8" 
              activeDot={{ r: 8 }} 
              strokeWidth={2}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default SalesChart;