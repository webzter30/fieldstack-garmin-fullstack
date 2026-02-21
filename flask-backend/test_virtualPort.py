from meshtastic.serial_interface import SerialInterface
import time

interface = SerialInterface('/tmp/meshtastic0')

def on_receive(packet, interface):
    print("Received packet:", packet)

from pubsub import pub
pub.subscribe(on_receive, "meshtastic.receive")

print("Listening for messages...")
while True:
    time.sleep(1)  # Keep the script running
