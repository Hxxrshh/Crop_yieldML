# 🔌 API Documentation - Crop Yield Prediction System

## Table of Contents
1. [What is the API?](#what-is-the-api)
2. [Why Use the API?](#why-use-the-api)
3. [Use Cases](#use-cases)
4. [Getting Started](#getting-started)
5. [API Endpoints](#api-endpoints)
6. [Code Examples](#code-examples)
7. [Integration Examples](#integration-examples)
8. [Security & Authentication](#security--authentication)
9. [Deployment Options](#deployment-options)
10. [Monitoring & Analytics](#monitoring--analytics)

---

## 🎯 What is the API?

An **API (Application Programming Interface)** is a way for different software systems to communicate with each other. Think of it like a waiter in a restaurant:
- **You (the client)** place an order
- **The waiter (API)** takes it to the kitchen
- **The kitchen (ML model)** prepares the food
- **The waiter** brings back your order

### What Does This API Do?
This API provides **automated crop yield predictions** based on:
- Crop type (Rice, Wheat, etc.)
- Location (State)
- Season (Kharif, Rabi, Autumn, Summer, Winter, Whole Year)
- Farm inputs (Area, Rainfall, Fertilizer, Pesticide)
- Historical production data

**Model Performance:**
- ✅ **92.81% R² Score** - Highly accurate predictions
- ✅ **0.1340 MAE** - Average error of ~6-7%
- ✅ **Fast Response** - Predictions in milliseconds

---

## 💡 Why Use the API?

### Benefits:
✅ **Accessible from Anywhere** - Web apps, mobile apps, government systems  
✅ **Language-Independent** - Works with Python, JavaScript, Java, PHP, C#, etc.  
✅ **Scalable** - Multiple users can access simultaneously  
✅ **Easy Integration** - Connect with PMFBY, state portals, research tools  
✅ **No ML Knowledge Required** - Simple HTTP requests  
✅ **Real-time Predictions** - Instant results  
✅ **Batch Processing** - Predict for 1000+ farms at once  

### Who Should Use It?
- 🏛️ **Government Agencies** - PMFBY, State Agriculture Departments
- 🌾 **Farmers & FPOs** - Crop planning and insurance decisions
- 📱 **AgriTech Startups** - Build apps with yield predictions
- 🔬 **Research Institutions** - Agricultural studies and analysis
- 🏦 **Insurance Companies** - Risk assessment and premium calculation
- 📊 **Data Analysts** - Integrate predictions into dashboards

---

## 🌟 Use Cases

### **1. Government PMFBY System** 🏛️
**Scenario**: The Pradhan Mantri Fasal Bima Yojana system needs automated yield predictions

```python
# PMFBY system calls your API
import requests

# When a farmer applies for insurance
farmer_data = {
    "crop": "Rice",
    "state": "Punjab",
    "season": "Kharif",
    "crop_year": 2024,
    "area": 50000,
    "production": 110000,
    "annual_rainfall": 1200,
    "fertilizer": 45000,
    "pesticide": 3000
}

response = requests.post("http://your-api.com/predict", json=farmer_data)
predicted_yield = response.json()["predicted_yield"]

# Use prediction to calculate insurance premium
premium = calculate_premium(predicted_yield, farmer_data["area"])
```

### **2. State Agriculture Department Website** 🌾
**Scenario**: Maharashtra Agriculture Department wants to add yield prediction to their farmer portal

```javascript
// JavaScript code on their website
async function predictYield() {
    const farmData = {
        crop: document.getElementById('crop').value,
        state: "Maharashtra",
        season: document.getElementById('season').value,
        crop_year: 2024,
        area: parseFloat(document.getElementById('area').value),
        production: parseFloat(document.getElementById('production').value),
        annual_rainfall: parseFloat(document.getElementById('rainfall').value),
        fertilizer: parseFloat(document.getElementById('fertilizer').value),
        pesticide: parseFloat(document.getElementById('pesticide').value)
    };
    
    const response = await fetch('http://your-api.com/predict', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(farmData)
    });
    
    const result = await response.json();
    document.getElementById('result').innerText = 
        `Predicted Yield: ${result.predicted_yield} tonnes/hectare`;
}
```

### **3. Mobile App for Farmers** 📱
**Scenario**: An AgriTech startup builds a mobile app using your API

```python
# Their backend server calls your API
def get_yield_prediction(farm_details):
    api_url = "http://your-api.com/predict"
    response = requests.post(api_url, json=farm_details)
    return response.json()

# Mobile app shows prediction to farmer
prediction = get_yield_prediction(farm_data)
send_to_mobile_app(prediction)
```

### **4. Research Institutions** 🔬
**Scenario**: Agricultural researchers need predictions for 1000+ farms

```python
# Batch prediction for research
import pandas as pd

farms_df = pd.read_csv('research_farms.csv')
farms_data = farms_df.to_dict('records')

response = requests.post(
    "http://your-api.com/predict/batch",
    json={"farms": farms_data}
)

predictions = response.json()["predictions"]
# Analyze results for research paper
```

---

## 🚀 Getting Started

### **Step 1: Start the API Server**

```bash
# Open terminal in project directory
cd d:\sih2

# Install dependencies (if not already installed)
pip install fastapi uvicorn python-multipart

# Start the API server
uvicorn api:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### **Step 2: Access Interactive Documentation**

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs (Interactive testing interface)
- **ReDoc**: http://localhost:8000/redoc (Clean documentation)

### **Step 3: Test Your First Prediction**

#### **Option A: Using Browser (Swagger UI)**
1. Go to http://localhost:8000/docs
2. Click on `/predict` endpoint
3. Click "Try it out"
4. Enter sample data
5. Click "Execute"

#### **Option B: Using Python**
```python
import requests

farm_data = {
    "crop": "Rice",
    "state": "Punjab",
    "season": "Kharif",
    "crop_year": 2024,
    "area": 50000,
    "production": 110000,
    "annual_rainfall": 1200,
    "fertilizer": 45000,
    "pesticide": 3000
}

response = requests.post(
    "http://localhost:8000/predict",
    json=farm_data
)

print(response.json())
```

#### **Option C: Using cURL**
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "crop": "Rice",
    "state": "Punjab",
    "season": "Kharif",
    "crop_year": 2024,
    "area": 50000,
    "production": 110000,
    "annual_rainfall": 1200,
    "fertilizer": 45000,
    "pesticide": 3000
  }'
```

---

## 📡 API Endpoints

### Base URL
```
http://localhost:8000
```

### **1. Single Prediction** - `POST /predict`

**Purpose**: Predict yield for a single farm

**Request Body:**
```json
{
  "crop": "Rice",
  "state": "Punjab",
  "season": "Kharif",
  "crop_year": 2024,
  "area": 50000,
  "production": 110000,
  "annual_rainfall": 1200,
  "fertilizer": 45000,
  "pesticide": 3000
}
```

**Response:**
```json
{
  "predicted_yield": 2.15,
  "unit": "tonnes/hectare",
  "model_confidence": 0.93,
  "confidence_interval": {
    "lower": 1.95,
    "upper": 2.35
  },
  "key_factors": [
    "Production_Efficiency",
    "Rainfall_Fertilizer_Ratio",
    "Crop_Year"
  ],
  "input_summary": {
    "crop": "Rice",
    "state": "Punjab",
    "season": "Kharif",
    "area_hectares": 50000,
    "rainfall_mm": 1200
  }
}
```

**Python Example:**
```python
import requests

farm_data = {
    "crop": "Rice",
    "state": "Punjab",
    "season": "Kharif",
    "crop_year": 2024,
    "area": 50000,
    "production": 110000,
    "annual_rainfall": 1200,
    "fertilizer": 45000,
    "pesticide": 3000
}

response = requests.post("http://localhost:8000/predict", json=farm_data)
result = response.json()

print(f"Predicted Yield: {result['predicted_yield']:.2f} tonnes/hectare")
print(f"Confidence: {result['model_confidence']:.1%}")
print(f"Range: {result['confidence_interval']['lower']:.2f} - {result['confidence_interval']['upper']:.2f}")
```

---

### **2. Batch Prediction** - `POST /predict/batch`

**Purpose**: Predict yield for multiple farms at once (up to 1000)

**Request Body:**
```json
{
  "farms": [
    {
      "crop": "Rice",
      "state": "Punjab",
      "season": "Kharif",
      "crop_year": 2024,
      "area": 50000,
      "production": 110000,
      "annual_rainfall": 1200,
      "fertilizer": 45000,
      "pesticide": 3000
    },
    {
      "crop": "Wheat",
      "state": "Haryana",
      "season": "Rabi",
      "crop_year": 2024,
      "area": 40000,
      "production": 85000,
      "annual_rainfall": 600,
      "fertilizer": 40000,
      "pesticide": 2800
    }
  ]
}
```

**Response:**
```json
{
  "total_predictions": 2,
  "predictions": [
    {
      "farm_id": 0,
      "predicted_yield": 2.15,
      "confidence": 0.93,
      "crop": "Rice",
      "state": "Punjab"
    },
    {
      "farm_id": 1,
      "predicted_yield": 2.05,
      "confidence": 0.91,
      "crop": "Wheat",
      "state": "Haryana"
    }
  ],
  "summary": {
    "avg_predicted_yield": 2.10,
    "min_yield": 2.05,
    "max_yield": 2.15,
    "total_area_hectares": 90000
  }
}
```

**Python Example:**
```python
import requests
import pandas as pd

# Read farms from CSV
farms_df = pd.read_csv('farms.csv')
farms_list = farms_df.to_dict('records')

# Call batch API
response = requests.post(
    "http://localhost:8000/predict/batch",
    json={"farms": farms_list}
)

result = response.json()
print(f"Processed {result['total_predictions']} farms")
print(f"Average yield: {result['summary']['avg_predicted_yield']:.2f}")

# Save results
predictions_df = pd.DataFrame(result['predictions'])
predictions_df.to_csv('predictions_output.csv', index=False)
```

---

### **3. Model Information** - `GET /model/info`

**Purpose**: Get model details, performance metrics, and capabilities

**Request:** No parameters required

**Response:**
```json
{
  "model_type": "Gradient Boosting Regressor",
  "version": "1.0.0",
  "training_date": "2024-10-15",
  "performance": {
    "train_r2": 0.9654,
    "test_r2": 0.9281,
    "train_mae": 0.0923,
    "test_mae": 0.1340,
    "train_rmse": 0.1625,
    "test_rmse": 0.2405
  },
  "dataset_info": {
    "total_samples": 1742,
    "train_samples": 1219,
    "val_samples": 261,
    "test_samples": 262,
    "crops": ["Rice", "Wheat"],
    "states": 32,
    "years": "2003-2020"
  },
  "features": {
    "total_features": 48,
    "engineered_features": 5,
    "categorical_features": 35,
    "numerical_features": 13
  }
}
```

**Python Example:**
```python
response = requests.get("http://localhost:8000/model/info")
info = response.json()

print(f"Model: {info['model_type']}")
print(f"Test R² Score: {info['performance']['test_r2']:.2%}")
print(f"Average Error: {info['performance']['test_mae']:.4f} tonnes/hectare")
print(f"Training Samples: {info['dataset_info']['train_samples']:,}")
```

---

### **4. Feature Importance** - `GET /features/importance`

**Purpose**: Understand which factors affect yield predictions most

**Request:** Optional query parameter `top_n` (default: 10)

**Response:**
```json
{
  "top_features": [
    {
      "feature": "Production_Efficiency",
      "importance": 0.655,
      "description": "Ratio of production to area"
    },
    {
      "feature": "Rainfall_Fertilizer_Ratio",
      "importance": 0.104,
      "description": "Balance between rainfall and fertilizer usage"
    },
    {
      "feature": "Crop_Year",
      "importance": 0.042,
      "description": "Year of cultivation"
    }
  ],
  "total_features": 48
}
```

**Python Example:**
```python
# Get top 5 features
response = requests.get("http://localhost:8000/features/importance?top_n=5")
features = response.json()

print("Top 5 Most Important Features:")
for feat in features['top_features']:
    print(f"  {feat['feature']}: {feat['importance']:.1%}")
```

---

### **5. Feature List** - `GET /features/list`

**Purpose**: Get complete list of all features used by the model

**Response:**
```json
{
  "features": [
    "Crop_Year",
    "Area",
    "Production",
    "Annual_Rainfall",
    "Fertilizer",
    "Pesticide",
    "Production_Efficiency",
    "Rainfall_Fertilizer_Ratio",
    "Fertilizer_per_Hectare",
    "Pesticide_per_Hectare",
    "Input_Cost_Index",
    "Crop_Rice",
    "Crop_Wheat",
    "Season_Autumn     ",
    "Season_Kharif     ",
    // ... more features
  ],
  "total_features": 48,
  "feature_types": {
    "numerical": 13,
    "categorical": 35
  }
}
```

---

### **6. Health Check** - `GET /health`

**Purpose**: Check if API is running and model is loaded

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "scaler_loaded": true,
  "encoders_loaded": true,
  "timestamp": "2024-10-17T10:30:00Z"
}
```

**Python Example:**
```python
response = requests.get("http://localhost:8000/health")
health = response.json()

if health['status'] == 'healthy' and health['model_loaded']:
    print("✅ API is ready!")
else:
    print("❌ API has issues!")
```

---

### **7. Root Endpoint** - `GET /`

**Purpose**: API welcome message and version info

**Response:**
```json
{
  "message": "Crop Yield Prediction API",
  "version": "1.0.0",
  "docs_url": "/docs",
  "health_url": "/health"
}
```

---

### **8. OpenAPI Documentation** - `GET /docs`

**Purpose**: Interactive API documentation (Swagger UI)

Visit in browser: http://localhost:8000/docs

Features:
- 🎯 Visual interface to test all endpoints
- 📝 Try requests directly in browser
- 📋 Copy cURL commands
- 🔍 See request/response schemas

---

## 💻 Code Examples

### **Python - Complete Integration**

```python
import requests
import pandas as pd
from typing import Dict, List

class CropYieldAPI:
    """Client for Crop Yield Prediction API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def predict_single(self, farm_data: Dict) -> Dict:
        """Predict yield for single farm"""
        response = self.session.post(
            f"{self.base_url}/predict",
            json=farm_data
        )
        response.raise_for_status()
        return response.json()
    
    def predict_batch(self, farms: List[Dict]) -> Dict:
        """Predict yield for multiple farms"""
        response = self.session.post(
            f"{self.base_url}/predict/batch",
            json={"farms": farms}
        )
        response.raise_for_status()
        return response.json()
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        response = self.session.get(f"{self.base_url}/model/info")
        response.raise_for_status()
        return response.json()
    
    def get_feature_importance(self, top_n: int = 10) -> Dict:
        """Get feature importance"""
        response = self.session.get(
            f"{self.base_url}/features/importance",
            params={"top_n": top_n}
        )
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> bool:
        """Check if API is healthy"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            health = response.json()
            return health['status'] == 'healthy' and health['model_loaded']
        except:
            return False

# Usage Example
if __name__ == "__main__":
    # Initialize API client
    api = CropYieldAPI()
    
    # Check if API is healthy
    if not api.health_check():
        print("❌ API is not available!")
        exit(1)
    
    print("✅ API is healthy!")
    
    # Single prediction
    farm_data = {
        "crop": "Rice",
        "state": "Punjab",
        "season": "Kharif",
        "crop_year": 2024,
        "area": 50000,
        "production": 110000,
        "annual_rainfall": 1200,
        "fertilizer": 45000,
        "pesticide": 3000
    }
    
    result = api.predict_single(farm_data)
    print(f"\n📊 Single Prediction:")
    print(f"Predicted Yield: {result['predicted_yield']:.2f} tonnes/hectare")
    print(f"Confidence: {result['model_confidence']:.1%}")
    
    # Batch prediction from CSV
    farms_df = pd.read_csv('farms.csv')
    farms_list = farms_df.to_dict('records')
    
    batch_result = api.predict_batch(farms_list)
    print(f"\n📊 Batch Prediction:")
    print(f"Total Farms: {batch_result['total_predictions']}")
    print(f"Average Yield: {batch_result['summary']['avg_predicted_yield']:.2f}")
    
    # Save results
    predictions_df = pd.DataFrame(batch_result['predictions'])
    predictions_df.to_csv('predictions.csv', index=False)
    print("✅ Results saved to predictions.csv")
    
    # Get model info
    info = api.get_model_info()
    print(f"\n🤖 Model Information:")
    print(f"Model: {info['model_type']}")
    print(f"Test R² Score: {info['performance']['test_r2']:.2%}")
    print(f"Test MAE: {info['performance']['test_mae']:.4f}")
    
    # Get feature importance
    features = api.get_feature_importance(top_n=5)
    print(f"\n🔍 Top 5 Important Features:")
    for feat in features['top_features']:
        print(f"  {feat['feature']}: {feat['importance']:.1%}")
```

---

### **JavaScript/Node.js - Web Application**

```javascript
// api-client.js
const axios = require('axios');

class CropYieldAPI {
    constructor(baseURL = 'http://localhost:8000') {
        this.client = axios.create({
            baseURL: baseURL,
            headers: {
                'Content-Type': 'application/json'
            }
        });
    }

    async predictSingle(farmData) {
        try {
            const response = await this.client.post('/predict', farmData);
            return response.data;
        } catch (error) {
            console.error('Prediction error:', error.response?.data || error.message);
            throw error;
        }
    }

    async predictBatch(farms) {
        try {
            const response = await this.client.post('/predict/batch', { farms });
            return response.data;
        } catch (error) {
            console.error('Batch prediction error:', error.response?.data || error.message);
            throw error;
        }
    }

    async getModelInfo() {
        const response = await this.client.get('/model/info');
        return response.data;
    }

    async getFeatureImportance(topN = 10) {
        const response = await this.client.get('/features/importance', {
            params: { top_n: topN }
        });
        return response.data;
    }

    async healthCheck() {
        try {
            const response = await this.client.get('/health');
            return response.data.status === 'healthy' && response.data.model_loaded;
        } catch {
            return false;
        }
    }
}

// Usage Example
(async () => {
    const api = new CropYieldAPI();

    // Check health
    const isHealthy = await api.healthCheck();
    if (!isHealthy) {
        console.log('❌ API is not available!');
        return;
    }
    console.log('✅ API is healthy!');

    // Make prediction
    const farmData = {
        crop: 'Rice',
        state: 'Punjab',
        season: 'Kharif',
        crop_year: 2024,
        area: 50000,
        production: 110000,
        annual_rainfall: 1200,
        fertilizer: 45000,
        pesticide: 3000
    };

    const result = await api.predictSingle(farmData);
    console.log(`\n📊 Prediction Results:`);
    console.log(`Predicted Yield: ${result.predicted_yield.toFixed(2)} tonnes/hectare`);
    console.log(`Confidence: ${(result.model_confidence * 100).toFixed(1)}%`);
})();

module.exports = CropYieldAPI;
```

---

### **cURL - Command Line**

```bash
# Single Prediction
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "crop": "Rice",
    "state": "Punjab",
    "season": "Kharif",
    "crop_year": 2024,
    "area": 50000,
    "production": 110000,
    "annual_rainfall": 1200,
    "fertilizer": 45000,
    "pesticide": 3000
  }'

# Batch Prediction
curl -X POST "http://localhost:8000/predict/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "farms": [
      {
        "crop": "Rice",
        "state": "Punjab",
        "season": "Kharif",
        "crop_year": 2024,
        "area": 50000,
        "production": 110000,
        "annual_rainfall": 1200,
        "fertilizer": 45000,
        "pesticide": 3000
      }
    ]
  }'

# Model Info
curl -X GET "http://localhost:8000/model/info"

# Feature Importance
curl -X GET "http://localhost:8000/features/importance?top_n=5"

# Health Check
curl -X GET "http://localhost:8000/health"
```

---

## 🌐 Real-World Integration Examples

### **1. Excel/Google Sheets Integration**

```python
import pandas as pd
import requests

# Read farm data from Excel
df = pd.read_excel('farms.xlsx')

# Prepare data for API
farms_data = []
for _, row in df.iterrows():
    farm = {
        "crop": row['Crop'],
        "state": row['State'],
        "season": row['Season'],
        "crop_year": int(row['Year']),
        "area": float(row['Area']),
        "production": float(row['Production']),
        "annual_rainfall": float(row['Rainfall']),
        "fertilizer": float(row['Fertilizer']),
        "pesticide": float(row['Pesticide'])
    }
    farms_data.append(farm)

# Get predictions from API
response = requests.post(
    "http://localhost:8000/predict/batch",
    json={"farms": farms_data}
)

results = response.json()

# Add predictions to DataFrame
predictions = [p['predicted_yield'] for p in results['predictions']]
confidences = [p['confidence'] for p in results['predictions']]

df['Predicted_Yield'] = predictions
df['Confidence'] = confidences

# Save results
df.to_excel('farms_with_predictions.xlsx', index=False)
print(f"✅ Processed {len(predictions)} farms")
```

---

### **2. WordPress Website Integration**

```php
<?php
/**
 * Crop Yield Prediction for WordPress
 */

function get_yield_prediction($farm_data) {
    $api_url = 'http://your-api-url.com/predict';
    
    $options = array(
        'http' => array(
            'method'  => 'POST',
            'header'  => 'Content-Type: application/json',
            'content' => json_encode($farm_data),
            'timeout' => 30
        )
    );
    
    $context  = stream_context_create($options);
    $result = file_get_contents($api_url, false, $context);
    
    if ($result === FALSE) {
        return array('error' => 'Failed to connect to API');
    }
    
    return json_decode($result, true);
}

// WordPress Shortcode
function yield_prediction_form() {
    ob_start();
    ?>
    <form id="yield-form">
        <select name="crop">
            <option value="Rice">Rice</option>
            <option value="Wheat">Wheat</option>
        </select>
        <select name="state">
            <option value="Punjab">Punjab</option>
            <option value="Haryana">Haryana</option>
            <!-- Add more states -->
        </select>
        <input type="number" name="area" placeholder="Area (hectares)" required>
        <input type="number" name="rainfall" placeholder="Rainfall (mm)" required>
        <button type="submit">Predict Yield</button>
    </form>
    <div id="result"></div>
    
    <script>
    document.getElementById('yield-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        
        const response = await fetch('<?php echo admin_url('admin-ajax.php'); ?>', {
            method: 'POST',
            headers: {'Content-Type': 'application/x-www-form-urlencoded'},
            body: new URLSearchParams({
                action: 'get_yield_prediction',
                ...data
            })
        });
        
        const result = await response.json();
        document.getElementById('result').innerHTML = 
            `<h3>Predicted Yield: ${result.predicted_yield} tonnes/hectare</h3>`;
    });
    </script>
    <?php
    return ob_get_clean();
}
add_shortcode('yield_prediction', 'yield_prediction_form');

// AJAX Handler
add_action('wp_ajax_get_yield_prediction', 'handle_yield_prediction');
add_action('wp_ajax_nopriv_get_yield_prediction', 'handle_yield_prediction');

function handle_yield_prediction() {
    $farm_data = array(
        'crop' => sanitize_text_field($_POST['crop']),
        'state' => sanitize_text_field($_POST['state']),
        'season' => 'Kharif',
        'crop_year' => 2024,
        'area' => floatval($_POST['area']),
        'production' => floatval($_POST['area']) * 2.2, // Estimate
        'annual_rainfall' => floatval($_POST['rainfall']),
        'fertilizer' => 45000,
        'pesticide' => 3000
    );
    
    $result = get_yield_prediction($farm_data);
    wp_send_json($result);
}
?>
```

---

### **3. React Web Application**

```jsx
// CropYieldPredictor.jsx
import React, { useState } from 'react';
import axios from 'axios';

const CropYieldPredictor = () => {
    const [formData, setFormData] = useState({
        crop: 'Rice',
        state: 'Punjab',
        season: 'Kharif',
        crop_year: 2024,
        area: '',
        production: '',
        annual_rainfall: '',
        fertilizer: '',
        pesticide: ''
    });
    
    const [prediction, setPrediction] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);

        try {
            const response = await axios.post(
                'http://localhost:8000/predict',
                {
                    ...formData,
                    area: parseFloat(formData.area),
                    production: parseFloat(formData.production),
                    annual_rainfall: parseFloat(formData.annual_rainfall),
                    fertilizer: parseFloat(formData.fertilizer),
                    pesticide: parseFloat(formData.pesticide)
                }
            );

            setPrediction(response.data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to get prediction');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="crop-yield-predictor">
            <h2>🌾 Crop Yield Prediction</h2>
            
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label>Crop:</label>
                    <select 
                        value={formData.crop}
                        onChange={(e) => setFormData({...formData, crop: e.target.value})}
                    >
                        <option value="Rice">Rice</option>
                        <option value="Wheat">Wheat</option>
                    </select>
                </div>

                <div className="form-group">
                    <label>State:</label>
                    <select 
                        value={formData.state}
                        onChange={(e) => setFormData({...formData, state: e.target.value})}
                    >
                        <option value="Punjab">Punjab</option>
                        <option value="Haryana">Haryana</option>
                        <option value="Uttar Pradesh">Uttar Pradesh</option>
                        {/* Add more states */}
                    </select>
                </div>

                <div className="form-group">
                    <label>Area (hectares):</label>
                    <input
                        type="number"
                        value={formData.area}
                        onChange={(e) => setFormData({...formData, area: e.target.value})}
                        required
                    />
                </div>

                {/* Add more input fields */}

                <button type="submit" disabled={loading}>
                    {loading ? 'Predicting...' : 'Predict Yield'}
                </button>
            </form>

            {error && (
                <div className="error">❌ {error}</div>
            )}

            {prediction && (
                <div className="prediction-result">
                    <h3>📊 Prediction Results</h3>
                    <div className="result-card">
                        <p className="yield">
                            <strong>Predicted Yield:</strong> 
                            {prediction.predicted_yield.toFixed(2)} tonnes/hectare
                        </p>
                        <p className="confidence">
                            <strong>Confidence:</strong> 
                            {(prediction.model_confidence * 100).toFixed(1)}%
                        </p>
                        <p className="range">
                            <strong>Range:</strong> 
                            {prediction.confidence_interval.lower.toFixed(2)} - 
                            {prediction.confidence_interval.upper.toFixed(2)}
                        </p>
                    </div>
                </div>
            )}
        </div>
    );
};

export default CropYieldPredictor;
```

---

### **4. Mobile App (React Native)**

```javascript
// YieldPredictionService.js
import axios from 'axios';

const API_BASE_URL = 'http://your-api-url.com'; // Change for production

class YieldPredictionService {
    static async predictYield(farmData) {
        try {
            const response = await axios.post(
                `${API_BASE_URL}/predict`,
                farmData,
                {
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    timeout: 30000 // 30 seconds
                }
            );
            return { success: true, data: response.data };
        } catch (error) {
            return {
                success: false,
                error: error.response?.data?.detail || 'Network error'
            };
        }
    }

    static async getModelInfo() {
        try {
            const response = await axios.get(`${API_BASE_URL}/model/info`);
            return { success: true, data: response.data };
        } catch (error) {
            return { success: false, error: 'Failed to fetch model info' };
        }
    }
}

export default YieldPredictionService;

// YieldPredictionScreen.js (React Native Component)
import React, { useState } from 'react';
import { View, Text, TextInput, Button, StyleSheet, ActivityIndicator } from 'react-native';
import YieldPredictionService from './YieldPredictionService';

const YieldPredictionScreen = () => {
    const [farmData, setFarmData] = useState({
        crop: 'Rice',
        state: 'Punjab',
        area: '',
        rainfall: '',
    });
    const [prediction, setPrediction] = useState(null);
    const [loading, setLoading] = useState(false);

    const handlePredict = async () => {
        setLoading(true);
        const result = await YieldPredictionService.predictYield({
            ...farmData,
            season: 'Kharif',
            crop_year: 2024,
            production: parseFloat(farmData.area) * 2.2,
            area: parseFloat(farmData.area),
            annual_rainfall: parseFloat(farmData.rainfall),
            fertilizer: 45000,
            pesticide: 3000
        });

        setLoading(false);

        if (result.success) {
            setPrediction(result.data);
        } else {
            alert(result.error);
        }
    };

    return (
        <View style={styles.container}>
            <Text style={styles.title}>🌾 Crop Yield Prediction</Text>
            
            <TextInput
                style={styles.input}
                placeholder="Area (hectares)"
                value={farmData.area}
                onChangeText={(text) => setFarmData({...farmData, area: text})}
                keyboardType="numeric"
            />
            
            <TextInput
                style={styles.input}
                placeholder="Annual Rainfall (mm)"
                value={farmData.rainfall}
                onChangeText={(text) => setFarmData({...farmData, rainfall: text})}
                keyboardType="numeric"
            />

            {loading ? (
                <ActivityIndicator size="large" color="#2E7D32" />
            ) : (
                <Button title="Predict Yield" onPress={handlePredict} color="#2E7D32" />
            )}

            {prediction && (
                <View style={styles.resultCard}>
                    <Text style={styles.resultTitle}>📊 Prediction Results</Text>
                    <Text style={styles.resultText}>
                        Predicted Yield: {prediction.predicted_yield.toFixed(2)} tonnes/hectare
                    </Text>
                    <Text style={styles.resultText}>
                        Confidence: {(prediction.model_confidence * 100).toFixed(1)}%
                    </Text>
                </View>
            )}
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        padding: 20,
        backgroundColor: '#f5f5f5'
    },
    title: {
        fontSize: 24,
        fontWeight: 'bold',
        marginBottom: 20,
        textAlign: 'center'
    },
    input: {
        backgroundColor: 'white',
        padding: 15,
        marginBottom: 15,
        borderRadius: 8,
        borderWidth: 1,
        borderColor: '#ddd'
    },
    resultCard: {
        marginTop: 20,
        padding: 20,
        backgroundColor: 'white',
        borderRadius: 10,
        elevation: 3
    },
    resultTitle: {
        fontSize: 18,
        fontWeight: 'bold',
        marginBottom: 10
    },
    resultText: {
        fontSize: 16,
        marginBottom: 5
    }
});

export default YieldPredictionScreen;
```

---

## 🔐 Security & Authentication

### **Adding API Key Authentication**

Update your `api.py` to add API key security:

```python
from fastapi import Header, HTTPException
from typing import Optional

# Define your API keys (in production, store in environment variables)
VALID_API_KEYS = {
    "demo-key-12345": "Demo User",
    "pmfby-key-67890": "PMFBY System",
    "state-agri-key-11111": "State Agriculture Dept"
}

async def verify_api_key(api_key: Optional[str] = Header(None)):
    """Verify API key from header"""
    if api_key is None:
        raise HTTPException(
            status_code=401,
            detail="API key is missing. Include 'api-key' in headers."
        )
    
    if api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key"
        )
    
    return VALID_API_KEYS[api_key]

# Add dependency to endpoints
@app.post("/predict")
async def predict_yield(
    farm_data: FarmData,
    user: str = Depends(verify_api_key)
):
    # ... prediction code
    pass
```

**Using API with Authentication:**

```python
import requests

headers = {
    "api-key": "demo-key-12345"
}

response = requests.post(
    "http://localhost:8000/predict",
    json=farm_data,
    headers=headers
)
```

### **Rate Limiting**

Install and configure rate limiting:

```bash
pip install slowapi
```

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/predict")
@limiter.limit("100/hour")  # 100 requests per hour
async def predict_yield(request: Request, farm_data: FarmData):
    # ... prediction code
    pass
```

### **CORS Configuration**

For production, restrict CORS to specific domains:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://agriculture.gov.in",
        "https://pmfby.gov.in",
        "https://your-approved-domain.com"
    ],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)
```

---

## 🚀 Deployment Options

### **1. Local Deployment (Development)**

**Current Setup:**
```bash
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```
- ✅ Good for: Testing and development
- ❌ Not accessible: Outside your computer
- 💰 Cost: Free

---

### **2. Heroku Deployment (Easy)**

**Step 1: Prepare files**

Create `Procfile`:
```
web: uvicorn api:app --host 0.0.0.0 --port $PORT
```

Create `runtime.txt`:
```
python-3.10.12
```

Update `requirements.txt`:
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pandas==2.1.3
numpy==1.26.2
scikit-learn==1.3.2
python-multipart==0.0.6
```

**Step 2: Deploy**
```bash
# Install Heroku CLI
# Sign up at heroku.com

# Login
heroku login

# Create app
heroku create crop-yield-api

# Push code
git add .
git commit -m "Deploy to Heroku"
git push heroku main

# Your API is now at:
# https://crop-yield-api.herokuapp.com
```

- ✅ Good for: Quick deployment, automatic scaling
- ❌ Limitations: May sleep if inactive (free tier)
- 💰 Cost: $7/month (Hobby tier), Free tier available

---

### **3. AWS Deployment (Scalable)**

**Option A: AWS Lambda (Serverless)**

Install Mangum:
```bash
pip install mangum
```

Update `api.py`:
```python
from mangum import Mangum

# ... your existing code ...

handler = Mangum(app)
```

Deploy using AWS SAM or Serverless Framework

- ✅ Good for: Auto-scaling, pay-per-use
- ❌ Complexity: Requires AWS knowledge
- 💰 Cost: ~$0-50/month (depends on usage)

**Option B: AWS EC2 (Traditional Server)**

```bash
# SSH into EC2 instance
ssh -i key.pem ubuntu@your-ec2-ip

# Install dependencies
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt

# Run with Gunicorn
pip3 install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker api:app --bind 0.0.0.0:8000

# Configure Nginx as reverse proxy
sudo apt install nginx
# Edit /etc/nginx/sites-available/default
```

- ✅ Good for: Full control, government deployments
- ❌ Complexity: Server management required
- 💰 Cost: ~$10-50/month

---

### **4. DigitalOcean Deployment (Cost-Effective)**

```bash
# Create droplet (Ubuntu)
# SSH into droplet

# Install dependencies
sudo apt update
sudo apt install python3-pip python3-venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install Supervisor (process manager)
sudo apt install supervisor

# Create config: /etc/supervisor/conf.d/crop-api.conf
[program:crop-api]
command=/root/venv/bin/uvicorn api:app --host 0.0.0.0 --port 8000
directory=/root/sih2
autostart=true
autorestart=true

# Start service
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start crop-api
```

- ✅ Good for: Simple deployment, predictable pricing
- ❌ Limitations: Manual scaling
- 💰 Cost: $6-12/month

---

### **5. Docker Deployment (Portable)**

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./models:/app/models
    environment:
      - MODEL_PATH=/app/models
    restart: always
```

**Deploy:**
```bash
# Build and run
docker-compose up -d

# Your API is now running!
```

Deploy to any cloud:
- AWS ECS
- Google Cloud Run
- Azure Container Instances

- ✅ Good for: Consistency, portability
- ❌ Complexity: Docker knowledge required
- 💰 Cost: Varies by platform

---

## 📊 Monitoring & Analytics

### **1. Request Logging**

Add logging to `api.py`:

```python
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_requests.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = datetime.now()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    logger.info(f"Client: {request.client.host}")
    
    response = await call_next(request)
    
    # Log response time
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"Response: {response.status_code} - Duration: {duration:.3f}s")
    
    return response
