import paho.mqtt.publish as publish

try:
    publish.single(
        topic="car/commands/send",
        payload='{"to":"!all", "text":"Hello from Python"}',
        hostname="192.168.0.123",
        port=1883
    )
    print("✅ Message sent")
except Exception as e:
    print(f"❌ MQTT publish failed: {e}")
