import json, requests, sys
url = 'http://127.0.0.1:5000/data/live'
try:
    r = requests.get(url, timeout=5)
    r.raise_for_status()
except Exception as e:
    print('Failed to fetch live data:', e)
    sys.exit(1)
data = r.json()
if not data:
    print('Live data empty')
    sys.exit(1)
# Compute basic stats
import pandas as pd
df = pd.DataFrame(data)
print('Rows fetched:', len(df))
print('Columns:', df.columns.tolist())
print('Timestamp range:')
print('  earliest:', df['timestamp'].min())
print('  latest:  ', df['timestamp'].max())
for col in ['vehicle_count', 'aqi', 'temperature']:
    if col in df:
        print(f'{col}: min={df[col].min()}, max={df[col].max()}, mean={df[col].mean():.2f}')
