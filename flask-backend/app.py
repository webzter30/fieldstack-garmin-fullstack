
''''
from flask import Flask, jsonify

app = Flask(__name__, static_folder=None)

@app.route("/test", methods=["GET"])
def test():
    return jsonify({"message": "Flask is running!"})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=3005)
'''
'''

app = Flask(__name__)

# Allow CORS from specified origins
CORS(app, resources={r"/*": {"origins": ["http://10.147.17.236:3000", 
                                         "http://192.168.0.147:3000", 
                                         "http://192.168.0.147:5005", 
                                         "http://10.147.17.236:5005"]}})

# Initialize Flask-SocketIO with CORS support for WebSocket
socketio = SocketIO(app, cors_allowed_origins=["http://10.147.17.236:3000", 
                                               "http://192.168.0.147:3000"])

'''

#app = Flask(__name__, static_folder="build")

# Allow CORS from React app origin
#CORS(app, resources={r"/*": {"origins": ["http://192.168.0.147:3000"]}})
# cors has to have the ips of your local ip and zerotier. 

# CORS(app, resources={r"/*": {"origins": ["http://10.147.17.236:3000","http://192.168.0.147:3000","http://192.168.0.147:5005","http://10.147.17.236:5005"]}})
#CORS(app)
#CORS(app, resources={r"/*": {"origins": "*"}})  # For development, allow all origins


#app = Flask(__name__, static_folder="build")

# Allow CORS from React app origin
#CORS(app, resources={r"/*": {"origins": ["http://192.168.0.147:3000"]}})
# cors has to have the ips of your local ip and zerotier. 

# CORS(app, resources={r"/*": {"origins": ["http://10.147.17.236:3000","http://192.168.0.147:3000","http://192.168.0.147:5005","http://10.147.17.236:5005"]}})
#CORS(app)
#CORS(app, resources={r"/*": {"origins": "*"}})  # For development, allow all origins


#CORS(app, resources={r"/*": {"origins": ["http://10.147.17.236:3000", 
      #                                   "http://192.168.0.147:3000", 
    #                                     "http://192.168.0.147:5005", 
    #                                     "http://10.147.17.236:5005"]}})

## -------------------------------------------------

## from here down works

