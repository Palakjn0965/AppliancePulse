import json
import os
import random
import pandas as pd
import numpy as np

# Set random seed for reproducibility
random.seed(42)
np.random.seed(42)

# 1. Define 20 Indian cities with water hardness and AQI/dust index
cities_data = {
    "Delhi": {"water_hardness_ppm": 350, "aqi_dust_index": 180, "avg_tds": 450},
    "Mumbai": {"water_hardness_ppm": 60, "aqi_dust_index": 75, "avg_tds": 90},
    "Bengaluru": {"water_hardness_ppm": 220, "aqi_dust_index": 65, "avg_tds": 280},
    "Chennai": {"water_hardness_ppm": 400, "aqi_dust_index": 85, "avg_tds": 520},
    "Kolkata": {"water_hardness_ppm": 150, "aqi_dust_index": 110, "avg_tds": 200},
    "Hyderabad": {"water_hardness_ppm": 250, "aqi_dust_index": 95, "avg_tds": 320},
    "Pune": {"water_hardness_ppm": 120, "aqi_dust_index": 70, "avg_tds": 150},
    "Ahmedabad": {"water_hardness_ppm": 300, "aqi_dust_index": 130, "avg_tds": 380},
    "Jaipur": {"water_hardness_ppm": 280, "aqi_dust_index": 120, "avg_tds": 350},
    "Lucknow": {"water_hardness_ppm": 240, "aqi_dust_index": 140, "avg_tds": 310},
    "Surat": {"water_hardness_ppm": 180, "aqi_dust_index": 90, "avg_tds": 240},
    "Kanpur": {"water_hardness_ppm": 320, "aqi_dust_index": 160, "avg_tds": 410},
    "Patna": {"water_hardness_ppm": 270, "aqi_dust_index": 150, "avg_tds": 360},
    "Indore": {"water_hardness_ppm": 210, "aqi_dust_index": 85, "avg_tds": 270},
    "Bhopal": {"water_hardness_ppm": 190, "aqi_dust_index": 80, "avg_tds": 250},
    "Ludhiana": {"water_hardness_ppm": 260, "aqi_dust_index": 135, "avg_tds": 335},
    "Agra": {"water_hardness_ppm": 340, "aqi_dust_index": 155, "avg_tds": 430},
    "Vadodara": {"water_hardness_ppm": 230, "aqi_dust_index": 95, "avg_tds": 290},
    "Kochi": {"water_hardness_ppm": 40, "aqi_dust_index": 50, "avg_tds": 60},
    "Coimbatore": {"water_hardness_ppm": 90, "aqi_dust_index": 55, "avg_tds": 120}
}

# Ensure data directory exists
os.makedirs("backend/data", exist_ok=True)

# Save cities data to JSON
with open("backend/data/indian_cities_env.json", "w") as f:
    json.dump(cities_data, f, indent=4)

print("Saved indian_cities_env.json")

# 2. Generate 500 rows of synthetic appliance usage data
appliance_types = ["RO", "Geyser", "AC"]
records = []

for i in range(500):
    appliance_id = f"APP_{i+1:03d}"
    appliance_type = random.choice(appliance_types)
    city = random.choice(list(cities_data.keys()))
    
    # Base environmental parameters from city with some noise
    city_env = cities_data[city]
    water_hardness = max(10, int(city_env["water_hardness_ppm"] + np.random.normal(0, 20)))
    water_tds = max(10, int(city_env["avg_tds"] + np.random.normal(0, 30)))
    dust_index = max(5, int(city_env["aqi_dust_index"] + np.random.normal(0, 15)))
    
    # Age of appliance (in months)
    age_months = round(random.uniform(1, 60), 1)
    
    # Usage hours / cycles (correlated with age, but with user variation)
    if appliance_type == "RO":
        # RO runs in cycles, e.g. 2-5 cycles per day
        # Assume 1 cycle takes roughly 0.5 hours of active pump time, 60-150 cycles per month
        avg_monthly_cycles = random.uniform(80, 160)
        usage_hours = round(age_months * avg_monthly_cycles, 1)
    elif appliance_type == "Geyser":
        # Geyser runs 1-2 hours per day, mainly in winter, so average 20-50 hours/month
        avg_monthly_hours = random.uniform(15, 45)
        usage_hours = round(age_months * avg_monthly_hours, 1)
    else: # AC
        # AC runs heavily in summer, average 100-250 hours/month depending on usage
        avg_monthly_hours = random.uniform(80, 220)
        usage_hours = round(age_months * avg_monthly_hours, 1)
        
    # Days since last serviced (cannot exceed appliance age in days)
    max_service_days = min(365, int(age_months * 30))
    last_serviced_days = random.randint(0, max_service_days)
    
    # Define a realistic formula for wear percentage
    # Start with base wear from age and usage
    if appliance_type == "RO":
        # RO wear factors: usage_hours (filter wear), water_tds, water_hardness, last_serviced_days
        # Max filter lifespan is around 4000 hours under ideal conditions.
        # Hard water and TDS accelerate wear.
        base_wear = (usage_hours / 4000) * 50
        env_multiplier = 1.0 + (water_tds / 300.0) * 0.3 + (water_hardness / 200.0) * 0.2
        service_factor = (last_serviced_days / 180.0) * 15 # wear increases if service delayed
        wear = base_wear * env_multiplier + service_factor
        
    elif appliance_type == "Geyser":
        # Geyser wear factors: age, usage, water_hardness (scaling on heating element), last_serviced_days
        # Lifespan ~8000 hours. Scaling accelerates element wear.
        base_wear = (usage_hours / 8000) * 40 + (age_months / 60) * 20
        env_multiplier = 1.0 + (water_hardness / 200.0) * 0.4
        service_factor = (last_serviced_days / 365.0) * 10
        wear = base_wear * env_multiplier + service_factor
        
    else: # AC
        # AC wear factors: usage_hours, dust_index (clogs filter/coils), age, last_serviced_days
        # Lifespan ~10000 hours. Dust accelerates wear on filter/compressor.
        base_wear = (usage_hours / 10000) * 45 + (age_months / 60) * 15
        env_multiplier = 1.0 + (dust_index / 100.0) * 0.5
        service_factor = (last_serviced_days / 365.0) * 15
        wear = base_wear * env_multiplier + service_factor
        
    # Add a bit of random noise to simulate individual appliance variance
    wear += np.random.normal(0, 3)
    wear_pct = np.clip(wear, 0.0, 100.0)
    wear_pct = round(float(wear_pct), 2)
    
    records.append({
        "appliance_id": appliance_id,
        "appliance_type": appliance_type,
        "city": city,
        "age_months": age_months,
        "usage_hours": usage_hours,
        "last_serviced_days": last_serviced_days,
        "water_tds": water_tds,
        "water_hardness_ppm": water_hardness,
        "dust_index": dust_index,
        "wear_pct": wear_pct
    })

df = pd.DataFrame(records)
df.to_csv("backend/data/appliance_usage.csv", index=False)
print(f"Saved appliance_usage.csv with {len(df)} rows")
