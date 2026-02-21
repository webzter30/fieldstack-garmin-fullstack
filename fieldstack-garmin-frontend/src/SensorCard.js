import React, { useEffect, useState } from 'react';
import {
  Chart as ChartJS,
  LineElement,
  CategoryScale,
  LinearScale,
  PointElement,
  Tooltip,
  Legend,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import './SensorCard.css';
// Register necessary components for Chart.js
ChartJS.register(LineElement, CategoryScale, LinearScale, PointElement, Tooltip, Legend);


function SensorCard({ title, nodeId, childId }) {
    const [data, setData] = useState([]);
    const [labels, setLabels] = useState([]);
  
    useEffect(() => {
      const eventSource = new EventSource('https://webzter30.ngrok.app/mqtt/stream'); // Use your ngrok URL here
  
      eventSource.onmessage = (event) => {
        const parsedData = JSON.parse(event.data);
  
        console.log('Received data:', parsedData); // Debug log
  
        // Filter data by node_id and child_id
        if (parsedData.node_id === nodeId && parsedData.child_id === childId) {
          const timestamp = new Date(parsedData.timestamp).toLocaleTimeString();
          console.log('Adding data to chart:', { timestamp, value: parsedData.payload }); // Debug log
  
          setData((prevData) => [...prevData.slice(-19), parsedData.payload]);
          setLabels((prevLabels) => [...prevLabels.slice(-19), timestamp]);
        }
      };
  
      eventSource.onerror = (err) => {
        console.error('SSE error:', err); // Debug log
      };
  
      return () => {
        eventSource.close();
      };
    }, [nodeId, childId]);
  
    const chartData = {
      labels,
      datasets: [
        {
          label: 'Sensor Reading',
          data,
          borderColor: 'rgba(75, 192, 192, 1)',
          backgroundColor: 'rgba(75, 192, 192, 0.2)',
          fill: true,
        },
      ],
    };
  
    return (
      <div className="sensor-card">
        <h3>{title}</h3>
        <Line data={chartData} />
      </div>
    );
  }
  
  export default SensorCard;
