#import pandas as pd
#import json
#import pytz
#from datetime import datetime


'''
# Load CSV data
#CSV_FILE = "taco_telemetry_data.csv"
CSV_FILE = "logs_ZEBR.csv"
# Time filtering (Adjusting for UTC to local time)
LOCAL_TZ = pytz.timezone("America/Los_Angeles")
START_TIME = "2025-03-14 17:03:24"  # Local time (PST)
END_TIME = "2025-03-14 23:37:10"    # Local time (PST)

# Convert to UTC and remove timezone info
start_time_utc = LOCAL_TZ.localize(datetime.strptime(START_TIME, "%Y-%m-%d %H:%M:%S")).astimezone(pytz.utc).replace(tzinfo=None)
end_time_utc = LOCAL_TZ.localize(datetime.strptime(END_TIME, "%Y-%m-%d %H:%M:%S")).astimezone(pytz.utc).replace(tzinfo=None)

# Load DataFrame
df = pd.read_csv(CSV_FILE)

# filter any extra quotes in the header
df.columns = df.columns.str.strip().str.replace('"', '')
# Ensure timestamp is parsed correctly as naive datetime
df["timestamp_local"] = pd.to_datetime(df["timestamp_local"], errors="coerce").dt.tz_localize(None)

# Convert latitude and longitude to numeric and drop NaN values
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

# Filter only V3BLGR node and valid time range
df_filtered = df[
    (df["sender_name"] == "ZEBR") &
    #(df["timestamp_local"] >= start_time_utc) &
    #(df["timestamp_local"] <= end_time_utc) &
    (df["latitude"].notna()) & (df["longitude"].notna())  # Remove NaN lat/lon
]

# Convert filtered data to GeoJSON format
geojson = {
    "type": "FeatureCollection",
    "features": []
}

for _, row in df_filtered.iterrows():
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [row["longitude"] / 1e7, row["latitude"] / 1e7]  # Convert from Meshtastic format
        },
        "properties": {
            "timestamp": row["timestamp_local"].strftime("%Y-%m-%d %H:%M:%S"),
            "altitude": None if pd.isna(row["altitude"]) else row["altitude"],
            "speed": None if pd.isna(row["speed"]) else row["speed"],
            "rssi": row["rssi"],
            "snr": row["snr"]
        }
    }
    geojson["features"].append(feature)

# Save to GeoJSON file
OUTPUT_FILE = "ZEBRA_gps_points.geojson"
with open(OUTPUT_FILE, "w") as f:
    json.dump(geojson, f, indent=4)

print(f"✅ Extracted {len(geojson['features'])} GPS points for 'V3BLGR' from {START_TIME} to {END_TIME}")
print(f"📂 Saved to {OUTPUT_FILE}")

'''
import pandas as pd
import json
import pytz
from datetime import datetime

# Load CSV data
CSV_FILE = "logs_ZEBR.csv"

# Time filtering (Adjusting for UTC to local time)
LOCAL_TZ = pytz.timezone("America/Los_Angeles")
START_TIME = "2025-03-14 17:03:24"  # Local time (PST)
END_TIME = "2025-03-14 23:37:10"    # Local time (PST)

# Convert to UTC and remove timezone info
start_time_utc = LOCAL_TZ.localize(datetime.strptime(START_TIME, "%Y-%m-%d %H:%M:%S")).astimezone(pytz.utc).replace(tzinfo=None)
end_time_utc = LOCAL_TZ.localize(datetime.strptime(END_TIME, "%Y-%m-%d %H:%M:%S")).astimezone(pytz.utc).replace(tzinfo=None)

# Load DataFrame
df = pd.read_csv(CSV_FILE)

# Clean headers
df.columns = df.columns.str.strip().str.replace('"', '')

# Parse timestamps
df["timestamp_local"] = pd.to_datetime(df["timestamp_local"], errors="coerce").dt.tz_localize(None)

# Convert numeric fields, handling 'N/A'
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
df["altitude"] = pd.to_numeric(df["altitude"], errors="coerce")
df["speed"] = pd.to_numeric(df["speed"], errors="coerce")
df["rssi"] = pd.to_numeric(df["rssi"], errors="coerce")
df["snr"] = pd.to_numeric(df["snr"], errors="coerce")

# Filter only ZEBR rows with valid lat/lon
df_filtered = df[
    (df["sender_name"] == "ZEBR") &
    (df["latitude"].notna()) &
    (df["longitude"].notna()) &
    (df["latitude"].between(-90 * 1e7, 90 * 1e7)) &
    (df["longitude"].between(-180 * 1e7, 180 * 1e7))
]

print("✅ ZEBR points with valid GPS:", len(df_filtered))

# Build GeoJSON
geojson = {
    "type": "FeatureCollection",
    "features": []
}

for _, row in df_filtered.iterrows():
    properties = {
        "timestamp": row["timestamp_local"].strftime("%Y-%m-%d %H:%M:%S")
    }

    # Only include non-null optional fields
    if pd.notna(row.get("altitude")):
        properties["altitude"] = row["altitude"]
    if pd.notna(row.get("speed")):
        properties["speed"] = row["speed"]
    if pd.notna(row.get("rssi")):
        properties["rssi"] = row["rssi"]
    if pd.notna(row.get("snr")):
        properties["snr"] = row["snr"]

    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [row["longitude"] / 1e7, row["latitude"] / 1e7]
        },
        "properties": properties
    }

    geojson["features"].append(feature)

# Save to GeoJSON file
OUTPUT_FILE = "ZEBRA_gps_points.geojson"
with open(OUTPUT_FILE, "w") as f:
    json.dump(geojson, f, indent=4, allow_nan=False)

print(f"✅ Extracted {len(geojson['features'])} GPS points for 'ZEBR' from {START_TIME} to {END_TIME}")
print(f"📂 Saved to {OUTPUT_FILE}")
