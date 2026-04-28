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
import { apiUrl } from "./apiBase";

const createEmptyTotals = () => ({
  runTime: 0,
  runMiles: 0,
  cycleTime: 0,
  cycleMiles: 0,
  cardioTime: 0,
  cardioMiles: 0,
  skiTime: 0,
  skiMiles: 0,
  walkTime: 0,
  walkMiles: 0,
});

const getActivityGroup = (typeKey = "") => {
  const key = String(typeKey).toLowerCase();
  if (key === "trail_running" || key.includes("run")) return "run";
  if (key === "cycling" || key.includes("cycl")) return "cycle";
  if (key.includes("cardio") || key.includes("fitness")) return "cardio";
  if (key.includes("walk") || key.includes("hike")) return "walk";
  if (key.includes("ski")) return "ski";
  return null;
};

const sumTotals = (items) => {
  const result = createEmptyTotals();

  items.forEach((activity) => {
    const group = getActivityGroup(activity.activityType?.typeKey);
    if (!group) return;

    const [hours, minutes] = activity.duration
      .split(" ")
      .map((val) => parseInt(val.replace(/[^\d]/g, ""), 10));
    const activityTimeInMinutes = hours * 60 + minutes;
    const miles = Number(activity.distance) || 0;

    result[`${group}Time`] += activityTimeInMinutes;
    result[`${group}Miles`] += miles;
  });

  return result;
};

const formatMiles = (value) => (Number(value) || 0).toFixed(2);

