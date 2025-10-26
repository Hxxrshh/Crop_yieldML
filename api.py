"""
Crop Yield Prediction API - FastAPI Implementation
Provides REST endpoints for PMFBY integration and external systems
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="Crop Yield Prediction API",
    description="AI-powered crop yield prediction for PMFBY integration",
    version="1.0.0"
)

# Add CORS middleware for web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load trained model and preprocessors
print("Loading model and preprocessors...")
with open('models/best_tabular_model.pkl', 'rb') as f:
    model = pickle.load(f)

with open('preprocessed_data/scaler.pkl', 'rb') as f:
    scaler = pickle.load(f)

with open('preprocessed_data/label_encoders.pkl', 'rb') as f:
    label_encoders = pickle.load(f)

with open('preprocessed_data/feature_names.txt', 'r') as f:
    feature_names = [line.strip() for line in f.readlines()]

print("✅ Model loaded successfully!")

# Load feature importance for explanations
feature_importance_df = pd.read_csv('models/feature_importance.csv')
top_features = feature_importance_df.head(10)['Feature'].tolist()

# Pydantic models for request/response
class FarmInput(BaseModel):
    """Single farm input data"""
    crop: str = Field(..., description="Crop type: 'Rice' or 'Wheat'")
    crop_year: int = Field(..., ge=1997, le=2030, description="Crop year")
    season: str = Field(..., description="Season: Kharif, Rabi, Whole Year, Summer, Winter, Autumn")
    state: str = Field(..., description="Indian state name")
    area: float = Field(..., gt=0, description="Cultivation area in hectares")
    production: float = Field(..., ge=0, description="Production in tonnes")
    annual_rainfall: float = Field(..., gt=0, description="Annual rainfall in mm")
    fertilizer: float = Field(..., gt=0, description="Fertilizer used")
    pesticide: float = Field(..., gt=0, description="Pesticide used")
    
    class Config:
        schema_extra = {
            "example": {
                "crop": "Rice",
                "crop_year": 2024,
                "season": "Kharif",
                "state": "Punjab",
                "area": 100.0,
                "production": 300.0,
                "annual_rainfall": 1200.0,
                "fertilizer": 50000.0,
                "pesticide": 2000.0
            }
        }

class BatchInput(BaseModel):
    """Batch prediction input"""
    farms: List[FarmInput]

class PredictionResponse(BaseModel):
    """Prediction response"""
    predicted_yield: float = Field(..., description="Predicted yield in tonnes/hectare")
    confidence_score: float = Field(..., description="Model confidence (R² score)")
    key_factors: List[str] = Field(..., description="Top factors affecting prediction")
    prediction_range: Dict[str, float] = Field(..., description="Lower and upper bound estimates")
    interpretation: str = Field(..., description="Human-readable interpretation")

class BatchPredictionResponse(BaseModel):
    """Batch prediction response"""
    predictions: List[PredictionResponse]
    summary: Dict[str, Any]

class ModelInfo(BaseModel):
    """Model information"""
    model_name: str
    version: str
    accuracy: Dict[str, float]
    training_date: str
    features_used: int
    crops_supported: List[str]
    states_supported: List[str]

# Helper functions
def preprocess_input(farm_data: FarmInput) -> pd.DataFrame:
    """Preprocess single farm input to match training data format"""
    
    # Create base dataframe
    data = {
        'Crop': farm_data.crop,
        'Crop_Year': farm_data.crop_year,
        'Season': farm_data.season,
        'State': farm_data.state,
        'Area': farm_data.area,
        'Production': farm_data.production,
        'Annual_Rainfall': farm_data.annual_rainfall,
        'Fertilizer': farm_data.fertilizer,
        'Pesticide': farm_data.pesticide
    }
    
    df = pd.DataFrame([data])
    
    # Feature engineering (same as training)
    df['Fertilizer_per_Hectare'] = df['Fertilizer'] / (df['Area'] + 1e-6)
    df['Pesticide_per_Hectare'] = df['Pesticide'] / (df['Area'] + 1e-6)
    df['Production_Efficiency'] = df['Production'] / (df['Fertilizer'] + 1e-6)
    df['Rainfall_Fertilizer_Ratio'] = df['Annual_Rainfall'] / (df['Fertilizer_per_Hectare'] + 1e-6)
    df['Input_Cost_Index'] = df['Fertilizer_per_Hectare'] + df['Pesticide_per_Hectare']
    
    # Encode crop
    if farm_data.crop in label_encoders['Crop'].classes_:
        df['Crop_Encoded'] = label_encoders['Crop'].transform([farm_data.crop])[0]
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported crop: {farm_data.crop}")
    
    # Create result DataFrame with ALL feature columns (including exact names with spaces)
    result_df = pd.DataFrame(columns=feature_names)
    
    # Copy numerical features
    numerical_features = ['Area', 'Production', 'Annual_Rainfall', 'Fertilizer', 'Pesticide',
                         'Fertilizer_per_Hectare', 'Pesticide_per_Hectare', 
                         'Production_Efficiency', 'Rainfall_Fertilizer_Ratio', 'Input_Cost_Index',
                         'Crop_Year', 'Crop_Encoded']
    
    for feat in numerical_features:
        result_df[feat] = df[feat].values
    
    # One-hot encode season - match user input to exact feature name with spaces
    user_season = farm_data.season.strip()
    for col in feature_names:
        if col.startswith('Season_'):
            season_name = col.replace('Season_', '').strip()
            result_df[col] = 1 if user_season == season_name else 0
    
    # One-hot encode state - match user input to exact feature name
    user_state = farm_data.state.strip()
    for col in feature_names:
        if col.startswith('State_'):
            state_name = col.replace('State_', '').strip()
            result_df[col] = 1 if user_state == state_name else 0
    
    # Scale numerical features (but not encoded ones)
    scale_features = ['Area', 'Production', 'Annual_Rainfall', 'Fertilizer', 'Pesticide',
                      'Fertilizer_per_Hectare', 'Pesticide_per_Hectare', 
                      'Production_Efficiency', 'Rainfall_Fertilizer_Ratio', 'Input_Cost_Index',
                      'Crop_Year']
    
    result_df[scale_features] = scaler.transform(result_df[scale_features])
    
    return result_df

def get_prediction_explanation(input_df: pd.DataFrame, prediction: float) -> Dict[str, Any]:
    """Generate explanation for prediction"""
    
    # Get key factors (top features with high values)
    feature_values = input_df.iloc[0]
    important_features = []
    
    for feat in top_features[:5]:
        if feat in feature_values.index:
            important_features.append(feat)
    
    # Confidence score (model's R²)
    confidence = 0.9281
    
    # Prediction range (±1 standard error)
    std_error = 0.2405  # RMSE from training
    lower_bound = max(0, prediction - std_error)
    upper_bound = prediction + std_error
    
    # Interpretation
    if prediction < 1.0:
        interpretation = "Below average yield predicted. Consider reviewing farming practices."
    elif prediction < 2.0:
        interpretation = "Average yield predicted. Normal conditions expected."
    elif prediction < 3.0:
        interpretation = "Good yield predicted. Favorable conditions."
    else:
        interpretation = "Excellent yield predicted! Optimal conditions."
    
    return {
        'key_factors': important_features,
        'confidence': confidence,
        'prediction_range': {'lower': lower_bound, 'upper': upper_bound},
        'interpretation': interpretation
    }

# API Endpoints

@app.get("/", tags=["Health"])
async def root():
    """API health check"""
    return {
        "status": "online",
        "message": "Crop Yield Prediction API is running",
        "version": "1.0.0",
        "model": "Gradient Boosting Regressor",
        "accuracy": "92.81% R²"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": model is not None,
        "scaler_loaded": scaler is not None,
        "features_count": len(feature_names)
    }

@app.get("/model/info", response_model=ModelInfo, tags=["Model"])
async def get_model_info():
    """Get model information and capabilities"""
    
    # Get supported states from feature names
    states = [col.replace('State_', '') for col in feature_names if col.startswith('State_')]
    
    return {
        "model_name": "Gradient Boosting Regressor",
        "version": "1.0.0",
        "accuracy": {
            "r2_score": 0.9281,
            "mae": 0.1340,
            "rmse": 0.2405
        },
        "training_date": "2025-10-17",
        "features_used": len(feature_names),
        "crops_supported": ["Rice", "Wheat"],
        "states_supported": states
    }

@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_yield(farm: FarmInput):
    """
    Predict crop yield for a single farm
    
    Returns predicted yield with confidence score and key factors
    """
    try:
        # Preprocess input
        processed_data = preprocess_input(farm)
        
        # Make prediction
        prediction = model.predict(processed_data)[0]
        
        # Get explanation
        explanation = get_prediction_explanation(processed_data, prediction)
        
        return {
            "predicted_yield": round(float(prediction), 4),
            "confidence_score": explanation['confidence'],
            "key_factors": explanation['key_factors'],
            "prediction_range": {
                "lower": round(explanation['prediction_range']['lower'], 4),
                "upper": round(explanation['prediction_range']['upper'], 4)
            },
            "interpretation": explanation['interpretation']
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/predict/batch", response_model=BatchPredictionResponse, tags=["Prediction"])
async def predict_batch(batch: BatchInput):
    """
    Predict crop yield for multiple farms
    
    Useful for processing large datasets or district-level analysis
    """
    try:
        predictions = []
        yields = []
        
        for farm in batch.farms:
            # Preprocess and predict
            processed_data = preprocess_input(farm)
            prediction = model.predict(processed_data)[0]
            explanation = get_prediction_explanation(processed_data, prediction)
            
            pred_response = {
                "predicted_yield": round(float(prediction), 4),
                "confidence_score": explanation['confidence'],
                "key_factors": explanation['key_factors'],
                "prediction_range": {
                    "lower": round(explanation['prediction_range']['lower'], 4),
                    "upper": round(explanation['prediction_range']['upper'], 4)
                },
                "interpretation": explanation['interpretation']
            }
            
            predictions.append(pred_response)
            yields.append(prediction)
        
        # Summary statistics
        summary = {
            "total_farms": len(batch.farms),
            "average_predicted_yield": round(float(np.mean(yields)), 4),
            "min_predicted_yield": round(float(np.min(yields)), 4),
            "max_predicted_yield": round(float(np.max(yields)), 4),
            "std_predicted_yield": round(float(np.std(yields)), 4)
        }
        
        return {
            "predictions": predictions,
            "summary": summary
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/features/importance", tags=["Model"])
async def get_feature_importance():
    """Get top features affecting yield prediction"""
    return {
        "top_features": feature_importance_df.head(15).to_dict(orient='records'),
        "note": "Higher importance means greater impact on yield prediction"
    }

@app.get("/stats/crops", tags=["Statistics"])
async def get_crop_stats():
    """Get average yield statistics by crop"""
    return {
        "rice": {
            "average_yield": 2.22,
            "typical_range": [0.02, 8.78],
            "average_rainfall": 1668.58
        },
        "wheat": {
            "average_yield": 2.01,
            "typical_range": [0.0, 5.07],
            "average_rainfall": 1451.32
        }
    }

# Run the API
if __name__ == "__main__":
    print("="*70)
    print("🚀 Starting Crop Yield Prediction API")
    print("="*70)
    print("\n📍 API will be available at:")
    print("   - Local: http://localhost:8000")
    print("   - Docs: http://localhost:8000/docs")
    print("   - ReDoc: http://localhost:8000/redoc")
    print("\n" + "="*70)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)