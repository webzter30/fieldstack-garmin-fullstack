import React, { useEffect, useState } from "react";

function LatestTelemetry() {
  const [nodes, setNodes] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch("https://webzter30.ngrok.app/api/latest_telemetry"); // Update with your backend URL
        const data = await response.json();
        setNodes(data.nodes || []);
      } catch (error) {
        console.error("Error fetching latest telemetry:", error);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 5000); // Auto-refresh every 5 seconds

    return () => clearInterval(interval); // Cleanup on unmount
  }, []);

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))", gap: "20px" }}>
      {nodes.length > 0 ? (
        nodes.map((node, index) => (
          <div key={index} style={{ border: "1px solid #ddd", padding: "10px", borderRadius: "8px", backgroundColor: "#f9f9f9" }}>
            <h3>📡 {node.sender_name}</h3>
            <p>📅 Time: {node.timestamp_local}</p>
            <p>🌡️ Temp: {node["temperature_C"]}°C</p>
            <p>💧 Humidity: {node["humidity_%"]}%</p>
            <p>🌪️ Pressure: {node["barometric_pressure_hPa"]} hPa</p>
            <p>📍 GPS: {node.latitude}, {node.longitude}</p>
            <p>📏 Alt: {node.altitude}m, 🚀 Speed: {node.speed} m/s</p>
            <p>📶 RSSI: {node.rssi} dBm, 🔊 SNR: {node.snr}</p>
            <p>💬 Message: {node.text_message}</p>
          </div>
        ))
      ) : (
        <p>No telemetry data available.</p>
      )}
    </div>
  );
}

export default LatestTelemetry;
