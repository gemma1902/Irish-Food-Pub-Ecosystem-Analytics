import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

BASE_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"

ccounties = [
    "Dublin",
    "Cork",
    "Kerry",
    "Galway",
    "Clare",
    "Wicklow",
    "Mayo",
    "Waterford",
    "Donegal",
    "Louth"
]


results = []

for county in ccounties:

    print(f"Fetching Google Places for {county}")

    params = {
        "query": f"restaurant OR pub OR cafe OR bar in {county}, Ireland",
        "key": API_KEY
    }

    while True:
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

        next_page = data.get("next_page_token")

        if not next_page:
            break

        # Google requires delay before next token works
        time.sleep(2)

        params["pagetoken"] = next_page

    time.sleep(3)

df = pd.DataFrame(results)
df.drop_duplicates(subset=["name", "lat", "lon"], inplace=True)

df.to_csv("data/raw/google_places_ireland.csv", index=False)

print(f"\n✅ Saved {len(df)} Google Places")
