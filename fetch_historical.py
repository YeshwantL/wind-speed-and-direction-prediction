import requests
import pandas as pd
from datetime import datetime
from parse_metar import parse_metar

def fetch_historical_data(station_code, days=7):
    print(f"Fetching up to {days} days of history for {station_code} from NOAA...")
    
    hours = min(days * 24, 168)
    
    url = "https://aviationweather.gov/api/data/metar"
    params = {
        "ids": station_code,
        "format": "raw",
        "taf": "false",
        "hours": hours
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        text = response.text.strip()
        
        if not text or len(text) < 10:
            print("No historical data available.")
            return
        
        lines = [line.strip() for line in text.split('\n') if line.strip() and "METAR" in line]
        
        print(f"Found {len(lines)} METAR reports. Parsing...")
        
        parsed_records = []
        for line in lines:
            data = parse_metar(line)
            if data:
                ts_str = data.get('timestamp_str', '')
                if ts_str and len(ts_str) == 6:
                    try:
                        day = int(ts_str[:2])
                        hour = int(ts_str[2:4])
                        minute = int(ts_str[4:6])
                        
                        now = datetime.now()
                        year = now.year
                        month = now.month
                        
                        if day > now.day:
                            month -= 1
                            if month == 0:
                                month = 12
                                year -= 1
                        
                        dt = datetime(year, month, day, hour, minute)
                        data['timestamp_obj'] = dt
                        parsed_records.append(data)
                    except:
                        pass
        
        print(f"Parsed {len(parsed_records)} valid records.")
        
        if parsed_records:
            new_df = pd.DataFrame(parsed_records)
            
            csv_file = "weather_data.csv"
            try:
                existing_df = pd.read_csv(csv_file)
                combined_df = pd.concat([existing_df, new_df], ignore_index=True)
                combined_df = combined_df.drop_duplicates(subset=['timestamp_obj'], keep='last')
            except FileNotFoundError:
                combined_df = new_df
            
            combined_df['timestamp_obj'] = pd.to_datetime(combined_df['timestamp_obj'])
            combined_df = combined_df.sort_values('timestamp_obj')
            
            combined_df.to_csv(csv_file, index=False)
            print(f"✓ Saved {len(combined_df)} total records to {csv_file}.")
            print(f"  Date range: {combined_df['timestamp_obj'].min()} to {combined_df['timestamp_obj'].max()}")
        else:
            print("No valid METARs could be parsed.")

    except Exception as e:
        print(f"Error fetching history: {e}")

if __name__ == "__main__":
    station = input("Enter Station Code (e.g. VAAU): ").strip().upper()
    if station:
        fetch_historical_data(station, days=7)
