import requests

API_KEY = settings.google_maps_api_key
from .config import settings
def get_geocode(address_string):


    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {
        "address": address_string,
        "key": API_KEY,
        "region": "vn"
    }
   
    response = requests.get(url, params=params)
    data = response.json()
   
    if data["status"] == "OK":
        # Trả về tọa độ
        return data["results"][0]["geometry"]["location"] # { "lat": ..., "lng": ... }
    else:
        # "ZERO_RESULTS" -> Địa chỉ sai hoặc vỉa hè
        return None