'''
# cached file - to keep the cache persistent accross devices. 
from flask import Flask, jsonify, request,send_from_directory, stream_with_context, Response
from flask_cors import CORS

## my mqtt handler service mqtt_handler.py
## this is to keep it seperate to debut and see lobs of logs
## 1_16_25

from mqtt_handler import init_mqtt,mqtt_data

from garminconnect import (
    Garmin,
    GarminConnectConnectionError,
    GarminConnectTooManyRequestsError,
    GarminConnectAuthenticationError,
)
from datetime import datetime, timedelta
import time
import json
import os
from flask_socketio import SocketIO
import paho.mqtt.client as mqtt



app = Flask(__name__)


CORS(app, resources={r"/*": {"origins": ["https://webzter30.ngrok.app","http://localhost:3000","https://react-webzter30.ngrok.app" ]}})



# Replace with your Garmin Connect credentials
GARMIN_USERNAME = "webzter30@yahoo.com"
GARMIN_PASSWORD = "Thirty+one=32"

# Cache configuration
CACHE_DURATION = 30 * 60  # Cache duration in seconds (30 minutes)
CACHE_FILE = "cache.json"  # File to store cache data
GARMIN_LOOKBACK_DAYS = int(os.getenv("GARMIN_LOOKBACK_DAYS", "180"))
GARMIN_LOOKBACK_DAYS = int(os.getenv("GARMIN_LOOKBACK_DAYS", "180"))
GARMIN_LOOKBACK_DAYS = int(os.getenv("GARMIN_LOOKBACK_DAYS", "180"))



# MQTT Configuration
MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "pi4homemosquitto.tail661e3d.ts.net")
MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))

app.config['MQTT_BROKER_URL'] = MQTT_BROKER_HOST
app.config['MQTT_BROKER_PORT'] = MQTT_BROKER_PORT
app.config['MQTT_USERNAME'] = ''
app.config['MQTT_PASSWORD'] = ''
app.config['MQTT_KEEPALIVE'] = 5
app.config['MQTT_TLS_ENABLED'] = False  # Set True if your broker supports TLS

# Initialize MQTT
init_mqtt(app)



# Initialize cache
def load_cache_from_file():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as cache_file:
            return json.load(cache_file)
    return {"data": None, "last_updated": 0}


def save_cache_to_file():
    with open(CACHE_FILE, "w") as cache_file:
        json.dump(cache, cache_file)


cache = load_cache_from_file()


# Function to filter and convert activities
def filter_and_convert_activities(activities):
    filtered_activities = []
    #total_duration =[]
    for activity in activities:
        if activity["activityType"]["typeKey"] in ["trail_running", "cycling"]:
            # Convert distance from meters to miles (1 meter = 0.000621371 miles)
            activity["distance"] = round(activity["distance"] * 0.000621371, 2)
            

             # Convert duration from seconds to hours and minutes
            total_seconds = activity["duration"]
            hours = int(total_seconds // 3600)
            minutes = int((total_seconds % 3600) // 60)
            activity["duration"] = f"{hours}h {minutes}m"
            
            #total_duration.append(activity["duration"])
            filtered_activities.append(activity)

    return filtered_activities


@app.route("/test")
def test():
    return "Garmin Connect API is working!"


@app.route("/garmin/activities", methods=["GET"])
def get_garmin_activities():
    # Check if cache is valid
    # comment out if you don't want to bypass casche and hit the garmin site
    # up for data 1/14/25

    if time.time() - cache["last_updated"] < CACHE_DURATION:
        print("Returning cached Garmin data.")

        #print_data = jsonify({"activities": filtered_activities})
        #print(print_data)
        return jsonify({"activities": cache["data"]})
     # and leave below


    try:
        # Initialize Garmin client

        print("Cache age:", time.time() - cache["last_updated"])
        print("Cache contents:", cache)
        client = Garmin(GARMIN_USERNAME, GARMIN_PASSWORD)
        client.login()

        # Get current date and calculate 7 days ago
        # changed to 30 days 1_15_24
        today = datetime.now()
        seven_days_ago = today - timedelta(days=30)

        # Format dates as strings (e.g., "YYYY-MM-DD")
        from_date = seven_days_ago.strftime("%Y-%m-%d")
        to_date = today.strftime("%Y-%m-%d")

        print(f"Fetching activities from {from_date} to {to_date}")

       
        # Fetch activities for the last 7 days
        raw_activities = client.get_activities_by_date(from_date, to_date)

        print("Raw activities fetched:", raw_activities)
        # Filter and convert activities
        filtered_activities = filter_and_convert_activities(raw_activities)

        # Update cache
        cache["data"] = filtered_activities
        cache["last_updated"] = time.time()
        save_cache_to_file()
       
        return jsonify({"activities": filtered_activities})

    except GarminConnectAuthenticationError:
        return jsonify({"error": "Failed to authenticate with Garmin Connect"}), 401
    except GarminConnectTooManyRequestsError:
        return jsonify({"error": "Too many requests to Garmin Connect API"}), 429
    except GarminConnectConnectionError:
        return jsonify({"error": "Connection error with Garmin Connect API"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Just a test here with fictitious data
@app.route("/test_garmin/activities", methods=["GET"])
def garmin_activities():
    # Sample Garmin activity data
    data = {
        "activities": [
            {
                "activityId": 17944604602,
                "activityName": "Clark County Trail Running",
                "distance": 3725.72,
                "calories": 294,
                "duration": 1468.27,
                "elevationGain": 47.72,
                "averageHR": 150,
                "activityType": {"typeKey": "trail_running"}
            }
        ]
    }
    return jsonify(data)





@app.route("/mqtt/data", methods=["GET"])
def get_mqtt_data():
    return jsonify({"mqtt_data": mqtt_data})
    #return jsonify(get_mqtt_data())


# Serve React static files/// this is if your in production mode
# serving statice react page through flask/you have to build the npm
# each time in the react side and then copy over the build file to the react
# pain in the ass. 

@app.route("/mqtt/stream", methods=["GET"])
def sse_mqtt_data():
    """Stream MQTT data using SSE."""
    def event_stream():
        last_seen = 0  # To avoid resending the same data
        while True:
            if len(mqtt_data) > last_seen:
                # Send new data as an SSE event
                for new_data in mqtt_data[last_seen:]:
                    yield f"data: {json.dumps(new_data)}\n\n"
                last_seen = len(mqtt_data)
            time.sleep(1)  # Adjust the interval as needed

    return Response(stream_with_context(event_stream()), content_type='text/event-stream')


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_react(path):
    if path and path.startswith("static/"):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=3005)

'''

## faze two 2/22/25 with meshtastic telemetry and gps nodes. 

