import requests
from datetime import datetime, timedelta

def get_latest_metar(station_code):
    try:
        data = get_from_noaa(station_code)
        if data:
            return data
    except Exception as e:
        print(f"NOAA fetch failed for {station_code}: {e}")

    try:
        print(f"NOAA failed/empty for {station_code}. Trying Ogimet...")
        data = get_from_ogimet(station_code)
        if data:
            return data
    except Exception as e:
        print(f"Ogimet fetch failed for {station_code}: {e}")
        
    return None

def get_from_noaa(station_code):
    url = "https://aviationweather.gov/api/data/metar"
    params = {
        "ids": station_code,
        "format": "raw",
        "taf": "false",
        "hours": 2
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=20)
        response.raise_for_status()
        text = response.text.strip()
        
        if not text or "No data found" in text or len(text) < 10:
            return None
            
        return text
    except requests.RequestException:
        return None

def get_from_ogimet(station_code):
    url = "http://www.ogimet.com/display_metars2.php"
    params = {
        "lang": "en",
        "lugar": station_code,
        "type": "ALL",
        "ord": "REV",
        "nil": "NO",
        "fmt": "txt",
        "hours": "24",
        "send": "send"
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        text = response.text
        
        start_marker = "<pre>"
        end_marker = "</pre>"
        
        start_idx = text.lower().find(start_marker)
        if start_idx == -1:
            return None
            
        end_idx = text.lower().find(end_marker, start_idx)
        if end_idx == -1:
            return None
            
        raw_content = text[start_idx + len(start_marker):end_idx].strip()
        
        clean_lines = [line.strip() for line in raw_content.split('\n') if line.strip() and not line.strip().startswith('#')]
        
        if not clean_lines:
            return None
            
        return "\n".join(clean_lines)

    except requests.RequestException:
        return None