```

### **2. Usage Analytics Dashboard**

Create `analytics.py`:

```python
import pandas as pd
import plotly.express as px
from collections import Counter

def load_api_logs():
    """Load and parse API logs"""
    logs = []
    with open('api_requests.log', 'r') as f:
        for line in f:
            # Parse log line
            if 'Request:' in line:
                # Extract data
                logs.append(parse_log_line(line))
    return pd.DataFrame(logs)

def generate_analytics():
    df = load_api_logs()
    
    # Total requests
    total_requests = len(df)
    
    # Requests by endpoint
    endpoint_counts = df['endpoint'].value_counts()
    
    # Requests over time
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    daily_requests = df.groupby('date').size()
    
    # Average response time
    avg_response_time = df['duration'].mean()
    
    return {
        'total_requests': total_requests,
        'endpoint_counts': endpoint_counts.to_dict(),
        'daily_requests': daily_requests.to_dict(),
        'avg_response_time': avg_response_time
    }
```

### **3. Performance Monitoring**

Install monitoring tools:

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

# Add Prometheus metrics
Instrumentator().instrument(app).expose(app)

# Metrics available at /metrics endpoint
```

### **4. Error Tracking**

Integrate Sentry for error tracking:

```bash
pip install sentry-sdk[fastapi]
```

