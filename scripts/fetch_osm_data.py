import requests
import pandas as pd
import time

OVERPASS_URL = "https://overpass.kumi.systems/api/interpreter"

cities = {
    "Dublin": "Ireland",
    "Cork": "Ireland",
    "Galway": "Ireland",
    "Limerick": "Ireland",
    "Waterford": "Ireland",
    "Kilkenny": "Ireland",
    "Sligo": "Ireland",
    "Athlone": "Ireland"
}

all_places = []

for city in cities:

    print(f"Fetching OSM data for {city}...")

    query = f"""
    [out:json][timeout:90];

    area["name"="{city}"]["boundary"="administrative"]->.searchArea;

    (
      node["amenity"="restaurant"](area.searchArea);
      node["amenity"="pub"](area.searchArea);
      node["amenity"="cafe"](area.searchArea);
      node["amenity"="fast_food"](area.searchArea);
    );

    out tags center;
    """

    try:
        response = requests.post(OVERPASS_URL, data=query, timeout=120)
    except requests.exceptions.RequestException as e:
        print("Request failed:", e)
        continue

    if response.status_code != 200:
        print(f"⚠️ {city} failed (HTTP {response.status_code})")
        continue

    data = response.json()

    for el in data.get("elements", []):
        tags = el.get("tags", {})

        all_places.append({
            "name": tags.get("name"),
            "amenity": tags.get("amenity"),
            "cuisine": tags.get("cuisine"),
            "lat": el.get("lat"),
            "lon": el.get("lon"),
            "city": city,
            "opening_hours": tags.get("opening_hours"),
            "source": "openstreetmap"
        })

    time.sleep(10)  # CRITICAL

df = pd.DataFrame(all_places)
df.to_csv("data/raw/osm_food_places.csv", index=False)

print(f"\n✅ Saved {len(df)} OpenStreetMap places")
