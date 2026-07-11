import sys
import os
# Ensure UTF-8 output on Windows terminal
if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Ensure backend directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from alert_generator import generate_appliance_alert

def test_delhi_ro_alert():
    print("=== TESTING APPLIANCEPULSE GENAI ALERT LAYER ===")
    
    # Target inputs: Delhi home + 3-year-old RO + high TDS
    print("\n--- Test Case: Delhi RO Purifier (High TDS, 3-years old) ---")
    appliance_type = "RO"
    city = "Delhi"
    age_months = 36.0
    # 3 years old, high usage cycles
    usage_hours = 4100.0
    last_serviced_days = 280
    water_tds = 480.0
    water_hardness_ppm = 370.0
    dust_index = 190.0
    
    alert = generate_appliance_alert(
        appliance_type=appliance_type,
        city=city,
        age_months=age_months,
        usage_hours=usage_hours,
        last_serviced_days=last_serviced_days,
        water_tds=water_tds,
        water_hardness_ppm=water_hardness_ppm,
        dust_index=dust_index
    )
    
    print("\n[RESULT JSON OUTPUT]:")
    import json
    print(json.dumps(alert, indent=4, ensure_ascii=False))
    
    # Assertions to verify the alert quality
    print("\n--- Verification Assertions ---")
    print(f"Urgency Level: {alert['urgency_level']}")
    print(f"Wear Percentage: {alert['wear_pct']}%")
    print(f"Days to Failure: {alert['days_to_failure']} days")
    print(f"Is Fallback Used: {alert.get('is_fallback', False)}")
    
    assert alert['urgency_level'] in ["WARNING", "CRITICAL"], "RO should be at least WARNING or CRITICAL under these inputs!"
    assert "TDS" in alert['message_en'] or "TDS" in alert['message_hi'], "Alert should mention TDS levels."
    print("[PASS] Alert contains correct context and consequence details.")
    
if __name__ == "__main__":
    test_delhi_ro_alert()
