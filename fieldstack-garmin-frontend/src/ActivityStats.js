/*



import React, { useEffect, useState } from "react";
import axios from "axios";



function ActivityStats() {
  const [activities, setActivities] = useState([]);
  const [totals, setTotals] = useState({
    runTime: 0,
    runMiles: 0,
    cycleTime: 0,
    cycleMiles: 0,
    daysLeft: 0,
    cycleStartDate: "",
    cycleEndDate: "",
  });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get("https://webzter30.ngrok.app/garmin/activities");
        //name the data
        const fetchedActivities = response.data.activities || [];
        
        let runTime = 0;
        let runMiles = 0;
        let cycleTime = 0;
        let cycleMiles = 0;
        

        // fileter the amount of data you want to use
        // getting 30 days of data from flask API now
        

        // dates I want to filter 
        // grab this months data. 
        const startDate = new Date("2025-01-01"); // Example start date
        const endDate = new Date("2025-01-015");   // Example end date


        // you can filter by date with a function. 
        const filteredActvities = fetchedActivities.filter((activity) => {
            const activityDate = new Date(activity.startTimeLocal);
            return activityDate >= startDate && activityDate <= endDate;
            });

        // Calculate totals for running and cycling
        filteredActvities.forEach((activity) => {
          const [hours, minutes] = activity.duration
            .split(" ")
            .map((val) => parseInt(val.replace(/[^\d]/g, ""), 10));
          const activityTimeInMinutes = hours * 60 + minutes;

          if (activity.activityType.typeKey === "trail_running") {
            runTime += activityTimeInMinutes;
            runMiles += activity.distance;
          } else if (activity.activityType.typeKey === "cycling") {
            cycleTime += activityTimeInMinutes;
            cycleMiles += activity.distance;
          }
        });

        // Calculate 7-day cycle information
        const today = new Date();
        const cycleEndDate = new Date(today);
        const cycleStartDate = new Date(today);
        cycleStartDate.setDate(today.getDate() - 6);

        const daysLeft = 7 - (today.getDate() - cycleStartDate.getDate() + 1);

        // Update state with calculated totals
        setTotals({
          runTime,
          runMiles: runMiles.toFixed(2),
          cycleTime,
          cycleMiles: cycleMiles.toFixed(2),
          daysLeft,
          cycleStartDate: cycleStartDate.toLocaleDateString(),
          cycleEndDate: cycleEndDate.toLocaleDateString(),
        });

        setActivities(fetchedActivities);
      } catch (error) {
        console.error("Error fetching Garmin activities:", error);
      }
    };

    fetchData();
  }, []);

  const formatTime = (minutes) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return `${hours}h ${mins}m`;
  };

  return (
    <div>
      <h2>Garmin Activities</h2>
      <div>
        <p><strong>7-Day Cycle:</strong> {totals.cycleStartDate} to {totals.cycleEndDate}</p>
        <p><strong>Days Left:</strong> {totals.daysLeft} day(s)</p>
      </div>
      <div>
        <h3>Totals</h3>
        <p><strong>Total Running Time:</strong> {formatTime(totals.runTime)}</p>
        <p><strong>Total Running Miles:</strong> {totals.runMiles} miles</p>
        <p><strong>Total Cycling Time:</strong> {formatTime(totals.cycleTime)}</p>
        <p><strong>Total Cycling Miles:</strong> {totals.cycleMiles} miles</p>
      </div>
      <div>
        <h3>Activity Details</h3>
        {activities.length > 0 ? (
          <ul>
            {activities.map((activity) => (
              <li key={activity.activityId}>
                <strong>{activity.activityName}</strong>: {activity.distance} miles   
                <strong> Time:</strong> {activity.duration}
              </li>
            ))}
          </ul>
        ) : (
          <p>No activities found</p>
        )}
      </div>
    </div>
  );
}

export default ActivityStats;
*/

import React, { useEffect, useState } from "react";
import axios from "axios";
import "./ActivityStats.css";


