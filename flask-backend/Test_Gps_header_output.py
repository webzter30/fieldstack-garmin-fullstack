import pandas as pd
df = pd.read_csv("taco_telemetry_data.csv", encoding="utf-8-sig")
print(df.columns)


df = pd.read_csv("taco_telemetry_data.csv", encoding="utf-8-sig")
# Remove leading/trailing whitespace and all double quotes
df.columns = df.columns.str.strip().str.replace('"', '')
print(df.columns)

