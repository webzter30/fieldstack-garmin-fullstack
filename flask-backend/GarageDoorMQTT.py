import json
import time
import paho.mqtt.client as mqtt
from datetime import datetime

# 🔹 Node name mapping
NODE_NAMES = {
    1128075612: "ROTAWEB",
    1128076496: "ZEBR",
    621112524: "TACO_NODE",
    860292840: "WEBZTER",
    1136082360: "V3BLGR",
    621112960: "TACO2",
    "!433ad94c": "NO_SCREEN_NODE"
}

# 🔹 MQTT config
MQTT_BROKER = "192.168.0.135"
#MESHTASTIC_TOPIC = "msh/+/json/GpsChannel/#"
MESHTASTIC_TOPIC = "msh/#"
ESP32_TOPIC = "garage/trigger"
MESHTASTIC_FEEDBACK_TOPIC = "msh/send"

# 🔹 Send command to ESP32 relay
def send_garage_command(cmd):
    try:
        pub = mqtt.Client()
        pub.connect(MQTT_BROKER, 1883, 60)
        pub.publish(ESP32_TOPIC, cmd)
        pub.disconnect()
        print(f"🚪 Sent command to ESP32: {cmd}")
    except Exception as e:
        print(f"❌ Failed to send command to ESP32: {e}")

# 🔹 Send message back to Meshtastic
def send_meshtastic_message(text):
    try:
        pub = mqtt.Client()
        pub.connect(MQTT_BROKER, 1883, 60)
        pub.publish(MESHTASTIC_FEEDBACK_TOPIC, json.dumps({"text": text}))
        pub.disconnect()
        print(f"📡 Sent feedback to Meshtastic: {text}")
    except Exception as e:
        print(f"❌ Failed to send feedback to Meshtastic: {e}")

# 🔹 MQTT message handler
def on_message(client, userdata, msg):
    try:
        payload_raw = msg.payload.decode("utf-8")
        payload = json.loads(payload_raw)

        print(f"📥 Topic: {msg.topic}")
        print(f"📦 Payload: {json.dumps(payload, indent=2)}")

        # Extract command from payload
        text = payload.get("payload", {}).get("text", "").strip().lower()
        sender_id = payload.get("from", None)
        sender_name = NODE_NAMES.get(sender_id, str(sender_id))

        if text in ["open", "close", "toggle"]:
            send_garage_command(text)
            send_meshtastic_message(f"🟢 Garage door is {text}ing (via {sender_name})")

        elif text == "garage status":
            # Placeholder response — add real status sensor logic later
            send_meshtastic_message("📦 Garage door status: UNKNOWN (sensor not installed)")

        else:
            print(f"ℹ️ Unhandled or irrelevant message: '{text}'")

    except Exception as e:
        print(f"❌ Error processing message: {e}")

# 🔹 Start MQTT client
def start_mqtt():
    client = mqtt.Client()
    client.on_connect = lambda c, u, f, rc: (
        print("✅ MQTT connected.") if rc == 0 else print(f"❌ MQTT connect failed: {rc}"),
        c.subscribe(MESHTASTIC_TOPIC)
    )
    client.on_message = on_message

    client.connect(MQTT_BROKER, 1883, 60)
    client.loop_forever()

# 🔹 Run
if __name__ == "__main__":
    print("🚀 GarageDoorMQTT running... Waiting for commands.")
    start_mqtt()


'''
import paho.mqtt.client as mqtt
import json

def on_message(client, userdata, message):
    print(f"📬 Topic: {message.topic}")
    print(f"📦 Payload: {message.payload.decode()}")
    try:
        data = json.loads(message.payload)
        cmd = data.get("payload", {}).get("text", "").lower()
        print(f"🔍 Extracted command: {cmd}")
        if cmd == "open":
            client.publish("garage/trigger", "open")
            print("🚪 Sent 'open' to ESP32!")
    except Exception as e:
        print("❌ JSON Error:", e)

client = mqtt.Client()
client.on_message = on_message
client.connect("192.168.0.135")
client.subscribe("msh/+/json/GpsChannel/#")
print("🚀 Listening for messages...")
client.loop_forever()
'''