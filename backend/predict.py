import os
import joblib
import pandas as pd
import numpy as np

# Cache model in memory
_model = None

def get_model():
    global _model
    if _model is None:
        model_path = os.path.join(os.path.dirname(__file__), "models", "model.pkl")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Trained model not found at {model_path}. Please run train_model.py first.")
        _model = joblib.load(model_path)
    return _model

def predict_wear_and_failure(
    appliance_type: str,
    city: str,
    age_months: float,
    usage_hours: float,
    last_serviced_days: float,
    water_tds: float,
    water_hardness_ppm: float,
    dust_index: float
):
    """
    Loads the trained Random Forest model and predicts:
      1. wear_pct: predicted wear (0.0 to 100.0)
      2. days_to_failure: estimated days remaining before appliance failure
      3. confidence_score: score between 0.5 and 1.0 based on tree prediction variance
    """
    model = get_model()
    
    # Create input DataFrame
    input_data = pd.DataFrame([{
        "appliance_type": appliance_type,
        "city": city,
        "age_months": float(age_months),
        "usage_hours": float(usage_hours),
        "last_serviced_days": float(last_serviced_days),
        "water_tds": float(water_tds),
        "water_hardness_ppm": float(water_hardness_ppm),
        "dust_index": float(dust_index)
    }])
    
    # Predict wear percentage
    wear_pct = model.predict(input_data)[0]
    wear_pct = np.clip(wear_pct, 0.0, 100.0)
    wear_pct = round(float(wear_pct), 2)
    
    # Expected lifespans in days for MVP scaling
    lifespan_map = {
        "RO": 365,       # Filters need changing roughly yearly
        "Geyser": 1825,  # 5 years life
        "AC": 1095       # 3 years filter/coil maintenance cycle
    }
    expected_lifespan = lifespan_map.get(appliance_type, 365)
    
    # Calculate days to failure: linearly scale the remaining wear %
    remaining_wear_fraction = max(0.0, (100.0 - wear_pct) / 100.0)
    days_to_failure = int(remaining_wear_fraction * expected_lifespan)
    
    # Compute confidence score based on the standard deviation of decision trees' predictions
    # This shows how much the ensemble's estimators agree
    try:
        regressor = model.named_steps["regressor"]
        preprocessor = model.named_steps["preprocessor"]
        
        # Transform the single input sample
        transformed_input = preprocessor.transform(input_data)
        
        # Collect predictions from all individual estimators (trees)
        tree_preds = [tree.predict(transformed_input)[0] for tree in regressor.estimators_]
        std_dev = np.std(tree_preds)
        
        # Map standard deviation of predictions (range 0 to 50) to a confidence score (0.5 to 1.0)
        # Low standard deviation (agreement) -> close to 1.0 confidence
        # High standard deviation (disagreement) -> close to 0.5 confidence
        confidence_score = max(0.5, 1.0 - (std_dev / 40.0))
        confidence_score = round(float(confidence_score), 2)
    except Exception as e:
        # Fallback to general confidence score if internal tree diagnostics fail
        confidence_score = 0.85
        
    return {
        "wear_pct": wear_pct,
        "days_to_failure": days_to_failure,
        "confidence_score": confidence_score
    }

if __name__ == "__main__":
    # Test case to verify predict.py works when run directly
    print("Testing predict.py directly (will fail if model.pkl is not trained yet):")
    try:
        res = predict_wear_and_failure(
            appliance_type="RO",
            city="Delhi",
            age_months=24.0,
            usage_hours=2500.0,
            last_serviced_days=150,
            water_tds=450.0,
            water_hardness_ppm=350.0,
            dust_index=180.0
        )
        print(f"Prediction Result: {res}")
    except Exception as e:
        print(f"Error during test prediction: {e}")
