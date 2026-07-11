import os
import json
import pandas as pd

def verify_setup():
    print("=== APPLIANCEPULSE PHASE 1 VERIFICATION ===")
    
    # 1. Verify files exist
    files_to_check = [
        "backend/requirements.txt",
        "backend/.env",
        "backend/api.py",
        "backend/predict.py",
        "backend/data/indian_cities_env.json",
        "backend/data/appliance_usage.csv",
        "backend/models/.gitkeep",
        "backend/routes/.gitkeep"
    ]
    
    all_exist = True
    for f in files_to_check:
        if os.path.exists(f):
            print(f"[OK] File exists: {f}")
        else:
            print(f"[FAIL] File missing: {f}")
            all_exist = False
            
    # 2. Check JSON data content
    json_path = "backend/data/indian_cities_env.json"
    if os.path.exists(json_path):
        with open(json_path, "r") as f:
            cities_data = json.load(f)
        num_cities = len(cities_data)
        if num_cities == 20:
            print(f"[OK] {json_path} has exactly {num_cities} cities.")
        else:
            print(f"[FAIL] {json_path} has {num_cities} cities (expected 20).")
            all_exist = False
            
    # 3. Check CSV data content
    csv_path = "backend/data/appliance_usage.csv"
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        num_rows = len(df)
        if num_rows == 500:
            print(f"[OK] {csv_path} has exactly {num_rows} rows.")
        else:
            print(f"[FAIL] {csv_path} has {num_rows} rows (expected 500).")
            all_exist = False
            
        expected_cols = [
            "appliance_id", "appliance_type", "city", "age_months", 
            "usage_hours", "last_serviced_days", "water_tds", 
            "water_hardness_ppm", "dust_index", "wear_pct"
        ]
        missing_cols = [col for col in expected_cols if col not in df.columns]
        if not missing_cols:
            print(f"[OK] CSV columns are correct: {list(df.columns)}")
        else:
            print(f"[FAIL] CSV is missing columns: {missing_cols}")
            all_exist = False
            
    # 4. Check environment key
    env_path = "backend/.env"
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            env_content = f.read()
        if "GROQ_API_KEY" in env_content:
            print(f"[OK] {env_path} contains GROQ_API_KEY placeholder.")
        else:
            print(f"[FAIL] {env_path} does not contain GROQ_API_KEY.")
            all_exist = False
            
    # 5. Check frontend folder
    if os.path.exists("frontend/package.json"):
        print("[OK] Frontend directory initialized with package.json.")
    else:
        print("[FAIL] Frontend package.json missing.")
        all_exist = False
        
    if all_exist:
        print("\n>>> ALL CHECKS PASSED SUCCESSFULLY! Phase 1 setup is solid. <<<")
    else:
        print("\n>>> VERIFICATION FAILED! Please check the failures above. <<<")

if __name__ == "__main__":
    verify_setup()
