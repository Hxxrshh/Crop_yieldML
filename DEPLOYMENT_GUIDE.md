# 🚀 Deployment Guide - API & Dashboard

## Quick Start

### Option 1: Run Dashboard (Recommended for End Users)
```bash
streamlit run dashboard.py
```
- Opens in browser at `http://localhost:8501`
- Interactive UI with all features
- No API needed

### Option 2: Run API (For Integration)
```bash
python api.py
```
OR
```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

- API available at `http://localhost:8000`
- Swagger docs at `http://localhost:8000/docs`
- Redoc at `http://localhost:8000/redoc`

### Option 3: Run Both (API + Dashboard)
Terminal 1:
```bash
python api.py
```

Terminal 2:
```bash
streamlit run dashboard.py
```

---

## 📁 Dashboard Features

### 🏠 Home Page
- Model performance metrics
- Quick start guide
- System status

### 📊 Single Prediction
1. Enter farm details (state, crop, area, inputs)
2. Click "Predict Yield"
3. View prediction with confidence interval
4. See feature importance

### 📁 Batch Prediction
1. Download CSV template
2. Fill in your data
3. Upload file
4. Get predictions for all farms
5. Download results

### 🗺️ State Analysis
- Compare yields across all states
- Select crop, season, year
- View top performing states
- Geographic distribution

### 📈 Model Insights
- Feature importance chart
- Model comparison
- Performance metrics

---

## 🔌 API Endpoints

### Health Check
```bash
curl http://localhost:8000/
```

### Single Prediction
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "crop": "Rice",
    "crop_year": 2024,
    "season": "Kharif",
    "state": "Punjab",
    "area": 100.0,
    "production": 300.0,
    "annual_rainfall": 1200.0,
    "fertilizer": 50000.0,
    "pesticide": 2000.0
  }'
```

**Python Example:**
```python
import requests

data = {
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

response = requests.post("http://localhost:8000/predict", json=data)
print(response.json())
```

**Response:**
```json
{
  "prediction": {
    "predicted_yield": 2.75,
    "lower_bound": 2.51,
    "upper_bound": 2.99,
    "unit": "tonnes/hectare"
  },
  "confidence": {
    "interval": "95%",
    "margin_of_error": 0.2405
  },
  "interpretation": "Good yield predicted. Favorable conditions.",
  "timestamp": "2024-10-17T10:30:00"
}
```

### Batch Prediction
```bash
curl -X POST "http://localhost:8000/predict/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": [
      {
        "crop": "Rice",
        "crop_year": 2024,
        "season": "Kharif",
        "state": "Punjab",
        "area": 100.0,
        "production": 300.0,
        "annual_rainfall": 1200.0,
        "fertilizer": 50000.0,
        "pesticide": 2000.0
      },
      {
        "crop": "Wheat",
        "crop_year": 2024,
        "season": "Rabi",
        "state": "Haryana",
        "area": 150.0,
        "production": 400.0,
        "annual_rainfall": 1000.0,
        "fertilizer": 60000.0,
        "pesticide": 2500.0
      }
    ]
  }'
```

### Model Info
```bash
curl http://localhost:8000/model/info
```

### Feature Importance
```bash
curl http://localhost:8000/features/importance?top_n=10
```

---

## 🔐 PMFBY Integration

### Authentication (To Be Implemented)
```python
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}

response = requests.post(
    "http://your-domain.com/predict",
    json=data,
    headers=headers
)
```

### Rate Limiting (To Be Implemented)
- 1000 requests/hour for authenticated users
- 100 requests/hour for free tier

### Webhooks (To Be Implemented)
Register webhook for async predictions:
```python
webhook_data = {
    "url": "https://your-domain.com/webhook",
    "events": ["prediction.complete", "batch.complete"]
}

requests.post("http://localhost:8000/webhooks/register", json=webhook_data)
```

---

## 📊 CSV Template Format

**Required Columns:**
```csv
Crop,Crop_Year,Season,State,Area,Production,Annual_Rainfall,Fertilizer,Pesticide
Rice,2024,Kharif,Punjab,100.0,300.0,1200.0,50000.0,2000.0
Wheat,2024,Rabi,Haryana,150.0,400.0,1000.0,60000.0,2500.0
```

**Supported Values:**
- **Crop**: Rice, Wheat
- **Season**: Kharif, Rabi, Whole Year, Summer, Winter, Autumn
- **State**: All Indian states (see `STATES` list in dashboard.py)
- **Area**: hectares (positive float)
- **Production**: tonnes (positive float)
- **Annual_Rainfall**: mm (positive float)
- **Fertilizer**: units (positive float)
- **Pesticide**: units (positive float)

---

## 🐛 Troubleshooting

### Dashboard won't start
```bash
# Install dependencies
pip install streamlit plotly

# Check version
streamlit --version

# Clear cache
streamlit cache clear
```

### API won't start
```bash
# Install dependencies
pip install fastapi uvicorn pydantic

# Check if port is in use
# Windows:
netstat -ano | findstr :8000

# Kill process if needed (replace PID)
taskkill /PID <PID> /F
```

### Model not found error
```bash
# Ensure you've trained the model
python train_tabular_model.py

# Check files exist
ls models/best_tabular_model.pkl
ls preprocessed_data/scaler.pkl
ls preprocessed_data/label_encoders.pkl
```

### Import errors
```bash
# Install all dependencies
pip install -r requirements.txt
```

---

## 🌐 Production Deployment

### Using Gunicorn (Linux)
```bash
pip install gunicorn
gunicorn api:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Docker
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# API
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Dashboard with Nginx
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

---

## 📈 Performance Optimization

### API Performance
- Enable caching for frequent requests
- Use connection pooling
- Implement request batching
- Add Redis for session management

### Dashboard Performance
- Use `@st.cache_data` for data loading
- Use `@st.cache_resource` for model loading
- Lazy load large datasets
- Optimize Plotly charts

---

## 🔒 Security Checklist

- [ ] Add API key authentication
- [ ] Implement rate limiting
- [ ] Enable HTTPS/TLS
- [ ] Validate all inputs
- [ ] Sanitize file uploads
- [ ] Add CORS restrictions
- [ ] Log all API requests
- [ ] Implement request timeouts
- [ ] Add IP whitelisting
- [ ] Regular security audits

---

## 📞 Support

For issues or questions:
1. Check logs: `streamlit run dashboard.py --logger.level=debug`
2. Review API docs: `http://localhost:8000/docs`
3. Check model files in `models/` directory

---

## 🎯 Next Steps

1. **Test the Dashboard**: Run `streamlit run dashboard.py`
2. **Test the API**: Run `python api.py` and visit `http://localhost:8000/docs`
3. **Try Predictions**: Use single prediction or batch upload
4. **Explore Insights**: Check model performance and feature importance
5. **Integrate**: Use API endpoints in your application

---

**Last Updated**: October 17, 2025  
**Version**: 1.0.0  
**Model Accuracy**: 92.81% R²
