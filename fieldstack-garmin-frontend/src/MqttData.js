


/*

import React, { useEffect, useState } from "react";
import { apiUrl } from "./apiBase";
import { apiUrl } from "./apiBase";
import { apiUrl } from "./apiBase";

function MqttData() {
  const [mqttData, setMqttData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch("https://webzter30.ngrok.app/mqtt/data"); // Replace with ngrok URL if testing remotely
        const data = await response.json();

        // Filter entries where payload is not empty or null (handles both numbers and strings)
        const filteredData = (data.mqtt_data || []).filter(
          (entry) => entry.payload !== null && entry.payload !== undefined
        );

        console.log("Filtered MQTT Data:", filteredData);

        setMqttData(filteredData);
        setLoading(false);
      } catch (error) {
        console.error("Error fetching MQTT data:", error);
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return <div>Loading MQTT Data...</div>;
  }

  return (
    <div>
      <h2>MQTT Data Page</h2>
      {mqttData.length > 0 ? (
        <ul>
          {mqttData.map((entry, index) => (
            <div
              key={index}
              style={{
                marginBottom: "20px",
                borderBottom: "1px solid #ddd",
                paddingBottom: "10px",
              }}
            >
              <strong>Topic:</strong> {entry.topic} <br />
              <strong>Payload:</strong> {typeof entry.payload === "object" ? JSON.stringify(entry.payload) : entry.payload} <br />
              <strong>Timestamp:</strong> {entry.timestamp} <br />
              <strong>Placeholder:</strong> {entry.placeholder || "N/A"} <br />
            </div>
          ))}
        </ul>
      ) : (
        <p>No MQTT data available.</p>
      )}
    </div>
  );
}

export default MqttData;
*/

import React, { useEffect, useState } from "react";
import { apiUrl } from "./apiBase";

function MqttData() {
  const [mqttData, setMqttData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const eventSource = new EventSource(apiUrl("/mqtt/stream"));

    eventSource.onmessage = (event) => {
      try {
        const newData = JSON.parse(event.data);

        // Filter out empty payloads
        if (newData.payload !== null && newData.payload !== undefined) {
          setMqttData((prevData) => [newData, ...prevData].slice(0, 50)); // Keep the latest 50 messages
        }

        setLoading(false);
      } catch (error) {
        console.error("Error parsing SSE data:", error);
      }
    };

    eventSource.onerror = () => {
      console.error("SSE connection error. Retrying...");
      eventSource.close();
    };

    return () => eventSource.close();  // Cleanup on unmount
  }, []);

  if (loading) {
    return <div>Loading MQTT Data...</div>;
  }

  return (
    <div>
      <h2>MQTT Data Page (Live Updates)</h2>
      {mqttData.length > 0 ? (
        <ul>
          {mqttData.map((entry, index) => (
            <div
              key={index}
              style={{
                marginBottom: "20px",
                borderBottom: "1px solid #ddd",
                paddingBottom: "10px",
              }}
            >
              <strong>Topic:</strong> {entry.topic} <br />
              <strong>Payload:</strong> {typeof entry.payload === "object" ? JSON.stringify(entry.payload) : entry.payload} <br />
              <strong>Timestamp:</strong> {entry.timestamp} <br />
              <strong>Placeholder:</strong> {entry.placeholder || "N/A"} <br />
            </div>
          ))}
        </ul>
      ) : (
        <p>No MQTT data available.</p>
      )}
    </div>
  );
}

export default MqttData;
