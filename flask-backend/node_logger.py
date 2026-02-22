import meshtastic
from meshtastic.serial_interface import SerialInterface
from pubsub import pub
import json
import csv
import os
import time
import paho.mqtt.client as mqtt
from datetime import datetime
import pytz

# 🔹 Node Identifiers
NODE_NAMES = {
    1128075612: "ROTAWEB",
    1128076496: "ZEBR",
    621112524: "TACO_NODE",
    860292840: "WEBZTER",
    1136082360: "V3BLGR",
    621112960: "TACO2",
    "!433ad94c": "NO_SCREEN_NODE"
}

# 🔹 Set timezone
LOCAL_TZ = pytz.timezone("America/Los_Angeles")

# 🔹 Active loggers
active_loggers = {}

# 🔹 MQTT Broker Config
MQTT_BROKER = os.getenv("MQTT_BROKER_HOST", "pi4homemosquitto.tail661e3d.ts.net")
MQTT_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))
MQTT_TOPIC = "msh//2/json/GpsChannel/#"

# 🔹 Connect to Meshtastic Serial Interface
try:
    interface = SerialInterface('/dev/ttyUSB0')  # Removed debugOut=True
    print("✅ Connected to Meshtastic!")
except Exception as e:
    print(f"❌ Error initializing SerialInterface: {e}")
    exit(1)  # Exit if the serial interface fails

# 🔹 Ensure CSV files have headers
def ensure_csv_header(file_path):
    if not os.path.exists(file_path):
        with open(file_path, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["timestamp_unix", "timestamp_local", "sender_name",
                             "temperature_C", "humidity_%", "barometric_pressure_hPa",
                             "latitude", "longitude", "altitude", "speed", "rssi", "snr",
                             "text_message"])

# 🔹 Send message via Meshtastic Serial
def send_meshtastic_message(message, destination_id=None):
    """Send a message back through the Meshtastic network."""
    try:
        if destination_id:
            interface.sendText(message, destinationId=destination_id)
        else:
            interface.sendText(message)
        print(f"📡 Sent via Meshtastic: {message}")
    except Exception as e:
        print(f"⚠️ Meshtastic Send Error: {e}")

