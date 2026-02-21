import React from 'react';
import Card from './Card.js';
import SensorCard from './SensorCard';
import elfPic from './assets/images/elf_pic.jpg';
import xjPic from './assets/images/xj_pic_96.jpeg';
import './SensorCard.css'
import './index.css'
const Home = () => {
  return (
    <body>
    <div>
      <h1>Home Page</h1>
      <h2>Sensor Data and Cards</h2>

      {/* General Cards Section */}
      <div className="card-container">
        <Card
          title="I am a grumpy elf"
          image={elfPic}
          description="Click to view your stats"
          link="/"
        />
        <Card
          title="I am not a grumpy elf"
          image={xjPic}
          description="Click to view Mqtt data page"
          link="/MqttData"
        />
      </div>

      {/* Sensor Graph Section */}
      <h1> Sensor Dasthboard </h1>
      <div className="sensor-container">
      <SensorCard 
          title="Temperature Sensor - Node 40, Child 1" 
          nodeId="40" 
          childId="1" 
        />
        <SensorCard 
          title="Humidity Sensor - Node 15, Child 1" 
          nodeId="15" 
          childId="1" 
          />
      </div>
    </div>
    </body>
  );
};

export default Home;

