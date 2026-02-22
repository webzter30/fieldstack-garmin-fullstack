import React, { useEffect, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import L from "leaflet";
import { apiUrl } from "./apiBase";

// Node-specific colors
const nodeColors = {
  "TACO_NODE": "red",
  "V3BLGR": "blue",
  "TACO2": "green",
  "NO_SCREEN_NODE": "purple",
  "Unknown": "gray",
};

// Function to create custom marker icons with different colors
const createCustomIcon = (color) => {
  return L.divIcon({
    className: "custom-marker",
    html: `<div style="background-color: ${color}; width: 12px; height: 12px; border-radius: 50%;"></div>`,
  });
};

function TelemetryMap() {
  const [nodes, setNodes] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch(apiUrl("/api/latest_telemetry"));
        const data = await response.json();

        // Filter out nodes with "N/A" GPS values
        const filteredNodes = data.nodes.filter(node => node.latitude !== "N/A" && node.longitude !== "N/A");

        setNodes(filteredNodes);
      } catch (error) {
        console.error("Error fetching telemetry data:", error);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 5000); // Auto-update every 5 seconds
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ textAlign: "center" }}>
      <h2>Telemetry Map</h2>

      {/* Node Color Key */}
      <div style={{
        display: "flex",
        justifyContent: "center",
        gap: "20px",
        marginBottom: "10px",
      }}>
        {Object.entries(nodeColors).map(([node, color]) => (
          <div key={node} style={{ display: "flex", alignItems: "center", gap: "5px" }}>
            <div style={{
              backgroundColor: color,
              width: "15px",
              height: "15px",
              borderRadius: "50%",
            }}></div>
            <span>{node}</span>
          </div>
        ))}
      </div>

      <MapContainer center={[45.714, -122.480]} zoom={13} style={{ height: "500px", width: "100%" }}>
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        />
        {nodes.map((node, index) => {
          const color = nodeColors[node.sender_name] || "gray"; // Assign color or default to gray
          return (
            <Marker
              key={index}
              position={[node.latitude / 1e7, node.longitude / 1e7]}
              icon={createCustomIcon(color)}
            >
              <Popup>
                <strong>{node.sender_name}</strong>
                <br />
                📅 {node.timestamp_local}
                <br />
                🌡 {node.temperature_C}°C
                <br />
                📍 {node.latitude / 1e7}, {node.longitude / 1e7}
                <br />
                🚀 Speed: {node.speed} m/s
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>
    </div>
  );
}

export default TelemetryMap;
