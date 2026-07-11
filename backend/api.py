import os
import json
import datetime
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Import logic modules
from alert_generator import generate_appliance_alert
from cost_calculator import calculate_appliance_costs

app = FastAPI(
    title="AppliancePulse API",
    description="Predictive maintenance backend for home appliances in India",
    version="1.0.0"
)

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load cities environment lookup table
CITIES_DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "indian_cities_env.json")
cities_lookup = {}
if os.path.exists(CITIES_DATA_PATH):
    try:
        with open(CITIES_DATA_PATH, "r") as f:
            cities_lookup = json.load(f)
    except Exception as e:
        print(f"Error loading cities lookup: {e}")

# Pydantic request models
class ApplianceInput(BaseModel):
    type: str = Field(..., description="Appliance type: RO, Geyser, or AC")
    age_months: float = Field(..., ge=0.0, description="Appliance age in months")
    usage_hours: float = Field(..., ge=0.0, description="Cumulative usage hours")
    last_serviced_date: datetime.date = Field(..., description="Date of last service (YYYY-MM-DD)")

class PredictionRequest(BaseModel):
    city: str = Field(..., description="City name (e.g. Delhi, Mumbai)")
    appliances: List[ApplianceInput] = Field(..., min_items=1, description="List of appliances to predict wear for")

# Pydantic response models
class AlertResponse(BaseModel):
    appliance_name: str
    wear_pct: float
    days_to_failure: int
    urgency_level: str
    message_en: str
    message_hi: str
    recommended_action_en: str
    recommended_action_hi: str
    confidence_score: float
    is_fallback: bool

class CityInfo(BaseModel):
    city: str
    water_tds: float
    water_hardness_ppm: float
    dust_index: float
    hardness_rating: str

class PredictionResponse(BaseModel):
    alerts: List[AlertResponse]
    city_info: CityInfo
    total_cost_savings: float

def get_hardness_rating(hardness_ppm: float) -> str:
    if hardness_ppm <= 60:
        return "SOFT"
    elif hardness_ppm <= 120:
        return "MODERATE"
    elif hardness_ppm <= 180:
        return "HARD"
    else:
        return "VERY HARD"

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/cities")
def get_cities():
    """
    Returns the supported Indian cities list with their environmental metrics.
    """
    response_data = []
    for city_name, data in cities_lookup.items():
        response_data.append({
            "city": city_name,
            "water_tds": data["avg_tds"],
            "water_hardness_ppm": data["water_hardness_ppm"],
            "dust_index": data["aqi_dust_index"],
            "hardness_rating": get_hardness_rating(data["water_hardness_ppm"])
        })
    return response_data

@app.get("/appliances")
def get_appliances():
    """
    Returns supported appliance types and descriptions.
    """
    return [
        {"id": "RO", "name": "RO Purifier", "description": "Reverse Osmosis water purification systems"},
        {"id": "Geyser", "name": "Electric Geyser", "description": "Electric water heating geysers"},
        {"id": "AC", "name": "Air Conditioner", "description": "Room air conditioning units"}
    ]

@app.post("/predict", response_model=PredictionResponse)
def predict_wear_and_generate_alerts(request: PredictionRequest):
    # 1. Look up city environmental metrics (case-insensitive check)
    city_key = next((c for c in cities_lookup if c.lower() == request.city.lower()), None)
    if not city_key:
        raise HTTPException(
            status_code=404,
            detail=f"City '{request.city}' is not in the supported lookup database."
        )
        
    city_env = cities_lookup[city_key]
    water_tds = float(city_env["avg_tds"])
    water_hardness = float(city_env["water_hardness_ppm"])
    dust_index = float(city_env["aqi_dust_index"])
    
    alerts = []
    total_savings = 0.0
    
    # 2. Iterate through each appliance input
    for app_input in request.appliances:
        # Validate appliance type
        if app_input.type not in ["RO", "Geyser", "AC"]:
            raise HTTPException(
                status_code=422,
                detail=f"Appliance type '{app_input.type}' is not supported. Must be RO, Geyser, or AC."
            )
            
        # Calculate days since last service relative to today
        # If last_serviced_date is in the future, default to 0
        today = datetime.date.today()
        days_since_service = max(0, (today - app_input.last_serviced_date).days)
        
        # Generate prediction and consequence-framed alert
        alert = generate_appliance_alert(
            appliance_type=app_input.type,
            city=city_key,
            age_months=app_input.age_months,
            usage_hours=app_input.usage_hours,
            last_serviced_days=days_since_service,
            water_tds=water_tds,
            water_hardness_ppm=water_hardness,
            dust_index=dust_index
        )
        
        # Calculate financial savings via the cost calculator
        costs = calculate_appliance_costs(app_input.type, alert["wear_pct"])
        total_savings += costs["money_saved_by_acting_now"]
        
        alerts.append(AlertResponse(
            appliance_name=app_input.type,
            wear_pct=alert["wear_pct"],
            days_to_failure=alert["days_to_failure"],
            urgency_level=alert["urgency_level"],
            message_en=alert["message_en"],
            message_hi=alert["message_hi"],
            recommended_action_en=alert["recommended_action_en"],
            recommended_action_hi=alert["recommended_action_hi"],
            confidence_score=alert["confidence_score"],
            is_fallback=alert.get("is_fallback", False)
        ))
        
    # 3. Sort alerts by urgency (CRITICAL -> WARNING -> MONITOR -> OK)
    urgency_order = {"CRITICAL": 0, "WARNING": 1, "MONITOR": 2, "OK": 3}
    alerts.sort(key=lambda a: urgency_order.get(a.urgency_level, 4))
    
    # 4. Construct final payload
    city_info = CityInfo(
        city=city_key,
        water_tds=water_tds,
        water_hardness_ppm=water_hardness,
        dust_index=dust_index,
        hardness_rating=get_hardness_rating(water_hardness)
    )
    
    return PredictionResponse(
        alerts=alerts,
        city_info=city_info,
        total_cost_savings=total_savings
    )
