import pandas as pd
import numpy as np
from rapidfuzz import fuzz
from geopy.distance import geodesic

# ---------------------------------------------------
# Load datasets
# ---------------------------------------------------

google = pd.read_csv("data/raw/google_places_ireland.csv")
osm = pd.read_csv("data/raw/osm_food_places.csv")

print("Google rows:", len(google))
print("OSM rows:", len(osm))


# ---------------------------------------------------
# Basic cleaning
# ---------------------------------------------------

def clean_name(name):
    if pd.isna(name):
        return ""
    return (
        name.lower()
        .replace("&", "and")
        .replace("'", "")
        .replace(".", "")
        .strip()
    )

google["clean_name"] = google["name"].apply(clean_name)
osm["clean_name"] = osm["name"].apply(clean_name)

google = google.dropna(subset=["lat", "lon"])
osm = osm.dropna(subset=["lat", "lon"])


# ---------------------------------------------------
# Haversine distance function
# ---------------------------------------------------

def distance_meters(lat1, lon1, lat2, lon2):
    return geodesic((lat1, lon1), (lat2, lon2)).meters


# ---------------------------------------------------
# Matching logic
# ---------------------------------------------------

MATCH_DISTANCE = 60      # meters
NAME_SIMILARITY = 80     # %

merged_rows = []
matched_osm = set()

print("Matching venues...")

for _, g in google.iterrows():

    best_match = None
    best_score = 0

    for idx, o in osm.iterrows():

        if idx in matched_osm:
            continue

        dist = distance_meters(
            g["lat"], g["lon"],
            o["lat"], o["lon"]
        )

        if dist > MATCH_DISTANCE:
            continue

        name_score = fuzz.token_sort_ratio(
            g["clean_name"], o["clean_name"]
        )

        if name_score > best_score:
            best_score = name_score
            best_match = (idx, o, dist, name_score)

    if best_match and best_score >= NAME_SIMILARITY:
        idx, o, dist, score = best_match
        matched_osm.add(idx)

        merged_rows.append({
            "name": g["name"],
            "latitude": g["lat"],
            "longitude": g["lon"],
            "city": o.get("city", None),

            "rating": g.get("rating"),
            "reviews": g.get("user_ratings_total"),
            "price_level": g.get("price_level"),

            "amenity": o.get("amenity"),
            "cuisine": o.get("cuisine"),
            "opening_hours": o.get("opening_hours"),

            "google_source": True,
            "osm_source": True,

            "match_distance_m": round(dist, 2),
            "name_similarity": score
        })

    else:
        merged_rows.append({
            "name": g["name"],
            "latitude": g["lat"],
            "longitude": g["lon"],
            "city": None,

            "rating": g.get("rating"),
            "reviews": g.get("user_ratings_total"),
            "price_level": g.get("price_level"),

            "amenity": None,
            "cuisine": None,
            "opening_hours": None,

            "google_source": True,
            "osm_source": False,

            "match_distance_m": None,
            "name_similarity": None
        })


# ---------------------------------------------------
# Add unmatched OSM venues
# ---------------------------------------------------

for idx, o in osm.iterrows():

    if idx in matched_osm:
        continue

    merged_rows.append({
        "name": o.get("name"),
        "latitude": o.get("lat"),
        "longitude": o.get("lon"),
        "city": o.get("city"),

        "rating": None,
        "reviews": None,
        "price_level": None,

        "amenity": o.get("amenity"),
        "cuisine": o.get("cuisine"),
        "opening_hours": o.get("opening_hours"),

        "google_source": False,
        "osm_source": True,

        "match_distance_m": None,
        "name_similarity": None
    })


# ---------------------------------------------------
# Save master dataset
# ---------------------------------------------------

final_df = pd.DataFrame(merged_rows)

final_df.to_csv(
    "data/processed/irish_food_master_dataset.csv",
    index=False
)

print("\n✅ Master dataset created")
print("Total venues:", len(final_df))
