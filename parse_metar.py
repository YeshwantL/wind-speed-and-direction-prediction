import re
from datetime import datetime

def parse_metar(metar_string):
    if not metar_string:
        return None

    wind_pattern = r"(\d{3}|VRB)(\d{2,3})(KT|MPS|KMH)"
    time_pattern = r"(\d{6})Z"
    station_pattern = r"\b([A-Z]{4})\b"

    try:
        data = {}
        
        time_match = re.search(time_pattern, metar_string)
        if time_match:
            data['timestamp_str'] = time_match.group(1)

        wind_match = re.search(wind_pattern, metar_string)
        if wind_match:
            direction = wind_match.group(1)
            speed = int(wind_match.group(2))
            unit = wind_match.group(3)
            
            if direction == "VRB":
                data['wind_dir'] = 0 
                data['is_variable'] = True
            else:
                data['wind_dir'] = int(direction)
                data['is_variable'] = False
                
            if unit == "MPS":
                speed = int(speed * 1.94384)
            elif unit == "KMH":
                speed = int(speed * 0.539957)
                
            data['wind_speed'] = speed
            data['unit'] = 'KT'
            
            if 'timestamp_str' not in data:
                 data['timestamp_str'] = "000000"
                 
        else:
            if "00000KT" in metar_string:
                data['wind_dir'] = 0
                data['wind_speed'] = 0
                data['unit'] = 'KT'
                data['is_variable'] = False
                if 'timestamp_str' not in data: data['timestamp_str'] = "000000"
            else:
                return None 

        data['raw_metar'] = metar_string.strip()
        return data

    except Exception as e:
        print(f"Error parsing METAR: {e}")
        return None
