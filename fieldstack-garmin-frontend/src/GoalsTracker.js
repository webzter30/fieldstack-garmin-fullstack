import React, { useEffect, useMemo, useState } from "react";
import axios from "axios";
import {
  Chart as ChartJS,
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar } from "react-chartjs-2";
import { apiUrl } from "./apiBase";

ChartJS.register(BarElement, CategoryScale, LinearScale, Tooltip, Legend);

const GOALS_STORAGE_KEY = "garmin_goals_v1";

const defaultGoals = {
  week: {
    runMiles: 10,
    bikeMiles: 30,
    cardioMinutes: 90,
  },
  month: {
    runMiles: 40,
    bikeMiles: 120,
    cardioMinutes: 360,
  },
};

const parseDurationToMinutes = (duration = "") => {
  const [hours = 0, minutes = 0] = duration
    .split(" ")
    .map((value) => parseInt(value.replace(/[^\d]/g, ""), 10) || 0);
  return hours * 60 + minutes;
};

const getTypeGroup = (typeKey = "") => {
  const key = String(typeKey).toLowerCase();
  if (key.includes("run")) return "run";
  if (key.includes("cycl")) return "bike";
  if (key.includes("cardio") || key.includes("fitness")) return "cardio";
  return null;
};

const sumMetrics = (items) => {
  return items.reduce(
    (acc, activity) => {
      const group = getTypeGroup(activity.activityType?.typeKey);
      if (!group) return acc;

      if (group === "run") acc.runMiles += Number(activity.distance) || 0;
      if (group === "bike") acc.bikeMiles += Number(activity.distance) || 0;
      if (group === "cardio") {
        acc.cardioMinutes += parseDurationToMinutes(activity.duration);
      }
      return acc;
    },
    { runMiles: 0, bikeMiles: 0, cardioMinutes: 0 }
  );
};

function GoalsTracker() {
  const [allActivities, setAllActivities] = useState([]);
  const [referenceDate, setReferenceDate] = useState(new Date());
  const [dataNotice, setDataNotice] = useState("");
  const [period, setPeriod] = useState("week");
  const [goals, setGoals] = useState(defaultGoals);

  useEffect(() => {
    const storedGoals = localStorage.getItem(GOALS_STORAGE_KEY);
    if (storedGoals) {
      try {
        setGoals({ ...defaultGoals, ...JSON.parse(storedGoals) });
      } catch (error) {
        console.error("Error parsing saved goals:", error);
      }
    }
  }, []);

  useEffect(() => {
    localStorage.setItem(GOALS_STORAGE_KEY, JSON.stringify(goals));
  }, [goals]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get(apiUrl("/garmin/activities?days=45"));
        const fetchedActivities = response.data.activities || [];
        const staleWarning = response.data.warning || "Garmin data is stale.";
        const activityDates = fetchedActivities
          .map((activity) => new Date(activity.startTimeLocal))
          .filter((date) => !Number.isNaN(date.getTime()))
          .sort((a, b) => b - a);
        const nextReferenceDate =
          response.data.stale && activityDates.length > 0 ? activityDates[0] : new Date();

        setReferenceDate(nextReferenceDate);
        if (response.data.stale) {
          const throughDate =
            activityDates.length > 0
              ? ` Cached through ${nextReferenceDate.toLocaleDateString()}.`
              : "";
          setDataNotice(`${staleWarning}${throughDate}`);
        } else {
          setDataNotice("");
        }
        setAllActivities(fetchedActivities);
      } catch (error) {
        console.error("Error fetching Garmin activities:", error);
      }
    };
    fetchData();
  }, []);

  const metrics = useMemo(() => {
    const now = referenceDate;
    const weekStart = new Date(now);
    weekStart.setDate(now.getDate() - 6);

    const currentMonthActivities = allActivities.filter((activity) => {
      const date = new Date(activity.startTimeLocal);
      return (
        date.getMonth() === now.getMonth() && date.getFullYear() === now.getFullYear()
      );
    });

    const last7DaysActivities = allActivities.filter((activity) => {
      const date = new Date(activity.startTimeLocal);
      return date >= weekStart && date <= now;
    });

    return {
      week: sumMetrics(last7DaysActivities),
      month: sumMetrics(currentMonthActivities),
    };
  }, [allActivities, referenceDate]);

  const activeActual = metrics[period];
  const activeGoal = goals[period];

  const chartData = {
    labels: ["Run Miles", "Bike Miles", "Cardio Time (min)"],
    datasets: [
      {
        label: `${period === "week" ? "Weekly" : "Monthly"} Actual`,
        data: [
          Number(activeActual.runMiles.toFixed(2)),
          Number(activeActual.bikeMiles.toFixed(2)),
          activeActual.cardioMinutes,
        ],
        backgroundColor: ["#ef4444", "#22c55e", "#2563eb"],
      },
      {
        label: `${period === "week" ? "Weekly" : "Monthly"} Goal`,
        data: [activeGoal.runMiles, activeGoal.bikeMiles, activeGoal.cardioMinutes],
        backgroundColor: ["#fca5a5", "#86efac", "#93c5fd"],
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    scales: {
      y: {
        beginAtZero: true,
      },
    },
  };

  const updateGoal = (targetPeriod, key, value) => {
    const parsed = Number(value);
    setGoals((prev) => ({
      ...prev,
      [targetPeriod]: {
        ...prev[targetPeriod],
        [key]: Number.isNaN(parsed) ? 0 : parsed,
      },
    }));
  };

  return (
    <div style={{ maxWidth: "960px", margin: "0 auto", padding: "16px" }}>
      <h2 style={{ textAlign: "center" }}>Motivation Goals</h2>
      {dataNotice && <p style={{ textAlign: "center" }}>{dataNotice}</p>}

      <div style={{ display: "flex", gap: "8px", marginBottom: "16px" }}>
        <button type="button" onClick={() => setPeriod("week")}>Weekly</button>
        <button type="button" onClick={() => setPeriod("month")}>Monthly</button>
      </div>

      <div style={{ position: "relative", height: "320px", maxHeight: "320px", width: "100%" }}>
        <Bar data={chartData} options={chartOptions} />
      </div>

      <div style={{ marginTop: "20px", border: "1px solid #ddd", borderRadius: "8px", padding: "12px" }}>
        <h3 style={{ marginTop: 0 }}>{period === "week" ? "Weekly Goals" : "Monthly Goals"}</h3>
        <p>Edit goals for the selected period. Values save in your browser.</p>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "10px" }}>
          <label>
            Run miles
            <input
              type="number"
              value={goals[period].runMiles}
              onChange={(e) => updateGoal(period, "runMiles", e.target.value)}
            />
          </label>
          <label>
            Bike miles
            <input
              type="number"
              value={goals[period].bikeMiles}
              onChange={(e) => updateGoal(period, "bikeMiles", e.target.value)}
            />
          </label>
          <label>
            Cardio minutes
            <input
              type="number"
              value={goals[period].cardioMinutes}
              onChange={(e) => updateGoal(period, "cardioMinutes", e.target.value)}
            />
          </label>
        </div>
      </div>
    </div>
  );
}

export default GoalsTracker;
