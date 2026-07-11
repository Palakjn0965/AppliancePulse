import sys
import os
import datetime
from fastapi.testclient import TestClient

# Ensure UTF-8 output on Windows terminal
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Ensure backend directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api import app

client = TestClient(app)

def test_health():
    print("Testing GET /health...")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
    print("[PASS] GET /health works!")

def test_cities():
    print("\nTesting GET /cities...")
    response = client.get("/cities")
    assert response.status_code == 200
    cities = response.json()
    assert len(cities) == 20
    # Verify Delhi structure
    delhi = next((c for c in cities if c["city"] == "Delhi"), None)
    assert delhi is not None
    assert delhi["water_tds"] == 450
    assert delhi["water_hardness_ppm"] == 350
    assert delhi["hardness_rating"] == "VERY HARD"
    print(f"[PASS] GET /cities works! Found {len(cities)} cities. Delhi: {delhi}")

def test_appliances():
    print("\nTesting GET /appliances...")
    response = client.get("/appliances")
    assert response.status_code == 200
    appliances = response.json()
    assert len(appliances) == 3
    assert appliances[0]["id"] == "RO"
    assert appliances[1]["id"] == "Geyser"
    assert appliances[2]["id"] == "AC"
    print(f"[PASS] GET /appliances works! Found types: {[a['id'] for a in appliances]}")

def test_predict():
    print("\nTesting POST /predict...")
    
    # Calculate a valid service date (e.g. 6 months ago)
    six_months_ago = (datetime.date.today() - datetime.timedelta(days=180)).strftime("%Y-%m-%d")
    ten_months_ago = (datetime.date.today() - datetime.timedelta(days=300)).strftime("%Y-%m-%d")
    
    payload = {
        "city": "Delhi",
        "appliances": [
            {
                "type": "RO",
                "age_months": 36.0,
                "usage_hours": 4200.0,
                "last_serviced_date": ten_months_ago
            },
            {
                "type": "AC",
                "age_months": 12.0,
                "usage_hours": 800.0,
                "last_serviced_date": six_months_ago
            }
        ]
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    
    # Verify structure
    assert "alerts" in res_data
    assert "city_info" in res_data
    assert "total_cost_savings" in res_data
    
    # Check city info
    city_info = res_data["city_info"]
    assert city_info["city"] == "Delhi"
    assert city_info["water_tds"] == 450
    
    # Check alerts sorted order
    alerts = res_data["alerts"]
    assert len(alerts) == 2
    
    # Verify that the first alert is more critical (RO has 36 months, 4200 hours, 300 days service vs AC 12 months, 800 hours)
    print(f"RO Alert: {alerts[0]['appliance_name']} - Wear {alerts[0]['wear_pct']}% - Urgency: {alerts[0]['urgency_level']}")
    print(f"AC Alert: {alerts[1]['appliance_name']} - Wear {alerts[1]['wear_pct']}% - Urgency: {alerts[1]['urgency_level']}")
    print(f"Total Cost Savings: ₹{res_data['total_cost_savings']}")
    
    assert alerts[0]["wear_pct"] >= alerts[1]["wear_pct"]
    print("[PASS] POST /predict works! Response structures and sort orders are correct.")

if __name__ == "__main__":
    test_health()
    test_cities()
    test_appliances()
    test_predict()
    print("\n>>> ALL API UNIT TESTS PASSED SUCCESSFULLY! <<<")
