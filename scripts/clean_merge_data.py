import pandas as pd
import os

# Paths to your saved CSVs
google_path = "data/raw/google_places_ireland.csv"
osm_path = "data/raw/osm_food_places_counties_bbox.csv"

# Load datasets
df_google = pd.read_csv(google_path)
df_osm = pd.read_csv(osm_path)

# Standardize columns
# Make sure both datasets have same column names for merging
df_google.rename(columns={
    "types": "amenity_types",
    "source": "source"
}, inplace=True)

df_osm.rename(columns={
    "amenity": "amenity_types",
    "source": "source"
}, inplace=True)

# Some OSM entries might have missing names, drop them
df_google = df_google.dropna(subset=["name", "lat", "lon"])
df_osm = df_osm.dropna(subset=["name", "lat", "lon"])

# Add a column to identify source if missing
if "source" not in df_google.columns:
    df_google["source"] = "google"
if "source" not in df_osm.columns:
    df_osm["source"] = "openstreetmap"

# Merge datasets
df_combined = pd.concat([df_google, df_osm], ignore_index=True)

# Deduplicate by name + coordinates
df_combined.drop_duplicates(subset=["name", "lat", "lon"], inplace=True)

# Optional: sort by county then name
df_combined.sort_values(by=["county", "name"], inplace=True)

# Save merged dataset
df_combined.to_csv("data/processed/merged_food_places_counties.csv", index=False)

print(f"\n✅ Saved {len(df_combined)} merged food & drink places")