function ActivityStats() {
  const [activities, setActivities] = useState({
    monthActivities: [],
    last7DaysActivities: [],
  });

  const [totals, setTotals] = useState({
    month: {
      runTime: 0,
      runMiles: 0,
      cycleTime: 0,
      cycleMiles: 0,
    },
    last7Days: {
      runTime: 0,
      runMiles: 0,
      cycleTime: 0,
      cycleMiles: 0,
    },
  });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get("https://webzter30.ngrok.app/garmin/activities");
        const fetchedActivities = response.data.activities || [];

        // Get the current month and year
        const currentMonth = new Date().getMonth(); // 0-based (January = 0)
        const currentYear = new Date().getFullYear();

        // Get the last 7 days range
        const today = new Date();
        const last7DaysStartDate = new Date(today);
        last7DaysStartDate.setDate(today.getDate() - 6);

        let monthRunTime = 0,
          monthRunMiles = 0,
          monthCycleTime = 0,
          monthCycleMiles = 0;

        let last7DaysRunTime = 0,
          last7DaysRunMiles = 0,
          last7DaysCycleTime = 0,
          last7DaysCycleMiles = 0;

        // Filter for the current month
        const monthActivities = fetchedActivities.filter((activity) => {
          const activityDate = new Date(activity.startTimeLocal);
          return (
            activityDate.getMonth() === currentMonth &&
            activityDate.getFullYear() === currentYear
          );
        });

        // Filter for the last 7 days
        const last7DaysActivities = fetchedActivities.filter((activity) => {
          const activityDate = new Date(activity.startTimeLocal);
          return activityDate >= last7DaysStartDate && activityDate <= today;
        });

        // Calculate totals for the current month
        monthActivities.forEach((activity) => {
          const [hours, minutes] = activity.duration
            .split(" ")
            .map((val) => parseInt(val.replace(/[^\d]/g, ""), 10));
          const activityTimeInMinutes = hours * 60 + minutes;

          if (activity.activityType.typeKey === "trail_running") {
            monthRunTime += activityTimeInMinutes;
            monthRunMiles += activity.distance;
          } else if (activity.activityType.typeKey === "cycling") {
            monthCycleTime += activityTimeInMinutes;
            monthCycleMiles += activity.distance;
          }
        });

        // Calculate totals for the last 7 days
        last7DaysActivities.forEach((activity) => {
          const [hours, minutes] = activity.duration
            .split(" ")
            .map((val) => parseInt(val.replace(/[^\d]/g, ""), 10));
          const activityTimeInMinutes = hours * 60 + minutes;

          if (activity.activityType.typeKey === "trail_running") {
            last7DaysRunTime += activityTimeInMinutes;
            last7DaysRunMiles += activity.distance;
          } else if (activity.activityType.typeKey === "cycling") {
            last7DaysCycleTime += activityTimeInMinutes;
            last7DaysCycleMiles += activity.distance;
          }
        });

        // Update state with calculated totals
        setTotals({
          month: {
            runTime: monthRunTime,
            runMiles: monthRunMiles.toFixed(2),
            cycleTime: monthCycleTime,
            cycleMiles: monthCycleMiles.toFixed(2),
          },
          last7Days: {
            runTime: last7DaysRunTime,
            runMiles: last7DaysRunMiles.toFixed(2),
            cycleTime: last7DaysCycleTime,
            cycleMiles: last7DaysCycleMiles.toFixed(2),
          },
        });

        // Store activities
        setActivities({ monthActivities, last7DaysActivities });
      } catch (error) {
        console.error("Error fetching Garmin activities:", error);
      }
    };

    fetchData();
  }, []);

  const formatTime = (minutes) => {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return `${hours}h ${mins}m`;
  };

  return (
    <div className="activity-stats-container">
    <h2 style={{ textAlign: "center" }}>Garmin Activity Stats</h2>
  
    {/* Present Month Stats */}
    <div className="activity-section">
      <h3>Current Month Stats</h3>
      <div className="stats">
        <div className="stat-item"><strong>Total Running Time:</strong> {formatTime(totals.month.runTime)}</div>
        <div className="stat-item"><strong>Total Running Miles:</strong> {totals.month.runMiles} miles</div>
        <div className="stat-item"><strong>Total Cycling Time:</strong> {formatTime(totals.month.cycleTime)}</div>
        <div className="stat-item"><strong>Total Cycling Miles:</strong> {totals.month.cycleMiles} miles</div>
      </div>
    </div>
  
    {/* Last 7 Days Stats */}
    <div className="activity-section">
      <h3>Last 7 Days Stats</h3>
      <div className="stats">
        <div className="stat-item"><strong>Total Running Time:</strong> {formatTime(totals.last7Days.runTime)}</div>
        <div className="stat-item"><strong>Total Running Miles:</strong> {totals.last7Days.runMiles} miles</div>
        <div className="stat-item"><strong>Total Cycling Time:</strong> {formatTime(totals.last7Days.cycleTime)}</div>
        <div className="stat-item"><strong>Total Cycling Miles:</strong> {totals.last7Days.cycleMiles} miles</div>
      </div>
    </div>
  
    {/* Activity Details */}
    <div className="activity-section">
      <h3>Activity Details</h3>
      {activities.monthActivities.length > 0 || activities.last7DaysActivities.length > 0 ? (
        <>
          <h4>Current Month Activities</h4>
          <ul className="activity-list">
            {activities.monthActivities.map((activity) => (
              <li key={activity.activityId}>
                <strong>{activity.activityName}</strong>: {activity.distance} miles, Time: {activity.duration}
              </li>
            ))}
          </ul>
          <h4>Last 7 Days Activities</h4>
          <ul className="activity-list">
            {activities.last7DaysActivities.map((activity) => (
              <li key={activity.activityId}>
                <strong>{activity.activityName}</strong>: {activity.distance} miles, Time: {activity.duration}
              </li>
            ))}
          </ul>
        </>
      ) : (
        <p style={{ textAlign: "center" }}>No activities found</p>
      )}
    </div>
  </div>
  
  );
}

export default ActivityStats;
