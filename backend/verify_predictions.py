import sys
import os
# Ensure backend directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from predict import predict_wear_and_failure

def run_tests():
    print("=== APPLIANCEPULSE PHASE 2 PREDICTION VALIDATION ===")
    
    # Test Case 1: RO Purifier in Delhi (High TDS & Hardness) vs Kochi (Soft, Low TDS)
    print("\n--- Test Case 1: RO Purifier comparison ---")
    ro_delhi = predict_wear_and_failure(
        appliance_type="RO",
        city="Delhi",
        age_months=24.0,
        usage_hours=2500.0,
        last_serviced_days=180,
        water_tds=450.0,
        water_hardness_ppm=350.0,
        dust_index=180.0
    )
    ro_kochi = predict_wear_and_failure(
        appliance_type="RO",
        city="Kochi",
        age_months=24.0,
        usage_hours=2500.0,
        last_serviced_days=180,
        water_tds=60.0,
        water_hardness_ppm=40.0,
        dust_index=50.0
    )
    print(f"RO Delhi (High TDS/Hardness): {ro_delhi}")
    print(f"RO Kochi (Low TDS/Hardness) : {ro_kochi}")
    assert ro_delhi["wear_pct"] > ro_kochi["wear_pct"], "RO wear should be higher in Delhi due to water quality!"
    print("[PASS] RO wear is correctly higher in Delhi than Kochi for identical usage.")

    # Test Case 2: Geyser (affected by hardness/scale, not dust or TDS)
    print("\n--- Test Case 2: Geyser Hardness Sensitivity ---")
    geyser_hard = predict_wear_and_failure(
        appliance_type="Geyser",
        city="Chennai",
        age_months=36.0,
        usage_hours=1000.0,
        last_serviced_days=100,
        water_tds=520.0,
        water_hardness_ppm=400.0,  # very hard
        dust_index=85.0
    )
    geyser_soft = predict_wear_and_failure(
        appliance_type="Geyser",
        city="Mumbai",
        age_months=36.0,
        usage_hours=1000.0,
        last_serviced_days=100,
        water_tds=90.0,
        water_hardness_ppm=60.0,   # soft
        dust_index=75.0
    )
    print(f"Geyser Chennai (Hard water): {geyser_hard}")
    print(f"Geyser Mumbai  (Soft water): {geyser_soft}")
    assert geyser_hard["wear_pct"] > geyser_soft["wear_pct"], "Geyser wear should be higher in hard water!"
    print("[PASS] Geyser wear is correctly higher in hard water.")

    # Test Case 3: AC (affected by dust AQI, not water)
    print("\n--- Test Case 3: AC Dust Sensitivity ---")
    ac_dusty = predict_wear_and_failure(
        appliance_type="AC",
        city="Delhi",
        age_months=12.0,
        usage_hours=1500.0,
        last_serviced_days=90,
        water_tds=450.0,
        water_hardness_ppm=350.0,
        dust_index=180.0  # high dust/AQI
    )
    ac_clean = predict_wear_and_failure(
        appliance_type="AC",
        city="Bengaluru",
        age_months=12.0,
        usage_hours=1500.0,
        last_serviced_days=90,
        water_tds=280.0,
        water_hardness_ppm=220.0,
        dust_index=65.0   # low dust/AQI
    )
    print(f"AC Delhi (High Dust)     : {ac_dusty}")
    print(f"AC Bengaluru (Low Dust)  : {ac_clean}")
    assert ac_dusty["wear_pct"] > ac_clean["wear_pct"], "AC wear should be higher in dusty city!"
    print("[PASS] AC wear is correctly higher in dusty city.")

    # Test Case 4: AC in two cities with different water but same dust
    print("\n--- Test Case 4: AC Water Insensitivity ---")
    ac_hard_water = predict_wear_and_failure(
        appliance_type="AC",
        city="Chennai",
        age_months=12.0,
        usage_hours=1500.0,
        last_serviced_days=90,
        water_tds=520.0,
        water_hardness_ppm=400.0,  # very hard water
        dust_index=85.0
    )
    ac_soft_water = predict_wear_and_failure(
        appliance_type="AC",
        city="Mumbai",
        age_months=12.0,
        usage_hours=1500.0,
        last_serviced_days=90,
        water_tds=90.0,
        water_hardness_ppm=60.0,   # soft water
        dust_index=85.0            # SAME dust
    )
    print(f"AC Chennai (Hard Water, Same Dust): {ac_hard_water}")
    print(f"AC Mumbai  (Soft Water, Same Dust): {ac_soft_water}")
    # They should be very close, as water parameters shouldn't drive AC wear
    diff = abs(ac_hard_water["wear_pct"] - ac_soft_water["wear_pct"])
    print(f"Difference in AC wear due to water parameters: {diff:.2f}%")
    assert diff < 5.0, "AC wear should not be heavily influenced by water quality!"
    print("[PASS] AC wear correctly shows minimal sensitivity to water hardness/TDS.")

    print("\n>>> ALL TEST CASES PASSED SUCCESSFULLY! Model weights are physically sensible. <<<")

if __name__ == "__main__":
    run_tests()