# cached file - to keep the cache persistent across devices. 
from flask import Flask, jsonify, request, send_from_directory, stream_with_context, Response, send_file
from flask_cors import CORS
import pandas as pd
import json
import os
import time
import psutil  # To check running processes
from datetime import datetime, timedelta
from flask_socketio import SocketIO
import paho.mqtt.client as mqtt
import threading
import subprocess
import sys

import numpy as np  # ✅ Import this to check for NaN values

from mqtt_taco_gps_logger import run_mqtt_in_thread


from garminconnect import (
    Garmin,
    GarminConnectConnectionError,
    GarminConnectTooManyRequestsError,
    GarminConnectAuthenticationError,
)


# 🔹 Function to check if `mqtt_taco_gps_logger.py` is already running
def is_mqtt_logger_running():
    for process in psutil.process_iter(attrs=['cmdline']):
        try:
            if process.info['cmdline'] and "mqtt_taco_gps_logger.py" in " ".join(process.info['cmdline']):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False



if threading.active_count() == 1:  # Ensures only one instance starts
    print("Starting MQTT Logger...")
    run_mqtt_in_thread()
else:
    print("MQTT Logger is already running.")



# Paths for service-safe startup behavior
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NODE_LOGGER_SCRIPT = os.path.join(BASE_DIR, "node_logger.py")
PYTHON_BIN = os.getenv("PYTHON_BIN", sys.executable)
FRONTEND_BUILD_DIR = os.path.join(BASE_DIR, "build")

# Start Node Logger in the background when Flask starts
subprocess.Popen([PYTHON_BIN, NODE_LOGGER_SCRIPT], cwd=BASE_DIR)



# MQTT handler service
from mqtt_handler import init_mqtt, mqtt_data  # Your existing MQTT handler
#from mqtt_taco_gps_logger import run_mqtt_in_thread  # Import the new MQTT logger

app = Flask(__name__, static_folder=None)



CORS(app, supports_credentials=True)

DEFAULT_CORS_ORIGINS = ",".join([
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://pi5.tail661e3d.ts.net:3000",
    "http://100.65.190.38:3000",
    "http://pi5.tail661e3d.ts.net:3005",
    "http://100.65.190.38:3005",
])

CORS_ALLOWED_ORIGINS = {
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")
    if origin.strip()
}

@app.after_request
def apply_cors(response):
    origin = request.headers.get("Origin")
    if origin in CORS_ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS, DELETE, PUT"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response

'''
CORS(app, resources={r"/*": {"origins": ["https://webzter30.ngrok.app", "http://localhost:3000", "https://react-webzter30.ngrok.app,"]}})
'''


# Replace with your Garmin Connect credentials
GARMIN_USERNAME = "webzter30@yahoo.com"
GARMIN_PASSWORD = "Thirty+one=32"

# Cache configuration
CACHE_DURATION = int(os.getenv("GARMIN_CACHE_DURATION_SECONDS", str(6 * 60 * 60)))  # Default: 6 hours
CACHE_FILE = "cache.json"  # File to store cache data
GARMIN_LOOKBACK_DAYS = int(os.getenv("GARMIN_LOOKBACK_DAYS", "180"))
GARMIN_FAILURE_RETRY_SECONDS = int(os.getenv("GARMIN_FAILURE_RETRY_SECONDS", str(60 * 60)))
GARMIN_TOKEN_STORE = os.getenv(
    "GARMIN_TOKEN_STORE",
    os.path.join(os.path.expanduser("~"), ".garminconnect", "garmin_tokens.json"),
)



# Initialize cache
def load_cache_from_file():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as cache_file:
            return json.load(cache_file)
    return {"data": None, "last_updated": 0}


def save_cache_to_file():
    with open(CACHE_FILE, "w") as cache_file:
        json.dump(cache, cache_file)


cache = load_cache_from_file()
last_garmin_failure = 0
garmin_client = None

# MQTT Configuration
MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "pi4homemosquitto.tail661e3d.ts.net")
MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))

app.config['MQTT_BROKER_URL'] = MQTT_BROKER_HOST
app.config['MQTT_BROKER_PORT'] = MQTT_BROKER_PORT
app.config['MQTT_USERNAME'] = ''
app.config['MQTT_PASSWORD'] = ''
app.config['MQTT_KEEPALIVE'] = 5
app.config['MQTT_TLS_ENABLED'] = False  # Set True if your broker supports TLS

# Initialize MQTT (existing setup)
init_mqtt(app)



# 🔹 Start `mqtt_taco_gps_logger.py` only if it's NOT already running
if not is_mqtt_logger_running():
    print("Starting MQTT Logger...")
    #run_mqtt_in_thread()
else:
    print("MQTT Logger is already running.")