# 🔹 Handle incoming Meshtastic messages
def on_receive(packet, interface):
    global active_loggers

    try:
        if not isinstance(packet, dict):
            print(f"⚠️ Warning: Unexpected packet type: {type(packet)}")
            return

        if 'decoded' in packet:
            portnum = packet['decoded'].get('portnum', '')

            # ✅ Fix: Extract payload safely
            message_bytes = packet['decoded'].get('payload', b'')
            payload_data = {}

            if isinstance(message_bytes, bytes):
                try:
                    payload_data = json.loads(message_bytes.decode('utf-8'))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    payload_data = {}  # If decoding fails, use an empty dict
            elif isinstance(message_bytes, dict):
                payload_data = message_bytes

            sender_id = packet.get("from", None)
            sender_name = NODE_NAMES.get(sender_id, f"Unknown ({sender_id})")
            timestamp_unix = packet.get("rxTime", None)
            timestamp_local = datetime.utcfromtimestamp(timestamp_unix).strftime('%Y-%m-%d %H:%M:%S') if timestamp_unix else "N/A"

            # ✅ Handle TEXT MESSAGE (RUN, STOP, etc.)
            if portnum == "TEXT_MESSAGE_APP":
                try:
                    text_message = message_bytes.decode('utf-8').strip()
                except UnicodeDecodeError:
                    text_message = "N/A"

                print(f"📡 Received Text from {sender_name}: {text_message}")

                if text_message.upper() == "RUN":
                    if sender_name not in active_loggers:
                        active_loggers[sender_name] = f"logs_{sender_name}.csv"
                        ensure_csv_header(active_loggers[sender_name])
                        response_msg = f"✅ {sender_name} logging started."
                        send_meshtastic_message(response_msg, sender_id)
                        print(f"🚀 Logging started for {sender_name}, log file: {active_loggers[sender_name]}")
                    else:
                        send_meshtastic_message(f"⚠️ {sender_name} is already logging.", sender_id)
                        print(f"⚠️ {sender_name} is already logging.")

                elif text_message.upper() == "STOP":
                    if sender_name in active_loggers:
                        del active_loggers[sender_name]
                        response_msg = f"🛑 {sender_name} logging stopped."
                        send_meshtastic_message(response_msg, sender_id)
                        print(f"🛑 Logging stopped for {sender_name}")
                    else:
                        send_meshtastic_message(f"⚠️ {sender_name} was not logging.", sender_id)
                        print(f"⚠️ {sender_name} was not logging.")

                # ✅ Log text messages separately
                if sender_name in active_loggers:
                    csv_file = active_loggers[sender_name]
                    ensure_csv_header(csv_file)
                    with open(csv_file, "a", newline="") as file:
                        writer = csv.writer(file)
                        writer.writerow([timestamp_unix, timestamp_local, sender_name, "N/A", "N/A", "N/A", "N/A", "N/A", "N/A", "N/A", "N/A", "N/A", text_message])
                    print(f"📍 Logged text message for {sender_name}")

                return  # ✅ Exit here for text messages

            # ✅ Handle GPS/Telemetry Data
            temperature = payload_data.get("temperature", "N/A")
            humidity = payload_data.get("relative_humidity", "N/A")
            pressure = payload_data.get("barometric_pressure", "N/A")
            latitude = payload_data.get("latitude_i", "N/A")
            longitude = payload_data.get("longitude_i", "N/A")
            altitude = payload_data.get("altitude", "N/A")
            speed = payload_data.get("ground_speed", "N/A")
            rssi = packet.get("rssi", "N/A")
            snr = packet.get("snr", "N/A")

            print(f"📡 Received GPS/Telemetry from {sender_name}: Temp: {temperature}, Lat: {latitude}, Lon: {longitude}")

            # ✅ Log data ONLY if sender is in active_loggers
            if sender_name in active_loggers:
                csv_file = active_loggers[sender_name]
                ensure_csv_header(csv_file)
                with open(csv_file, "a", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow([timestamp_unix, timestamp_local, sender_name, temperature, humidity, pressure, latitude, longitude, altitude, speed, rssi, snr, "N/A"])
                print(f"📍 Logged telemetry data for {sender_name}")

    except Exception as e:
        print(f"⚠️ Unexpected Error in on_receive(): {e}")

# 🔹 Subscribe to Meshtastic events
pub.subscribe(on_receive, "meshtastic.receive")

# ✅ **MQTT Listener for Telemetry Data**
def on_message(client, userdata, message):
    """Process incoming MQTT messages from Meshtastic nodes."""
    global active_loggers

    try:
        payload = message.payload.decode("utf-8")
        data = json.loads(payload)

        print(f"📡 RAW MQTT DATA RECEIVED:\n{json.dumps(data, indent=2)}")  # Debugging output

        sender_id = data.get("from", None)
        sender_name = NODE_NAMES.get(sender_id, f"Unknown ({sender_id})")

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
        text_message = telemetry_data.get("text", "N/A")  # ✅ Capture text messages too

        print(f"📡 Processed Data: {sender_name}, Temp: {temperature}, Lat: {latitude}, Lon: {longitude}")  # Debug

        # ✅ **Log data ONLY if sender is in active_loggers**
        if sender_name in active_loggers:
            csv_file = active_loggers[sender_name]
            ensure_csv_header(csv_file)

            with open(csv_file, "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([timestamp_unix, timestamp_local, sender_name, temperature, humidity, pressure,
                                 latitude, longitude, altitude, speed, rssi, snr, text_message])

            print(f"📍 Logged telemetry data for {sender_name}")  # Debug

    except json.JSONDecodeError:
        print("⚠️ Error: Unable to decode JSON message.")
    except Exception as e:
        print(f"⚠️ Unexpected Error in on_message(): {e}")


# 🔹 MQTT Client Setup
def start_mqtt():
    client = mqtt.Client()

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("✅ Connected to MQTT broker successfully!")
            client.subscribe(MQTT_TOPIC)
        else:
            print(f"❌ Failed to connect to MQTT broker. Code {rc}")

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        print(f"🚀 Connecting to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}...")
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_forever()
    except Exception as e:
        print(f"⚠️ MQTT Connection Error: {e}")

# 🔹 Ensure the script runs
if __name__ == "__main__":
    print("🚀 Listening for messages...")
    start_mqtt()
