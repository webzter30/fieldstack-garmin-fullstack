/*
import React, { useEffect, useState } from "react";
import axios from "axios";



function ActivityStats() {
  const [activities, setActivities] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get("http://192.168.0.147:3005/garmin/activities");
        console.log("Garmin Activities Response:", response.data); // Debugging response
        setActivities(response.data.activities); // Accessing the "activities" array
      } catch (error) {
        console.error("Error fetching Garmin activities:", error);
      }
    };

    fetchData();
  }, []);

  return (
    <div>
      <h2>Garmin Activities</h2>
      {activities && activities.length > 0 ? (
        activities.map((activity, index) => (
          <div key={index}>
            <h3>{activity.activityName}</h3>
            <p>Type: {activity.activityType?.typeKey || "Unknown"}</p>
            <p>Distance: {activity.distance || "N/A"} meters</p>
            <p>Training Load: {activity.activityTrainingLoad || "N/A"}</p>
          </div>
        ))
      ) : (
        <p>No activities found</p>
      )}
    </div>
  );
}

export default ActivityStats;
*/

import React, { useEffect, useState } from "react";
import axios from "axios";

function ActivityStats() {
  const [activities, setActivities] = useState([]);


  /*
  useEffect(() => {
    const fetchData = async () => {
      try {
        // this is getting the stats on the pi running on 3005 ip locall ip
        const response = await axios.get("http://192.168.0.147:3005/garmin/activities");
        //const response = await axios.get("http://10.147.17.236:3005/garmin/activities");
        //const response = await axios.get("https://webzter30.ngrok.app/garmin/activities");

        setActivities(response.data.activities);
      } catch (error) {
        console.error("Error fetching Garmin activities:", error);
      }
    };

    fetchData();
  }, []);
*/

useEffect(() => {
  const fetchData = async () => {
    try {
      const response = await axios.get("https://webzter30.ngrok.app/garmin/activities");
      setActivities(response.data.activities);
    } catch (error) {
      console.error("Error fetching Garmin activities:", error);
    }
  };

  fetchData();
}, []);







  return (
    <div>
      <h2>Garmin Activities Last 7 days maybe </h2>
      {activities.length > 0 ? (
        <ul>
          {activities.map((activity) => (
            <li key={activity.activityId}>
              <strong>{activity.activityName}</strong>: {activity.distance} miles    
              <strong>    TIME: </strong> {activity.duration} hours 
            </li>

  
          ))}
        </ul>
      ) : (
        <p> Fuck , No activities found</p>
        
      )}
    </div>
  );
}

export default ActivityStats;
