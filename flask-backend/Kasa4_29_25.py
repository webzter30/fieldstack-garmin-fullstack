

''''
import asyncio
from kasa import SmartPlug

async def main():
    plug = SmartPlug("192.168.0.232")  # ⬅️ Replace with your KP115's actual IP address

    print("Connecting to device...")
    await plug.update()

    print(f"\n🔌 Device Name: {plug.alias}")
    print(f"💡 Is On: {plug.is_on}")
    print(f"⚡ Current Power: {plug.emeter_realtime['power']} W")
    print(f"🔋 Voltage: {plug.emeter_realtime['voltage']} V")
    print(f"🔌 Current: {plug.emeter_realtime['current']} A")
    print(f"📊 Total Energy Used: {plug.emeter_realtime['total']} kWh")

    # Toggle the plug (turn it on if it's off, or off if it's on)
    print("\nToggling power...")
    if plug.is_on:
        await plug.turn_off()
        print("✅ Turned OFF")
    else:
        await plug.turn_on()
        print("✅ Turned ON")

if __name__ == "__main__":
    asyncio.run(main())
'''
'''
import asyncio
import os
from kasa import Discover
from kasa.iot import IotPlug

async def main():
    export KASA_USERNAME='webzter30@gmail.com'
    export KASA_PASSWORD='Thirty+one=33'
    

    kasa_username = os.getenv("webzter30@gmail.com")
    kasa_password = os.getenv("Thirty+one=33")

    if not kasa_username or not kasa_password:
        print("❗ Error: Environment variables KASA_USERNAME and/or KASA_PASSWORD are not set.")
        return

    print("🔎 Discovering devices with Kasa credentials...")
    
    devices = await Discover.discover(
        discovery_timeout=15, 
        username=kasa_username, 
        password=kasa_password
    )

    if not devices:
        print("❗ No devices found.")
        return

    print(f"✅ Found {len(devices)} device(s).")

    for addr, dev in devices.items():
        print(f"\n🔌 Device: {dev.alias} at {addr}")

        await dev.update()

        print(f"💡 Is On: {dev.is_on}")
        if hasattr(dev, 'emeter_realtime'):
            print(f"⚡ Current Power: {dev.emeter_realtime['power']} W")
            print(f"🔋 Voltage: {dev.emeter_realtime['voltage']} V")
            print(f"🔌 Current: {dev.emeter_realtime['current']} A")
            print(f"📊 Total Energy Used: {dev.emeter_realtime['total']} kWh")
        else:
            print("⚡ Energy monitoring not supported on this device.")

        # Toggle the plug (optional)
        print("\nToggling power...")
        if dev.is_on:
            await dev.turn_off()
            print("✅ Turned OFF")
        else:
            await dev.turn_on()
            print("✅ Turned ON")

if __name__ == "__main__":
    asyncio.run(main())

'''
'''
import asyncio
from kasa import Discover
from kasa.iot import IotPlug

# 🔐 Directly insert your credentials here (NOT recommended for public use)
KASA_USERNAME = "webzter30"
KASA_PASSWORD = "Thirty+one=33"

async def main():
    if not KASA_USERNAME or not KASA_PASSWORD:
        print("❗ Error: Kasa username/password not set.")
        return

    print("🔎 Discovering devices with Kasa credentials...")

    devices = await Discover.discover(
        discovery_timeout=15,
        username=KASA_USERNAME,
        password=KASA_PASSWORD
    )

    if not devices:
        print("❗ No devices found.")
        return

    print(f"✅ Found {len(devices)} device(s).")

    for addr, dev in devices.items():
        print(f"\n🔌 Device: {dev.alias} at {addr}")
        await dev.update()

        print(f"💡 Is On: {dev.is_on}")
        if hasattr(dev, 'emeter_realtime'):
            print(f"⚡ Current Power: {dev.emeter_realtime['power']} W")
            print(f"🔋 Voltage: {dev.emeter_realtime['voltage']} V")
            print(f"🔌 Current: {dev.emeter_realtime['current']} A")
            print(f"📊 Total Energy Used: {dev.emeter_realtime['total']} kWh")
        else:
            print("⚡ Energy monitoring not supported on this device.")

        # Toggle the plug
        print("\nToggling power...")
        if dev.is_on:
            await dev.turn_off()
            print("✅ Turned OFF")
        else:
            await dev.turn_on()
            print("✅ Turned ON")

if __name__ == "__main__":
    asyncio.run(main())
'''

import asyncio
from kasa import Discover
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Replace with your plug's IP and Kasa credentials
DEVICE_IP = "192.168.0.207"          # ⬅️ Set this to your actual KP115 IP address
KASA_USERNAME = "webzter30@gmail.com"     # ⬅️ Your TP-Link account email
KASA_PASSWORD = "Thirty+one=33"       # ⬅️ Your TP-Link account password

async def main():
    print(f"🔎 Connecting to device at {DEVICE_IP}...")

    try:
        dev = await Discover.discover_single(
            DEVICE_IP,
            username=KASA_USERNAME,
            password=KASA_PASSWORD
        )
    except Exception as e:
        print(f"❗ Failed to connect: {e}")
        return

    # Optionally toggle or read energy info
    await dev.update()
    print(f"✅ Device: {dev.alias}")
    print(f"💡 Is On: {dev.is_on}")

    if hasattr(dev, "emeter_realtime"):
        print(f"⚡ Power: {dev.emeter_realtime['power']} W")
        print(f"🔋 Voltage: {dev.emeter_realtime['voltage']} V")
        print(f"🔌 Current: {dev.emeter_realtime['current']} A")
        print(f"📊 Total Energy: {dev.emeter_realtime['total']} kWh")

    # Toggle the device
    #print("🔁 Toggling power...")
    #if dev.is_on:
     #   await dev.turn_off()
     #   print("✅ Turned OFF")
    #else:
     #   await dev.turn_on()
     #   print("✅ Turned ON")

if __name__ == "__main__":
    asyncio.run(main())


'''
import asyncio
from kasa import Discover

async def main():
    dev = await Discover.discover_single("192.168.0.232",username="webzter30@gmail.com",password="Thirty+one=33")
    await dev.turn_off()
    await dev.update()

if __name__ == "__main__":
    asyncio.run(main())
    '''