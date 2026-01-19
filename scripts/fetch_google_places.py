import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

BASE_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"

cities = [
    "Dublin", "Cork", "Galway", "Limerick",
    "Waterford", "Kilkenny", "Sligo", "Athlone"
]

results = []

for city in cities:
    print(f"Fetching places for {city}")

    params = {
        "query": f"restaurants and pubs in {city}, Ireland",
        "key": API_KEY
    }

    response = requests.get(BASE_URL, params=params)
    data = response.json()

    for place in data.get("results", []):
        results.append({
            "name": place.get("name"),
            "address": place.get("formatted_address"),
            "lat": place["geometry"]["location"]["lat"],
            "lon": place["geometry"]["location"]["lng"],
            "rating": place.get("rating"),
            "user_ratings_total": place.get("user_ratings_total"),
            "price_level": place.get("price_level"),
            "types": ",".join(place.get("types", [])),
            "source": "google"
        })

    time.sleep(2)

df = pd.DataFrame(results)
df.to_csv("data/raw/google_places_ireland.csv", index=False)

print("Saved Google Places data")
