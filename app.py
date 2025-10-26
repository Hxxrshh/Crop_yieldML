"""
Crop Yield Prediction Dashboard - WORKING VERSION
Fixed preprocessing with trailing spaces in feature names
"""
import streamlit as st
import pandas as pd
import numpy as np
import pickle
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# Page config
st.set_page_config(
    page_title="🌾 Crop Yield Prediction",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {font-size: 3rem; color: #2E7D32; text-align: center; padding: 1rem;}
    .metric-card {background-color: #f0f2f6; padding: 1rem; border-radius: 0.5rem;}
</style>
""", unsafe_allow_html=True)

# Load model artifacts
@st.cache_resource
def load_artifacts():
    with open('models/best_tabular_model.pkl', 'rb') as f:
        model = pickle.load(f)
    
    with open('preprocessed_data/scaler.pkl', 'rb') as f:
        scaler = pickle.load(f)
    
    with open('preprocessed_data/label_encoders.pkl', 'rb') as f:
        encoders = pickle.load(f)
    
    with open('preprocessed_data/feature_names.txt', 'r') as f:
        features = [line.rstrip('\n') for line in f.readlines()]
    
    try:
        feature_importance = pd.read_csv('models/feature_importance.csv')
    except:
        feature_importance = None
    
    return model, scaler, encoders, features, feature_importance

try:
    model, scaler, label_encoders, feature_names, feature_importance_df = load_artifacts()
    MODEL_LOADED = True
except Exception as e:
    st.error(f"Error loading model: {e}")
    MODEL_LOADED = False

# Preprocessing function - VERIFIED WORKING
def preprocess_input(data_dict):
    """Preprocess input - working version with trailing spaces"""
    
    df = pd.DataFrame([data_dict])
    
    # Feature engineering
    df['Fertilizer_per_Hectare'] = df['Fertilizer'] / (df['Area'] + 1e-6)
    df['Pesticide_per_Hectare'] = df['Pesticide'] / (df['Area'] + 1e-6)
    df['Production_Efficiency'] = df['Production'] / (df['Fertilizer'] + 1e-6)
    df['Rainfall_Fertilizer_Ratio'] = df['Annual_Rainfall'] / (df['Fertilizer_per_Hectare'] + 1e-6)
    df['Input_Cost_Index'] = df['Fertilizer_per_Hectare'] + df['Pesticide_per_Hectare']
    
    # Encode crop
    df['Crop_Encoded'] = label_encoders['Crop'].transform([data_dict['Crop']])[0]
    
    # Create result DataFrame with exact feature names (including trailing spaces)
    result_df = pd.DataFrame(np.zeros((1, len(feature_names))), columns=feature_names)
    
    # Copy numerical features
    numerical_features = ['Area', 'Production', 'Annual_Rainfall', 'Fertilizer', 'Pesticide',
                         'Fertilizer_per_Hectare', 'Pesticide_per_Hectare', 
                         'Production_Efficiency', 'Rainfall_Fertilizer_Ratio', 'Input_Cost_Index',
                         'Crop_Year', 'Crop_Encoded']
    
    for feat in numerical_features:
        result_df[feat] = df[feat].values
    
    # One-hot encode season
    user_season = data_dict['Season'].strip()
    for col in feature_names:
        if col.startswith('Season_'):
            season_name = col.replace('Season_', '').strip()
            result_df[col] = 1 if user_season == season_name else 0
    
    # One-hot encode state
    user_state = data_dict['State'].strip()
    for col in feature_names:
        if col.startswith('State_'):
            state_name = col.replace('State_', '').strip()
            result_df[col] = 1 if user_state == state_name else 0
    
    # Scale
    scale_features = ['Area', 'Production', 'Annual_Rainfall', 'Fertilizer', 'Pesticide',
                      'Fertilizer_per_Hectare', 'Pesticide_per_Hectare', 
                      'Production_Efficiency', 'Rainfall_Fertilizer_Ratio', 'Input_Cost_Index',
                      'Crop_Year']
    
    result_df[scale_features] = scaler.transform(result_df[scale_features])
    
    return result_df

def make_prediction(input_data):
    """Make yield prediction"""
    processed_data = preprocess_input(input_data)
    prediction = model.predict(processed_data)[0]
    
    std_error = 0.2405
    lower = max(0, prediction - std_error)
    upper = prediction + std_error
    
    return prediction, lower, upper

# Sidebar
st.sidebar.title("🌾 Navigation")
page = st.sidebar.radio("Select Page", ["🏠 Home", "📊 Single Prediction", "📁 Batch Prediction", "🗺️ State Analysis"])

# States and constants
STATES = ['Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
          'Delhi', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir',
          'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
          'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Puducherry', 'Punjab', 'Sikkim',
          'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal']

SEASONS = ['Kharif', 'Rabi', 'Whole Year', 'Summer', 'Winter', 'Autumn']
CROPS = ['Rice', 'Wheat']

# ========== HOME PAGE ==========
if page == "🏠 Home":
    st.markdown('<h1 class="main-header">🌾 Crop Yield Prediction System</h1>', unsafe_allow_html=True)
    st.markdown("### AI-Powered Yield Forecasting for PMFBY Integration")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Model Status", "🟢 Active" if MODEL_LOADED else "🔴 Offline")
    
    with col2:
        st.metric("Accuracy (R²)", "92.81%")
    
    with col3:
        st.metric("Average Error", "0.134 t/ha")
    
    with col4:
        st.metric("Crops Supported", "Rice & Wheat")
    
    st.markdown("---")
    
    # Performance Comparison Graph
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📊 Model Performance Comparison")
        
        # Create comparison data
        comparison_data = pd.DataFrame({
            'Model': ['Gradient\nBoosting', 'Random\nForest', 'Ridge\nRegression', 'Lasso\nRegression'],
            'R² Score': [0.9281, 0.9020, 0.8390, 0.6432],
            'MAE': [0.1340, 0.1705, 0.2346, 0.3752],
            'RMSE': [0.2405, 0.2801, 0.3512, 0.5123]
        })
        
        # R² Score comparison
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            name='R² Score',
            x=comparison_data['Model'],
            y=comparison_data['R² Score'],
            marker_color=['#2E7D32', '#66BB6A', '#FFA726', '#EF5350'],
            text=[f"{val:.2%}" for val in comparison_data['R² Score']],
            textposition='outside'
        ))
        fig1.add_hline(y=0.85, line_dash="dash", line_color="red", 
                      annotation_text="Industry Benchmark (85%)")
        fig1.update_layout(
            title='R² Score Comparison (Higher is Better)',
            yaxis_title='R² Score',
            showlegend=False,
            height=350,
            yaxis_range=[0, 1.0]
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        # MAE comparison
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            name='MAE',
            x=comparison_data['Model'],
            y=comparison_data['MAE'],
            marker_color=['#2E7D32', '#66BB6A', '#FFA726', '#EF5350'],
            text=[f"{val:.4f}" for val in comparison_data['MAE']],
            textposition='outside'
        ))
        fig2.add_hline(y=0.20, line_dash="dash", line_color="orange", 
                      annotation_text="Target MAE (0.20)")
        fig2.update_layout(
            title='Mean Absolute Error (Lower is Better)',
            yaxis_title='MAE (tonnes/hectare)',
            showlegend=False,
            height=350
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        st.markdown("### 🎯 Key Features")
        st.markdown("""
        - ✅ **High Accuracy**: 92.81% R² score
        - ✅ **Quick Predictions**: Results in seconds
        - ✅ **Batch Processing**: Upload CSV for multiple farms
        - ✅ **State-wise Analysis**: Compare yields across states
        - ✅ **PMFBY Ready**: API integration available
        """)
        
        st.markdown("### 🚀 Quick Start")
        st.markdown("""
        1. Navigate to **📊 Single Prediction**
        2. Enter farm details (state, crop, area, inputs)
        3. Click **Predict Yield**
        4. View prediction with confidence interval
        """)
    
    st.markdown("---")
    
    # API Integration Section
    st.markdown("### 🔌 API Integration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### REST API Endpoint")
        st.code("http://localhost:8000", language="text")
        
        st.markdown("#### Quick API Test")
        st.code("""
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

response = requests.post(
    "http://localhost:8000/predict",
    json=data
)
print(response.json())
        """, language="python")
    
    with col2:
        st.markdown("#### Available Endpoints")
        
        endpoints_df = pd.DataFrame({
            'Endpoint': [
                '/predict',
                '/predict/batch',
                '/model/info',
                '/features/importance',
                '/docs'
            ],
            'Method': ['POST', 'POST', 'GET', 'GET', 'GET'],
            'Description': [
                'Single prediction',
                'Batch predictions',
                'Model information',
                'Feature importance',
                'API documentation'
            ]
        })
        
        st.dataframe(endpoints_df, use_container_width=True, hide_index=True)
        
        st.markdown("#### Start API Server")
        st.code("python api.py", language="bash")
        
        st.info("💡 **Tip**: Access interactive API docs at `http://localhost:8000/docs`")
    
    st.markdown("---")
    
    # Performance Metrics Detail
    st.markdown("### 📈 Detailed Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### Training Performance")
        train_metrics = pd.DataFrame({
            'Metric': ['R² Score', 'MAE', 'RMSE', 'Training Time'],
            'Value': ['92.81%', '0.1340', '0.2405', '~30 sec']
        })
        st.dataframe(train_metrics, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("#### Data Statistics")
        data_stats = pd.DataFrame({
            'Dataset': ['Training', 'Validation', 'Testing', 'Total'],
            'Samples': ['1,219', '261', '262', '1,742']
        })
        st.dataframe(data_stats, use_container_width=True, hide_index=True)
    
    with col3:
        st.markdown("#### Feature Importance")
        if feature_importance_df is not None:
            top_features = feature_importance_df.head(5)
            fig_importance = px.bar(
                top_features,
                x='Importance',
                y='Feature',
                orientation='h',
                color='Importance',
                color_continuous_scale='Greens',
                title='Top 5 Features'
            )
            fig_importance.update_layout(height=250, showlegend=False)
            st.plotly_chart(fig_importance, use_container_width=True)
        else:
            top_features = pd.DataFrame({
                'Feature': ['Production\nEfficiency', 'Rainfall\nFertilizer Ratio', 
                           'Crop Year', 'State Punjab', 'Fertilizer\nper Hectare'],
                'Importance': [65.5, 10.4, 4.2, 2.1, 1.9]
            })
            st.dataframe(top_features, use_container_width=True, hide_index=True)

# ========== SINGLE PREDICTION PAGE ==========
elif page == "📊 Single Prediction":
    st.title("📊 Single Farm Yield Prediction")
    st.markdown("Enter farm details to get yield prediction")
    
    if not MODEL_LOADED:
        st.error("⚠️ Model not loaded. Please check model files.")
        st.stop()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🌱 Basic Information")
        crop = st.selectbox("Crop Type", CROPS)
        state = st.selectbox("State", STATES)
        season = st.selectbox("Season", SEASONS)
        crop_year = st.number_input("Crop Year", min_value=2020, max_value=2030, value=2024)
        area = st.number_input("Cultivation Area (hectares)", min_value=0.1, value=100.0, step=0.1)
    
    with col2:
        st.markdown("### 🌧️ Inputs & Conditions")
        production = st.number_input("Expected Production (tonnes)", min_value=0.0, value=200.0, step=10.0)
        rainfall = st.number_input("Annual Rainfall (mm)", min_value=0.0, value=1200.0, step=10.0)
        fertilizer = st.number_input("Fertilizer Used", min_value=0.0, value=50000.0, step=1000.0)
        pesticide = st.number_input("Pesticide Used", min_value=0.0, value=2000.0, step=100.0)
    
    st.markdown("---")
    
    if st.button("🎯 Predict Yield", type="primary", use_container_width=True):
        with st.spinner("Calculating prediction..."):
            input_data = {
                'Crop': crop,
                'State': state,
                'Season': season,
                'Crop_Year': crop_year,
                'Area': area,
                'Production': production,
                'Annual_Rainfall': rainfall,
                'Fertilizer': fertilizer,
                'Pesticide': pesticide
            }
            
            try:
                prediction, lower, upper = make_prediction(input_data)
                
                st.success("✅ Prediction Complete!")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Predicted Yield", f"{prediction:.2f} t/ha", delta=f"{(prediction - 2.0):.2f} vs avg")
                
                with col2:
                    st.metric("Lower Bound", f"{lower:.2f} t/ha")
                
                with col3:
                    st.metric("Upper Bound", f"{upper:.2f} t/ha")
                
                # Gauge chart
                fig = go.Figure(go.Indicator(
                    mode="gauge+number+delta",
                    value=prediction,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Predicted Yield (tonnes/hectare)"},
                    delta={'reference': 2.0},
                    gauge={
                        'axis': {'range': [None, 5]},
                        'bar': {'color': "#2E7D32"},
                        'steps': [
                            {'range': [0, 1], 'color': "#ffcdd2"},
                            {'range': [1, 2], 'color': "#fff9c4"},
                            {'range': [2, 3], 'color': "#c8e6c9"},
                            {'range': [3, 5], 'color': "#81c784"}
                        ],
                    }
                ))
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                # Interpretation
                st.markdown("### 💡 Interpretation")
                if prediction < 1.0:
                    st.warning("⚠️ Below average yield predicted. Consider reviewing farming practices.")
                elif prediction < 2.0:
                    st.info("ℹ️ Average yield predicted. Normal conditions expected.")
                elif prediction < 3.0:
                    st.success("✅ Good yield predicted. Favorable conditions.")
                else:
                    st.success("🎉 Excellent yield predicted! Optimal conditions.")
                
            except Exception as e:
                st.error(f"❌ Error making prediction: {e}")

# ========== BATCH PREDICTION PAGE ==========
elif page == "📁 Batch Prediction":
    st.title("📁 Batch Yield Prediction")
    st.markdown("Upload CSV file with multiple farms for batch predictions")
    
    if not MODEL_LOADED:
        st.error("⚠️ Model not loaded. Please check model files.")
        st.stop()
    
    # Template
    st.markdown("### 📄 Step 1: Download Template")
    template_df = pd.DataFrame({
        'Crop': ['Rice', 'Wheat'],
        'Crop_Year': [2024, 2024],
        'Season': ['Kharif', 'Rabi'],
        'State': ['Punjab', 'Haryana'],
        'Area': [100.0, 150.0],
        'Production': [300.0, 400.0],
        'Annual_Rainfall': [1200.0, 1000.0],
        'Fertilizer': [50000.0, 60000.0],
        'Pesticide': [2000.0, 2500.0]
    })
    
    csv = template_df.to_csv(index=False)
    st.download_button("⬇️ Download CSV Template", csv, "batch_template.csv", "text/csv")
    
    st.markdown("### 📤 Step 2: Upload Your Data")
    uploaded_file = st.file_uploader("Upload CSV file", type=['csv'])
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            
            st.markdown("### 👀 Preview Data")
            st.dataframe(df.head(), use_container_width=True)
            st.markdown(f"**Total farms**: {len(df)}")
            
            if st.button("🎯 Predict All", type="primary"):
                with st.spinner(f"Processing {len(df)} farms..."):
                    predictions = []
                    progress_bar = st.progress(0)
                    
                    for idx, row in df.iterrows():
                        input_data = row.to_dict()
                        pred, lower, upper = make_prediction(input_data)
                        
                        predictions.append({
                            'Predicted_Yield': pred,
                            'Lower_Bound': lower,
                            'Upper_Bound': upper
                        })
                        
                        progress_bar.progress((idx + 1) / len(df))
                    
                    pred_df = pd.DataFrame(predictions)
                    result_df = pd.concat([df, pred_df], axis=1)
                    
                    st.success(f"✅ Processed {len(df)} farms!")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Average Yield", f"{pred_df['Predicted_Yield'].mean():.2f} t/ha")
                    
                    with col2:
                        st.metric("Min Yield", f"{pred_df['Predicted_Yield'].min():.2f} t/ha")
                    
                    with col3:
                        st.metric("Max Yield", f"{pred_df['Predicted_Yield'].max():.2f} t/ha")
                    
                    with col4:
                        st.metric("Std Dev", f"{pred_df['Predicted_Yield'].std():.2f}")
                    
                    # Histogram
                    fig = px.histogram(pred_df, x='Predicted_Yield', nbins=20, 
                                     title='Distribution of Predicted Yields',
                                     color_discrete_sequence=['#2E7D32'])
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Results table
                    st.markdown("### 📋 Detailed Results")
                    st.dataframe(result_df, use_container_width=True)
                    
                    # Download
                    csv_result = result_df.to_csv(index=False)
                    st.download_button("⬇️ Download Results CSV", csv_result,
                                     f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                     "text/csv")
                    
        except Exception as e:
            st.error(f"❌ Error processing file: {e}")

# ========== STATE ANALYSIS PAGE ==========
elif page == "🗺️ State Analysis":
    st.title("🗺️ State-wise Yield Analysis")
    st.markdown("Compare predicted yields across different states")
    
    if not MODEL_LOADED:
        st.error("⚠️ Model not loaded.")
        st.stop()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        crop = st.selectbox("Select Crop", CROPS)
    
    with col2:
        season = st.selectbox("Select Season", SEASONS)
    
    with col3:
        year = st.number_input("Year", 2020, 2030, 2024)
    
    # Fixed parameters
    area = 100.0
    production = 200.0
    rainfall = 1200.0
    fertilizer = 50000.0
    pesticide = 2000.0
    
    if st.button("📊 Analyze All States", type="primary"):
        with st.spinner("Analyzing all states..."):
            state_predictions = []
            
            for state in STATES:
                input_data = {
                    'Crop': crop,
                    'State': state,
                    'Season': season,
                    'Crop_Year': year,
                    'Area': area,
                    'Production': production,
                    'Annual_Rainfall': rainfall,
                    'Fertilizer': fertilizer,
                    'Pesticide': pesticide
                }
                
                pred, _, _ = make_prediction(input_data)
                state_predictions.append({'State': state, 'Predicted_Yield': pred})
            
            df_states = pd.DataFrame(state_predictions).sort_values('Predicted_Yield', ascending=False)
            
            st.markdown("### 🏆 Top 10 States by Predicted Yield")
            
            fig = px.bar(df_states.head(10), x='Predicted_Yield', y='State', orientation='h',
                        title=f'Top 10 States - {crop} ({season} {year})',
                        color='Predicted_Yield', color_continuous_scale='Greens')
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("### 📋 All States Comparison")
            st.dataframe(df_states, use_container_width=True, height=400)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🌾 Crop Yield Prediction System | Model Accuracy: 92.81% R²</p>
</div>
""", unsafe_allow_html=True)