function ActivityStats() {
  const [showAllMonth, setShowAllMonth] = useState(false);
  const [showAllWeek, setShowAllWeek] = useState(false);
  const [dataNotice, setDataNotice] = useState("");
  const [activities, setActivities] = useState({
    monthActivities: [],
    last7DaysActivities: [],
  });

  const [totals, setTotals] = useState({
    month: createEmptyTotals(),
    last7Days: createEmptyTotals(),
  });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get(apiUrl("/garmin/activities"));
        const fetchedActivities = response.data.activities || [];
        const staleWarning = response.data.warning || "Garmin data is stale.";
        const activityDates = fetchedActivities
          .map((activity) => new Date(activity.startTimeLocal))
          .filter((date) => !Number.isNaN(date.getTime()))
          .sort((a, b) => b - a);
        const referenceDate =
          response.data.stale && activityDates.length > 0 ? activityDates[0] : new Date();

        if (response.data.stale) {
          const throughDate =
            activityDates.length > 0
              ? ` Cached through ${referenceDate.toLocaleDateString()}.`
              : "";
          setDataNotice(`${staleWarning}${throughDate}`);
        } else {
          setDataNotice("");
        }

        // Use the newest cached activity as the reference date when Garmin is rate-limited.
        const currentMonth = referenceDate.getMonth(); // 0-based (January = 0)
        const currentYear = referenceDate.getFullYear();

        // Get the last 7 days range
        const today = referenceDate;
        const last7DaysStartDate = new Date(today);
        last7DaysStartDate.setDate(today.getDate() - 6);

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

        const monthTotals = sumTotals(monthActivities);
        const last7DaysTotals = sumTotals(last7DaysActivities);

        // Update state with calculated totals
        setTotals({
          month: {
            ...monthTotals,
            runMiles: formatMiles(monthTotals.runMiles),
            cycleMiles: formatMiles(monthTotals.cycleMiles),
            cardioMiles: formatMiles(monthTotals.cardioMiles),
            skiMiles: formatMiles(monthTotals.skiMiles),
            walkMiles: formatMiles(monthTotals.walkMiles),
          },
          last7Days: {
            ...last7DaysTotals,
            runMiles: formatMiles(last7DaysTotals.runMiles),
            cycleMiles: formatMiles(last7DaysTotals.cycleMiles),
            cardioMiles: formatMiles(last7DaysTotals.cardioMiles),
            skiMiles: formatMiles(last7DaysTotals.skiMiles),
            walkMiles: formatMiles(last7DaysTotals.walkMiles),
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
    {dataNotice && <p style={{ textAlign: "center" }}>{dataNotice}</p>}
  
    {/* Present Month Stats */}
    <div className="activity-section">
      <h3>{dataNotice ? "Cached Month Stats" : "Current Month Stats"}</h3>
      <div className="stats">
        <div className="stat-item"><strong>Total Running Time:</strong> {formatTime(totals.month.runTime)}</div>
        <div className="stat-item"><strong>Total Running Miles:</strong> {totals.month.runMiles} miles</div>
        <div className="stat-item"><strong>Total Cycling Time:</strong> {formatTime(totals.month.cycleTime)}</div>
        <div className="stat-item"><strong>Total Cycling Miles:</strong> {totals.month.cycleMiles} miles</div>
        <div className="stat-item"><strong>Total Cardio Time:</strong> {formatTime(totals.month.cardioTime)}</div>
        <div className="stat-item"><strong>Total Cardio Miles:</strong> {totals.month.cardioMiles} miles</div>
        <div className="stat-item"><strong>Total Ski Time:</strong> {formatTime(totals.month.skiTime)}</div>
        <div className="stat-item"><strong>Total Ski Miles:</strong> {totals.month.skiMiles} miles</div>
        <div className="stat-item"><strong>Total Walk Time:</strong> {formatTime(totals.month.walkTime)}</div>
        <div className="stat-item"><strong>Total Walk Miles:</strong> {totals.month.walkMiles} miles</div>
      </div>
    </div>
  
    {/* Last 7 Days Stats */}
    <div className="activity-section">
      <h3>{dataNotice ? "Cached Last 7 Days Stats" : "Last 7 Days Stats"}</h3>
      <div className="stats">
        <div className="stat-item"><strong>Total Running Time:</strong> {formatTime(totals.last7Days.runTime)}</div>
        <div className="stat-item"><strong>Total Running Miles:</strong> {totals.last7Days.runMiles} miles</div>
        <div className="stat-item"><strong>Total Cycling Time:</strong> {formatTime(totals.last7Days.cycleTime)}</div>
        <div className="stat-item"><strong>Total Cycling Miles:</strong> {totals.last7Days.cycleMiles} miles</div>
        <div className="stat-item"><strong>Total Cardio Time:</strong> {formatTime(totals.last7Days.cardioTime)}</div>
        <div className="stat-item"><strong>Total Cardio Miles:</strong> {totals.last7Days.cardioMiles} miles</div>
        <div className="stat-item"><strong>Total Ski Time:</strong> {formatTime(totals.last7Days.skiTime)}</div>
        <div className="stat-item"><strong>Total Ski Miles:</strong> {totals.last7Days.skiMiles} miles</div>
        <div className="stat-item"><strong>Total Walk Time:</strong> {formatTime(totals.last7Days.walkTime)}</div>
        <div className="stat-item"><strong>Total Walk Miles:</strong> {totals.last7Days.walkMiles} miles</div>
      </div>
    </div>
  
    {/* Activity Details */}
    <div className="activity-section">
      <h3>Activity Details</h3>
      {activities.monthActivities.length > 0 || activities.last7DaysActivities.length > 0 ? (
        <>
          <h4>{dataNotice ? "Cached Month Activities" : "Current Month Activities"}</h4>
          <ul className="activity-list">
            {(showAllMonth ? activities.monthActivities : activities.monthActivities.slice(0, 8)).map((activity) => (
              <li key={activity.activityId}>
                <strong>{activity.activityName}</strong>: {activity.distance} miles, Time: {activity.duration}
              </li>
            ))}
          </ul>
          {activities.monthActivities.length > 8 && (
            <button type="button" onClick={() => setShowAllMonth((prev) => !prev)}>
              {showAllMonth ? "Show Less" : "Show More"}
            </button>
          )}
          <h4>{dataNotice ? "Cached Last 7 Days Activities" : "Last 7 Days Activities"}</h4>
          <ul className="activity-list">
            {(showAllWeek ? activities.last7DaysActivities : activities.last7DaysActivities.slice(0, 8)).map((activity) => (
              <li key={activity.activityId}>
                <strong>{activity.activityName}</strong>: {activity.distance} miles, Time: {activity.duration}
              </li>
            ))}
          </ul>
          {activities.last7DaysActivities.length > 8 && (
            <button type="button" onClick={() => setShowAllWeek((prev) => !prev)}>
              {showAllWeek ? "Show Less" : "Show More"}
            </button>
          )}
        </>
      ) : (
        <p style={{ textAlign: "center" }}>No activities found</p>
      )}
    </div>
  </div>
  
  );
}

export default ActivityStats;
