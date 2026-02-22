import React, { useEffect, useMemo, useState } from "react";
import { apiUrl } from "./apiBase";
import "./DeviceStatus.css";

const HEARTBEAT_PREFIX = "ops/heartbeat/";
const ONLINE_THRESHOLD_MS = 5 * 60 * 1000;

const DEVICE_CONFIG = [
  { key: "pi4-ubuntu-web", label: "Rasp Pi 4 Ubuntu", icon: "🖥", zeroTierIp: "100.67.87.55" },
  { key: "pi4-mosquitto", label: "Rasp Pi 4 Mosquitto", icon: "📡", zeroTierIp: "100.120.221.69" },
  { key: "pi5-alwayson", label: "Rasp Pi 5", icon: "🍓", zeroTierIp: "100.65.190.38" },
  { key: "slate-travel-router", label: "Slate Router", icon: "📶", zeroTierIp: "100.119.95.106" },
];

const getZeroTierIp = (payload = {}) => {
  return (
    payload.zerotier_ip ||
    payload.zerotierIp ||
    payload.zeroteir_ip ||
    payload.zeroteirIp ||
    payload.zt_ip ||
    payload.ztIp ||
    payload.zero_tier_ip ||
    ""
  );
};

const getHeartbeatTimestamp = (entry) => {
  const payloadTs = entry?.payload?.ts;
  if (payloadTs) {
    const parsed = Date.parse(payloadTs);
    if (!Number.isNaN(parsed)) return parsed;
  }

  const fallbackTs = entry?.timestamp;
  if (fallbackTs) {
    const parsed = Date.parse(String(fallbackTs).replace(" ", "T"));
    if (!Number.isNaN(parsed)) return parsed;
  }

  return 0;
};

function DeviceStatus() {
  const [heartbeats, setHeartbeats] = useState({});
  const [nowTs, setNowTs] = useState(Date.now());

  useEffect(() => {
    const updateFromEntry = (entry) => {
      if (!entry?.topic || !entry.topic.startsWith(HEARTBEAT_PREFIX)) return;
      const deviceKey = entry.topic.replace(HEARTBEAT_PREFIX, "");
      const heartbeatTs = getHeartbeatTimestamp(entry);
      if (!heartbeatTs) return;

      setHeartbeats((prev) => {
        const current = prev[deviceKey];
        if (!current || heartbeatTs > current.heartbeatTs) {
          return {
            ...prev,
            [deviceKey]: {
              heartbeatTs,
              payload: entry.payload || {},
            },
          };
        }
        return prev;
      });
    };

    const fetchInitial = async () => {
      try {
        const response = await fetch(apiUrl("/mqtt/data"));
        const data = await response.json();
        (data.mqtt_data || []).forEach(updateFromEntry);
      } catch (error) {
        console.error("Error fetching initial heartbeat data:", error);
      }
    };

    fetchInitial();

    // Poll fallback keeps status moving even if SSE transport drops.
    const poller = setInterval(fetchInitial, 15000);

    let eventSource;
    const connectSSE = () => {
      eventSource = new EventSource(apiUrl("/mqtt/stream"));
      eventSource.onmessage = (event) => {
        try {
          const entry = JSON.parse(event.data);
          updateFromEntry(entry);
        } catch (error) {
          console.error("Error parsing heartbeat SSE:", error);
        }
      };
      eventSource.onerror = () => {
        // Let browser reconnect automatically; do not close here.
      };
    };
    connectSSE();

    const timer = setInterval(() => setNowTs(Date.now()), 5000);

    return () => {
      if (eventSource) eventSource.close();
      clearInterval(timer);
      clearInterval(poller);
    };
  }, []);

  const deviceCards = useMemo(() => {
    return DEVICE_CONFIG.map((device) => {
      const state = heartbeats[device.key];
      const lastSeen = state?.heartbeatTs || 0;
      const isOnline = nowTs - lastSeen <= ONLINE_THRESHOLD_MS;
      const statusColor = isOnline ? "green" : "blue";

      return {
        ...device,
        statusColor,
        statusLabel: isOnline ? "Online" : "Idle",
        lastSeenText: lastSeen ? new Date(lastSeen).toLocaleString() : "No heartbeat yet",
        host: state?.payload?.host || "N/A",
        ip: state?.payload?.ip || "N/A",
        zeroTierIp: getZeroTierIp(state?.payload) || device.zeroTierIp || "N/A",
        role: state?.payload?.role || "N/A",
      };
    });
  }, [heartbeats, nowTs]);

  return (
    <div className="device-status-page">
      <h2>Device Connection Status</h2>
      <p>Green = active heartbeat, Blue = idle/no recent heartbeat.</p>
      <div className="device-grid">
        {deviceCards.map((device) => (
          <div key={device.key} className="device-card">
            <div className="device-header">
              <span className="device-icon">{device.icon}</span>
              <h3>{device.label}</h3>
              <span className={`status-light ${device.statusColor}`} />
            </div>
            <p><strong>Status:</strong> {device.statusLabel}</p>
            <p><strong>Last Seen:</strong> {device.lastSeenText}</p>
            <p><strong>Host:</strong> {device.host}</p>
            <p><strong>LAN IP:</strong> {device.ip}</p>
            <p><strong>ZeroTier IP:</strong> {device.zeroTierIp}</p>
            <p><strong>Role:</strong> {device.role}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default DeviceStatus;
