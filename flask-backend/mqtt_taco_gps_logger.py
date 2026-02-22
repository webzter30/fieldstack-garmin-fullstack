

import paho.mqtt.client as mqtt
import json
import csv
import os
from datetime import datetime
import pytz
import psutil  # ✅ Import psutil to prevent duplicate instances


# 🔹 Node Identifiers (Replace with actual IDs)
NODE_NAMES = {
    1128075612:"ROTAWEB",
    1128076496: "ZEBR",
    621112524: "TACO_NODE",
    860292840: "WEBZTER",
    1136082360: "V3BLGR",
    621112960: "TACO2",
    "!433ad94c": "NO_SCREEN_NODE"  # Adjust if needed
}
# 🔹 File for storing telemetry data
CSV_FILE = "taco_telemetry_data.csv"

# Track last written data to avoid duplicates
last_written_entry = None

# 🔹 Ensure CSV file has a header
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp_unix", "timestamp_local", "sender_name", 
                         "temperature_C", "humidity_%", "barometric_pressure_hPa",
                         "latitude", "longitude", "altitude", "speed", "rssi", "snr",
                         "text_message"])

# 🔹 Set timezone
LOCAL_TZ = pytz.timezone("America/Los_Angeles")

# Prefer Tailscale/MagicDNS for broker, allow overrides.
MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "pi4homemosquitto.tail661e3d.ts.net")
MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))


# 🔹 Function to check if another instance of the script is running
def is_already_running():
    script_name = "mqtt_taco_gps_logger.py"
    current_pid = os.getpid()
    for process in psutil.process_iter(attrs=['pid', 'cmdline']):
        try:
            if script_name in " ".join(process.info['cmdline']) and process.info['pid'] != current_pid:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False



import threading

#############################
def run_mqtt_in_thread():
    thread = threading.Thread(target=start_mqtt, daemon=True)
    thread.start()
#############################

# 🔹 MQTT Message Processing

'''
def on_message(client, userdata, message):
    try:
        payload = message.payload.decode("utf-8")
        data = json.loads(payload)

       
        print(f"\n📌 Received message on topic: {message.topic}")
        print(f"📝 Raw Payload: {payload}")

        sender_id = data.get("from", None)  # Get sender node ID
        sender_name = NODE_NAMES.get(sender_id, f"Unknown ({sender_id})")  # Lookup name or mark as unknown


        # 🔹 Initialize values
        latitude, longitude, altitude, speed, rssi, snr, text_message = "N/A", "N/A", "N/A", "N/A", "N/A", "N/A", ""

        timestamp_unix = data.get("timestamp", None)
        timestamp_local = datetime.utcfromtimestamp(timestamp_unix).replace(
            tzinfo=pytz.utc).astimezone(LOCAL_TZ).strftime('%Y-%m-%d %H:%M:%S') if timestamp_unix else "N/A"

        # 🔹 Process Telemetry Data
        telemetry_data = data.get("payload", {})
        temperature = telemetry_data.get("temperature", "N/A")
        humidity = telemetry_data.get("relative_humidity", "N/A")
        pressure = telemetry_data.get("barometric_pressure", "N/A")

        # 🔹 Process GPS Data
        if "latitude_i" in telemetry_data:
            latitude = telemetry_data["latitude_i"] / 10**7
            longitude = telemetry_data["longitude_i"] / 10**7
            altitude = telemetry_data.get("altitude", "N/A")
            speed = telemetry_data.get("ground_speed", "N/A")
            rssi = data.get("rssi", "N/A")
            snr = data.get("snr", "N/A")

        # 🔹 Process Text Messages
        if "payload" in data and "text" in data["payload"]:
            text_message = data["payload"]["text"]
            print(f"💬 Received Text from {sender_name}: {text_message}")

        # 🔹 Save to CSV (Logs telemetry, GPS & text messages)
        with open(CSV_FILE, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([timestamp_unix, timestamp_local, sender_name, 
                             temperature, humidity, pressure, latitude, longitude, 
                             altitude, speed, rssi, snr, text_message])

        print(f"📍 Data Logged: {timestamp_local} | {sender_name} | Temp: {temperature}°C | Hum: {humidity}% | Text: {text_message}")

    except json.JSONDecodeError:
        print("⚠️ Error: Unable to decode JSON message.")
    except Exception as e:
        print(f"⚠️ Unexpected Error: {e}")

'''


# File for storing telemetry data
CSV_FILE = "taco_telemetry_data.csv"

# Track last written data to avoid duplicates
last_written_entry = None

# MQTT Message Processing
def on_message(client, userdata, message):
    global last_written_entry

    try:
        payload = message.payload.decode("utf-8")
        data = json.loads(payload)
        


        
        print(f"\n📌 Received message on topic: {message.topic}")
        print(f"📝 Raw Payload: {payload}")

        sender_id = data.get("from", None)  # Get sender node ID
        sender_name = NODE_NAMES.get(sender_id, f"Unknown ({sender_id})")  # Lookup name or mark as unknown
        #sender_name = data.get("from", "Unknown")

        

        timestamp_unix = data.get("timestamp", None)
        timestamp_local = datetime.utcfromtimestamp(timestamp_unix).strftime('%Y-%m-%d %H:%M:%S') if timestamp_unix else "N/A"

        telemetry_data = data.get("payload", {})
        temperature = telemetry_data.get("temperature", "N/A")
        humidity = telemetry_data.get("relative_humidity", "N/A")
        pressure = telemetry_data.get("barometric_pressure", "N/A")
        latitude = telemetry_data.get("latitude_i", "N/A")
        longitude = telemetry_data.get("longitude_i", "N/A")
        altitude = telemetry_data.get("altitude", "N/A")
        speed = telemetry_data.get("ground_speed", "N/A")
        rssi = data.get("rssi", "N/A")
        snr = data.get("snr", "N/A")
        text_message = data["payload"].get("text", "N/A") if "payload" in data else "N/A"

        # Create an entry to check for duplicates
        new_entry = [timestamp_unix, timestamp_local, sender_name, temperature, humidity, pressure, latitude, longitude, altitude, speed, rssi, snr, text_message]

        # ✅ Prevent duplicate writes
        if new_entry != last_written_entry:
            with open(CSV_FILE, "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(new_entry)

            last_written_entry = new_entry  # Save last entry to avoid duplicates
            print(f"📍 Data Logged: {timestamp_local} | {sender_name} | Temp: {temperature}°C | Hum: {humidity}% | Text: {text_message}")

    except json.JSONDecodeError:
        print("⚠️ Error: Unable to decode JSON message.")
    except Exception as e:
        print(f"⚠️ Unexpected Error: {e}")



# 🔹 MQTT Client Setup
def start_mqtt():
    client = mqtt.Client()

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("✅ Connected to MQTT broker successfully!")
            client.subscribe("msh//2/json/GpsChannel/#")
            print("🔗 Subscribed to topic: msh//2/json/GpsChannel/#")
        else:
            print(f"❌ Failed to connect to MQTT broker. Code {rc}")

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        print(f"🚀 Connecting to MQTT broker at {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}...")
        client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
        client.loop_forever()
    except Exception as e:
        print(f"⚠️ MQTT Connection Error: {e}")

# 🔹 Ensure the script runs
if __name__ == "__main__":

    
       start_mqtt()

       if is_already_running():
        print("⚠️ Another instance of mqtt_taco_gps_logger.py is already running. Exiting...")
        exit()
