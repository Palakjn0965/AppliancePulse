import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

def train_model():
    print("=== Training Appliance Degradation Predictor ===")
    
    # 1. Load data
    data_path = "backend/data/appliance_usage.csv"
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset not found at {data_path}")
        
    df = pd.read_csv(data_path)
    print(f"Loaded dataset with {len(df)} records.")
    
    # 2. Separate features and target
    # Features requested in specifications:
    # usage hours, water TDS, hardness level, dust index, city, appliance age in months, days since last serviced
    # We also include appliance_type so the model knows which wear profile to apply.
    feature_cols = [
        "appliance_type", "city", "age_months", "usage_hours", 
        "last_serviced_days", "water_tds", "water_hardness_ppm", "dust_index"
    ]
    target_col = "wear_pct"
    
    X = df[feature_cols]
    y = df[target_col]
    
    # 3. Train/test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"Train set: {len(X_train)} rows, Test set: {len(X_test)} rows")
    
    # 4. Create preprocessing pipeline
    categorical_features = ["appliance_type", "city"]
    numeric_features = ["age_months", "usage_hours", "last_serviced_days", "water_tds", "water_hardness_ppm", "dust_index"]
    
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
            ("num", StandardScaler(), numeric_features)
        ]
    )
    
    # 5. Create final pipeline with Random Forest Regressor
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42))
        ]
    )
    
    # 6. Train the model
    print("Fitting Random Forest model...")
    pipeline.fit(X_train, y_train)
    
    # 7. Evaluate
    y_pred = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Evaluation Metrics on Test Set:")
    print(f"  Mean Absolute Error (MAE): {mae:.2f}% wear")
    print(f"  R-squared (R2) Score: {r2:.4f}")
    
    # 8. Save the model
    os.makedirs("backend/models", exist_ok=True)
    model_save_path = "backend/models/model.pkl"
    joblib.dump(pipeline, model_save_path)
    print(f"Model successfully saved to {model_save_path}")

if __name__ == "__main__":
    train_model()