```python
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0
)
```

---

## 💰 Monetization Strategies

### **1. Freemium Model**

```
Free Tier:
- 100 predictions/month
- Basic features
- Community support

Basic Plan ($49/month):
- 1,000 predictions/month
- Email support
- API documentation

Pro Plan ($199/month):
- 10,000 predictions/month
- Priority support
- Custom features
- SLA guarantee

Enterprise:
- Unlimited predictions
- Dedicated support
- On-premise deployment
- Custom SLA
- Price: Contact sales
```

### **2. Pay-Per-Use**

```
Pricing:
- ₹1 per prediction
- ₹0.50 per prediction (>1,000/month)
- ₹0.25 per prediction (>10,000/month)

Example:
- 5,000 predictions = ₹3,750
- 15,000 predictions = ₹6,250
```

### **3. Government Licensing**

```
State License: ₹5,00,000/year
- Unlimited predictions
- On-premise deployment
- Training & support
- Custom integrations

Central Government: ₹50,00,000/year
- All features
- Multi-state deployment
- Dedicated team
```

---

## 📞 Support & Resources

### **Interactive API Documentation**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### **Source Code**
- GitHub: https://github.com/your-repo/crop-yield-api
- Issues: https://github.com/your-repo/crop-yield-api/issues

### **Contact**
- Email: support@crop-yield-api.com
- Website: https://crop-yield-api.com
- Documentation: https://docs.crop-yield-api.com