# 🔹 API to serve telemetry data
CSV_FILE = "taco_telemetry_data.csv"

@app.route('/api/telemetry', methods=['GET'])
def get_telemetry():
    """Serve telemetry and GPS data from CSV as JSON."""
    try:
        df = pd.read_csv(CSV_FILE)


        
        # ✅ Replace all NaN values with "N/A" before sending JSON response
        df = df.replace({np.nan: "N/A"})

        # ✅ Drop duplicate messages from the same sender at the same timestamp
        df = df.drop_duplicates(subset=["sender_name", "timestamp_unix"], keep="last")

        df["sender_name"] = df["sender_name"].fillna("Unknown Node")
        data = df.tail(50).to_dict(orient="records")
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/test")
def test():
    return "Garmin Connect API is working!"


def filter_and_convert_activities(activities):
    """Filter Garmin activities and convert distance/duration units."""
    filtered_activities = []
    keywords = ("trail_running", "cycling", "cardio", "walk", "ski", "hike")
    
    for activity in activities:
        type_key = activity.get("activityType", {}).get("typeKey", "").lower()

        if any(key in type_key for key in keywords):
            # Convert distance from meters to miles (1 meter = 0.000621371 miles)
            activity["distance"] = round(activity["distance"] * 0.000621371, 2)

            # Convert duration from seconds to hours and minutes
            total_seconds = activity["duration"]
            hours = int(total_seconds // 3600)
            minutes = int((total_seconds % 3600) // 60)
            activity["duration"] = f"{hours}h {minutes}m"

            filtered_activities.append(activity)

    return filtered_activities

def filter_activities_by_recent_days(activities, days):
    if not days or days <= 0:
        return activities

    cutoff = datetime.now() - timedelta(days=days)
    filtered = []
    for activity in activities:
        start_time = activity.get("startTimeLocal")
        if not start_time:
            continue
        try:
            activity_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if activity_dt >= cutoff:
            filtered.append(activity)
    return filtered


def ensure_garmin_token_dir():
    token_dir = os.path.dirname(GARMIN_TOKEN_STORE)
    if token_dir:
        os.makedirs(token_dir, exist_ok=True)
        os.chmod(token_dir, 0o700)


def harden_garmin_token_store_permissions():
    if os.path.exists(GARMIN_TOKEN_STORE):
        os.chmod(GARMIN_TOKEN_STORE, 0o600)


def warning_for_exception(exc):
    message = str(exc)
    lowered = message.lower()
    if "429" in lowered or "too many requests" in lowered:
        return "Garmin sign-in is rate-limited right now; returning cached activity data."
    if "401" in lowered or "unauthorized" in lowered:
        return "Garmin authentication failed; returning cached activity data."
    return f"Garmin refresh failed: {message}; returning cached activity data."


def build_garmin_client():
    client = Garmin(GARMIN_USERNAME, GARMIN_PASSWORD)
    ensure_garmin_token_dir()
    client.login(GARMIN_TOKEN_STORE)
    harden_garmin_token_store_permissions()
    return client


def get_garmin_client(force_reauth=False):
    global garmin_client
    if force_reauth or garmin_client is None:
        garmin_client = build_garmin_client()
    return garmin_client


def reset_garmin_client(clear_token_store=False):
    global garmin_client
    garmin_client = None
    if clear_token_store and os.path.exists(GARMIN_TOKEN_STORE):
        os.remove(GARMIN_TOKEN_STORE)


def garmin_cached_response(requested_days, stale=False, warning=None):
    activities = filter_activities_by_recent_days(cache.get("data") or [], requested_days)
    payload = {
        "activities": activities,
        "stale": stale,
        "cache_last_updated": cache.get("last_updated", 0),
    }
    if warning:
        payload["warning"] = warning
    return jsonify(payload)


@app.route("/garmin/activities", methods=["GET"])
def get_garmin_activities():
    """Fetch Garmin activities with caching."""
    global last_garmin_failure
    refresh_param = (request.args.get("refresh", "") or "").strip().lower()
    force_refresh = refresh_param in {"1", "true", "yes", "y"}
    days_param = request.args.get("days")
    requested_days = None
    if days_param:
        try:
            requested_days = int(days_param)
        except ValueError:
            requested_days = None

    if not force_refresh and time.time() - cache["last_updated"] < CACHE_DURATION:
        print("Returning cached Garmin data.")
        return garmin_cached_response(requested_days)

    if (
        not force_refresh
        and cache.get("data")
        and time.time() - last_garmin_failure < GARMIN_FAILURE_RETRY_SECONDS
    ):
        return garmin_cached_response(
            requested_days,
            stale=True,
            warning="Garmin refresh recently failed; returning cached activity data.",
        )

    try:
        client = get_garmin_client(force_reauth=force_refresh)

        today = datetime.now()
        lookback_days = GARMIN_LOOKBACK_DAYS
        from_date_dt = today - timedelta(days=lookback_days)
        from_date = from_date_dt.strftime("%Y-%m-%d")
        to_date = today.strftime("%Y-%m-%d")

        print(f"Fetching activities from {from_date} to {to_date} (lookback_days={lookback_days})")
        raw_activities = client.get_activities_by_date(from_date, to_date)

        filtered_activities = filter_and_convert_activities(raw_activities)
        cache["data"] = filtered_activities
        cache["last_updated"] = time.time()
        last_garmin_failure = 0
        save_cache_to_file()

        activities = filter_activities_by_recent_days(filtered_activities, requested_days)
        return jsonify({"activities": activities, "stale": False, "cache_last_updated": cache["last_updated"]})

    except GarminConnectAuthenticationError as e:
        reset_garmin_client(clear_token_store=True)
        last_garmin_failure = time.time()
        if cache.get("data"):
            return garmin_cached_response(
                requested_days,
                stale=True,
                warning=warning_for_exception(e),
            )
        return jsonify({"error": "Failed to authenticate with Garmin Connect"}), 401
    except GarminConnectTooManyRequestsError as e:
        reset_garmin_client()
        last_garmin_failure = time.time()
        if cache.get("data"):
            return garmin_cached_response(
                requested_days,
                stale=True,
                warning=warning_for_exception(e),
            )
        return jsonify({"error": "Too many requests to Garmin Connect API"}), 429
    except GarminConnectConnectionError as e:
        reset_garmin_client()
        last_garmin_failure = time.time()
        if cache.get("data"):
            return garmin_cached_response(
                requested_days,
                stale=True,
                warning=warning_for_exception(e),
            )
        return jsonify({"error": "Connection error with Garmin Connect API"}), 500
    except Exception as e:
        reset_garmin_client()
        last_garmin_failure = time.time()
        if cache.get("data"):
            return garmin_cached_response(
                requested_days,
                stale=True,
                warning=warning_for_exception(e),
            )
        return jsonify({"error": str(e)}), 500

@app.route("/mqtt/data", methods=["GET"])
def get_mqtt_data():
    return jsonify({"mqtt_data": mqtt_data})

@app.route("/mqtt/stream", methods=["GET"])
def sse_mqtt_data():
    """Stream MQTT data using SSE."""
    def event_stream():
        last_seen = 0
        while True:
            if len(mqtt_data) > last_seen:
                for new_data in mqtt_data[last_seen:]:
                    yield f"data: {json.dumps(new_data)}\n\n"
                last_seen = len(mqtt_data)
            time.sleep(1)

    return Response(stream_with_context(event_stream()), content_type='text/event-stream')


## latest telemetry to fro node messages/telemetry/gps data ect. 
@app.route('/api/latest_telemetry', methods=['GET'])
def get_latest_telemetry():
    """Fetch the latest telemetry and GPS data per node from CSV."""
    try:
        df = pd.read_csv(CSV_FILE)

        # ✅ Replace NaN values with "N/A"
        df = df.replace({np.nan: "N/A"})

        # ✅ Keep only the latest entry per node
        latest_data = df.sort_values(by=["timestamp_unix"], ascending=False).drop_duplicates(subset=["sender_name"])

        # ✅ Convert to JSON response
        data = latest_data.to_dict(orient="records")
        return jsonify({"nodes": data})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

@app.route("/static/<path:filename>")
def serve_static_assets(filename):
    full_path = os.path.join(FRONTEND_BUILD_DIR, "static", filename)
    if os.path.isfile(full_path):
        return send_file(full_path)
    return ("Not Found", 404)


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_react(path):
    if path:
        target = os.path.join(FRONTEND_BUILD_DIR, path)
        if os.path.isfile(target):
            return send_file(target)
    return send_file(os.path.join(FRONTEND_BUILD_DIR, "index.html"))


if __name__ == "__main__":
    app_host = os.getenv("FLASK_HOST", "0.0.0.0")
    app_port = int(os.getenv("FLASK_PORT", "3005"))
    app.run(host=app_host, port=app_port, debug=False, use_reloader=False)

'''
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=3005)

    '''


'''
if __name__ == "__main__":
    import os
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        app.run(debug=True, host="0.0.0.0", port=3005)
'''
