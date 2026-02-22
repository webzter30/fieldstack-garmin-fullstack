import React from 'react';
import { BrowserRouter as Router, Route, Routes } from 'react-router-dom';
import ActivityStats from './ActivityStats';
import Home from './Home'; // or wherever your home component is
// added header compent 1_16_24
// this page is the main mage only for the routing. 
// heaers/footers anything put here will show on 
// every page. 

import Header from './Header.js';
import Footer from './Footer.js';
import Sensor from './Sensor.js';
import MqttData from './MqttData.js';
import LatestTelemetry from './LatestTelemetry.js'; // ✅ Import the new component
import TelemetryMap from "./TelemetryMap"; 
import GoalsTracker from "./GoalsTracker";
import DeviceStatus from "./DeviceStatus";

function App() {
  return (
    <Router>
      <div>
      <Header />
      <Routes>
        <Route path="/home" element={<Home />} />
        <Route path="/" element={<ActivityStats />} />
        <Route path="/MqttData" element={<MqttData />} />
        <Route path="/latest-telemetry" element={<LatestTelemetry />} />  {/* ✅ Add this route */}
        <Route path="/telemetry-map" element={<TelemetryMap />} />
        <Route path="/goals" element={<GoalsTracker />} />
        <Route path="/device-status" element={<DeviceStatus />} />
      </Routes>
      
      
      
  
      <Footer />
      </div>
      
    </Router>

  );
}

export default App;
