
'''
from flask_mqtt import Mqtt
import json

mqtt = Mqtt()
mqtt_data = []  # To store incoming MQTT data

def init_mqtt(app):
    """Initialize MQTT with Flask app."""
    mqtt.init_app(app)

    @mqtt.on_connect()
    def handle_connect(client, userdata, flags, rc):
        print(f"Connected to MQTT broker with result code {rc}")
        mqtt.subscribe("#")  # Subscribe to all topics for testing

@mqtt.on_message()
def handle_message(client, userdata, message):
    print(f"Received message on {message.topic}: {message.payload.decode()}")
    try:
        # Decode the raw payload
        raw_payload = message.payload.decode()

        # Attempt to parse JSON; fallback to raw payload if not JSON
        try:
            parsed_payload = json.loads(raw_payload)
            # Check if the payload itself contains a "payload" key
            if isinstance(parsed_payload, dict) and "payload" in parsed_payload:
                payload = parsed_payload["payload"]
            else:
                payload = parsed_payload  # Use the entire parsed object
        except json.JSONDecodeError:
            # If payload is not JSON, treat it as plain text or number
            payload = raw_payload

        # Append parsed data to mqtt_data
        mqtt_data.append({
            "topic": message.topic,
            "payload": payload
        })

    except Exception as e:
        print(f"Error processing message: {e}")

   
def get_mqtt_data():
    """Return the latest MQTT data."""
    return mqtt_data
'''


from flask_mqtt import Mqtt
import json
import time
from threading import Thread, Event
from datetime import datetime


mqtt = Mqtt()
mqtt_data = []
CACHE_FILE = "mqtt_cache.json"
MAX_DATA_SIZE = 20
cache_stop_event = Event()

def load_cache():
    try:
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, "r") as cache_file:
                return json.load(cache_file)
    except Exception as e:
        print(f"Error loading cache: {e}")
    return []

def save_cache(mqtt_data):
    try:
        with open(CACHE_FILE, "w") as cache_file:
            json.dump(mqtt_data, cache_file)
    except Exception as e:
        print(f"Error saving cache: {e}")

def periodic_cache_save():
    while not cache_stop_event.is_set():
        save_cache(mqtt_data)
        time.sleep(60)

cache_thread = Thread(target=periodic_cache_save, daemon=True)
cache_thread.start()

def init_mqtt(app):
    mqtt.init_app(app)

    @mqtt.on_connect()
    def handle_connect(client, userdata, flags, rc):
        print(f"Connected to MQTT broker with result code {rc}")
        mqtt.subscribe("#")


    '''
    @mqtt.on_message()
    def handle_message(client, userdata, message):
        try:
            raw_payload = message.payload.decode()
            payload = json.loads(raw_payload) if raw_payload.startswith("{") else raw_payload
            readable_timestamp = datetime.fromtimestamp(time.time()).strftime("%Y-%m-%d %H:%M:%S")
            placeholder = "because I can"
            mqtt_data.append({"topic": message.topic, 
                              "payload": payload,
                              "timestamp": readable_timestamp,
                              "placeholder": placeholder
                              })
                            

            if len(mqtt_data) > MAX_DATA_SIZE:
                mqtt_data.pop(0)
        except Exception as e:
            print(f"Error processing message: {e}")
'''
# 2/22/25
'''
    @mqtt.on_message()
    def handle_message(client, userdata, message):
        print(f"Received message on {message.topic}: {message.payload.decode()}")
        readable_timestamp = datetime.fromtimestamp(time.time()).strftime("%Y-%m-%d %H:%M:%S")
        try:
            # Decode the raw payload
            raw_payload = message.payload.decode()

            # Parse the topic to extract identifiers (e.g., node ID)
            topic_parts = message.topic.split("/")
            if len(topic_parts) >= 2:
                node_id = topic_parts[1]  # Extract node ID
                child_id = topic_parts[2] if len(topic_parts) > 2 else "unknown"

                # Parse the payload
                try:
                    parsed_payload = json.loads(raw_payload)
                except json.JSONDecodeError:
                    parsed_payload = {"value": raw_payload}  # Fallback if payload is not JSON

                # Append parsed data to mqtt_data
                mqtt_data.append({
                    "node_id": node_id,
                    "child_id": child_id,
                    "topic": message.topic,
                    "payload": parsed_payload,
                    "timestamp": readable_timestamp  #time.time()
                })

                # Limit data size
                if len(mqtt_data) > MAX_DATA_SIZE:
                    mqtt_data.pop(0)

        except Exception as e:
            print(f"Error processing MQTT message: {e}")

            
            '''

@mqtt.on_message()
def handle_message(client, userdata, message):
    try:
        # ✅ Safely decode the message, handling errors
        try:
            raw_payload = message.payload.decode("utf-8")
        except UnicodeDecodeError:
            print(f"⚠️ Warning: Non-UTF-8 message received on {message.topic}. Raw data: {message.payload}")
            raw_payload = "<Non-UTF-8 Data>"

        print(f"Received message on {message.topic}: {raw_payload}")

        readable_timestamp = datetime.fromtimestamp(time.time()).strftime("%Y-%m-%d %H:%M:%S")

        # ✅ Parse the topic to extract node and child identifiers
        topic_parts = message.topic.split("/")
        node_id = topic_parts[1] if len(topic_parts) >= 2 else "unknown"
        child_id = topic_parts[2] if len(topic_parts) > 2 else "unknown"

        # ✅ Safely parse the payload (handles non-JSON messages)
        try:
            parsed_payload = json.loads(raw_payload)
        except json.JSONDecodeError:
            parsed_payload = {"value": raw_payload}  # Fallback if payload is not JSON

        # ✅ Append parsed data to mqtt_data
        mqtt_data.append({
            "node_id": node_id,
            "child_id": child_id,
            "topic": message.topic,
            "payload": parsed_payload,
            "timestamp": readable_timestamp
        })

        # ✅ Limit data size
        if len(mqtt_data) > MAX_DATA_SIZE:
            mqtt_data.pop(0)

    except Exception as e:
        print(f"Error processing MQTT message: {e}")


def get_mqtt_data():
    return mqtt_data
