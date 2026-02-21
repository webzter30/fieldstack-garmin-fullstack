import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to MQTT broker!")
        client.subscribe("test/topic")
    else:
        print(f"❌ Connection failed with error code {rc}")

def on_message(client, userdata, message):
    print(f"📌 Received message: {message.payload.decode()} on topic {message.topic}")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

try:
    print("🚀 Attempting to connect to MQTT broker...")
    client.connect("192.168.0.135", 1883, 60)
    client.loop_start()

    # Keep script running
    while True:
        pass
except Exception as e:
    print(f"⚠️ MQTT Connection Error: {e}")