### **Community**
- Discord: https://discord.gg/crop-yield
- Forum: https://forum.crop-yield-api.com

---

## 📝 Changelog

### Version 1.0.0 (October 2024)
- ✅ Initial release
- ✅ Single and batch prediction endpoints
- ✅ Model information and feature importance
- ✅ 92.81% R² score accuracy
- ✅ Support for Rice and Wheat crops
- ✅ 32 states coverage

---

## 📄 License

This API is proprietary software. Contact us for licensing options.

---

## ⚠️ Disclaimer

This API provides crop yield predictions based on machine learning models trained on historical data. Predictions should be used as guidance only and not as the sole basis for critical decisions. Actual yields may vary due to weather conditions, pests, diseases, and other factors not captured in the model.

---

**Built with ❤️ for Indian Agriculture**

---

## Quick Reference Card

| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/predict` | POST | Single prediction | Optional |
| `/predict/batch` | POST | Batch predictions | Optional |
| `/model/info` | GET | Model details | No |
| `/features/importance` | GET | Feature importance | No |
| `/features/list` | GET | All features | No |
| `/health` | GET | Health check | No |
| `/docs` | GET | API documentation | No |

**Base URL (Local):** `http://localhost:8000`  
**Base URL (Production):** `https://your-domain.com`

**Support:** API_DOCS@crop-yield-prediction.com
