

'''
import serial
import time

# Replace '/dev/ttyUSB0' with your actual port
SERIAL_PORT = "/dev/ttyUSB0"
BAUD_RATE = 115200  # Default Meshtastic baud rate

# Open serial connection
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)

def send_command(command):
    """Send a command to the Meshtastic node via serial."""
    ser.write((command + "\n").encode('utf-8'))  # Send command
    time.sleep(1)  # Wait for a response
    response = ser.read_all().decode('utf-8')  # Read response
    return response

try:
    # Request GPS Position
    print("Requesting GPS Position...")
    response = send_command("!pos")
    print("Response:", response)

finally:
    ser.close()  # Close the serial connection
'''


''''
import meshtastic
from meshtastic.serial_interface import SerialInterface
import time

# Connect to the Meshtastic device
interface = SerialInterface('/dev/ttyUSB0')

def send_message(text, channel_index=0):
    """Send a message on a specific channel (GpsChannel)."""
    print(f"📤 Sending message: '{text}' on GpsChannel (index {channel_index})")
    interface.sendText(text, channelIndex=channel_index)  # Specify the correct channel
    time.sleep(2)  # Allow time for transmission

try:
    while True:
        send_message("sendPosition()", channel_index=0)  # Ensure sending on GpsChannel
        time.sleep(40)  # Send message every 40 seconds

except KeyboardInterrupt:
    print("\n🔌 Stopping script.")
    interface.close()
'''
'''
import meshtastic
from meshtastic.serial_interface import SerialInterface
import time

# Connect to the Meshtastic device
interface = SerialInterface('/dev/ttyUSB0')

def send_gps_position(channel_index=0):
    """Retrieve and send actual GPS coordinates on GpsChannel."""
    node_info = interface.getMyNodeInfo()
    
    if 'position' in node_info:
        lat = node_info['position'].get('latitude', 'Unknown')
        lon = node_info['position'].get('longitude', 'Unknown')
        alt = node_info['position'].get('altitude', 'Unknown')

        gps_message = f"📍 GPS Position: Lat: {lat}, Lon: {lon}, Alt: {alt}m"
        print(f"📤 Sending GPS position on GpsChannel (index {channel_index}): {gps_message}")
        interface.sendText(gps_message, channelIndex=channel_index)  # Send to GpsChannel
    else:
        print("⚠️ No GPS data available. Make sure GPS is enabled on the node.")

try:
    while True:
        send_gps_position(channel_index=0)  # Send GPS data on GpsChannel
        time.sleep(40)  # Repeat every 40 seconds

except KeyboardInterrupt:
    print("\n🔌 Stopping script.")
    interface.close()

'''
import meshtastic
from meshtastic.serial_interface import SerialInterface
from pubsub import pub
import time

def on_receive(packet, interface):
    """Callback function to handle received packets."""
    try:
        if 'decoded' in packet and packet['decoded']['portnum'] == 'TEXT_MESSAGE_APP':
            message_bytes = packet['decoded']['payload']
            message_string = message_bytes.decode('utf-8')
            print(f"📥 Received message: {message_string}")
            # Send acknowledgment
            ack_message = f"ACK: Hello I Received your message '{message_string}'"
            interface.sendText(ack_message)
            print(f"📤 Sent acknowledgment: {ack_message}")
    except KeyError as e:
        print(f"Error processing packet: {e}")

def main():
    # Connect to the Meshtastic device
    interface = SerialInterface('/dev/ttyUSB0')
    pub.subscribe(on_receive, 'meshtastic.receive')

    print("✅ Listening for incoming messages...")
    try:
        while True:
            time.sleep(1)  # Keep the script running
    except KeyboardInterrupt:
        print("\n🔌 Stopping script.")
    finally:
        interface.close()

if __name__ == "__main__":
    main()
