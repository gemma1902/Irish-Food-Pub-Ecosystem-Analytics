import requests
import pandas as pd
import time
import os

OVERPASS_URL = "https://lz4.overpass-api.de/api/interpreter"

amenities = ["restaurant", "pub", "cafe", "bar"]

counties_bbox = {
    "Dublin": "53.20,-6.50,53.45,-6.10",
    "Cork": "51.80,-9.70,52.10,-8.30",
    "Kerry": "51.60,-10.40,52.40,-9.40",
    "Galway": "53.00,-9.50,53.50,-8.50",
    "Clare": "52.80,-9.75,53.10,-8.80",
    "Wicklow": "52.95,-6.60,53.30,-6.00",
    "Mayo": "53.50,-10.50,54.20,-8.50",
    "Waterford": "52.10,-7.90,52.35,-6.80",
    "Donegal": "54.60,-9.90,55.25,-7.50",
    "Louth": "53.70,-7.30,54.10,-6.30"
}

all_places = []

for county, bbox in counties_bbox.items():
    print(f"\nFetching OSM data for {county}...")
    
    for amenity in amenities:
        print(f"  → Amenity: {amenity}")
        
        query = f"""
        [out:json][timeout:180];
        node["amenity"="{amenity}"]({bbox});
        out tags center;
        """
        
        for attempt in range(3):
            try:
                response = requests.post(OVERPASS_URL, data=query, timeout=180)
                response.raise_for_status()
                data = response.json()
                break
            except (requests.exceptions.RequestException, ValueError) as e:
                print(f"Attempt {attempt+1} failed for {county} / {amenity}: {e}")
                time.sleep(10)
        else:
            print(f"⚠️ Skipping {county} / {amenity} after 3 failed attempts")
            continue
        
        for el in data.get("elements", []):
            tags = el.get("tags", {})
            all_places.append({
                "name": tags.get("name"),
                "amenity": tags.get("amenity"),
                "cuisine": tags.get("cuisine"),
                "lat": el.get("lat"),
                "lon": el.get("lon"),
                "county": county,
                "opening_hours": tags.get("opening_hours"),
                "source": "openstreetmap"
            })
        
        time.sleep(5)  # delay between amenity queries

    time.sleep(5)  # delay between counties

# Save results
df = pd.DataFrame(all_places)
os.makedirs("data/raw", exist_ok=True)
df.drop_duplicates(subset=["name", "lat", "lon"], inplace=True)
df.to_csv("data/raw/osm_food_places_counties_bbox.csv", index=False)

print(f"\n✅ Saved {len(df)} OpenStreetMap places")
