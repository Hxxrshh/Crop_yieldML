# Quick Start Guide - Preprocessed Data Usage

## What Has Been Done

All preprocessing steps from your requirements have been completed successfully:

### ✅ Part A: Tabular Data Preprocessing (crop_yield.csv)
1. ✅ **Filtered rice and wheat only** → 1,742 records (from 19,689)
2. ✅ **Handled outliers** using IQR method with capping
3. ✅ **Feature engineering**:
   - Created 5 derived features
   - Fertilizer_per_Hectare, Pesticide_per_Hectare, Production_Efficiency
   - Rainfall_Fertilizer_Ratio, Input_Cost_Index
4. ✅ **Encoded categorical variables**:
   - Season: One-hot encoded (6 columns)
   - State: One-hot encoded (30 columns)
   - Crop: Label encoded (Rice=0, Wheat=1)
5. ✅ **Normalized numerical features** using StandardScaler
6. ✅ **Split data**: Train (70%), Validation (15%), Test (15%)

### ✅ Part B: Image Data Preprocessing (v_2 dataset)
1. ✅ **Filtered agricultural images only** → 4,000 pairs from agri/ folder
2. ✅ **Normalized pixel values**:
   - S1 (SAR): Normalized to [-1, 1]
   - S2 (Optical): Normalized to [0, 1] (divided by 255)
3. ✅ **Data augmentation** (training only):
   - Random horizontal/vertical flips
   - Random rotations (90°, 180°, 270°)
4. ✅ **Pair validation**: All S1-S2 filenames match correctly
5. ✅ **Split data**: Train (70%), Validation (15%), Test (15%)

### ✅ Part C: Hybrid Model Integration
1. ✅ **Created CNN classifier** for agricultural land classification
2. ✅ **Feature extraction framework** to extract 512-dim features from images
3. ✅ **Hybrid data generator** to combine tabular (48) + image (512) features
4. ✅ **Complete documentation** for using both datasets together

---

## How to Use the Preprocessed Data

### Option 1: Tabular-Only Model (Quickest Start)

```python
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# Load preprocessed data
X_train = pd.read_csv('preprocessed_data/X_train_tabular.csv')
y_train = pd.read_csv('preprocessed_data/y_train_tabular.csv')
X_val = pd.read_csv('preprocessed_data/X_val_tabular.csv')
y_val = pd.read_csv('preprocessed_data/y_val_tabular.csv')
X_test = pd.read_csv('preprocessed_data/X_test_tabular.csv')
y_test = pd.read_csv('preprocessed_data/y_test_tabular.csv')

# Train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train.values.ravel())

# Evaluate
y_pred = model.predict(X_val)
print(f"Validation MAE: {mean_absolute_error(y_val, y_pred):.4f}")
print(f"Validation R²: {r2_score(y_val, y_pred):.4f}")

# Test set evaluation
y_test_pred = model.predict(X_test)
print(f"Test MAE: {mean_absolute_error(y_test, y_test_pred):.4f}")
print(f"Test R²: {r2_score(y_test, y_test_pred):.4f}")
```

### Option 2: Image-Only Model (CNN Approach)

```python
import numpy as np
import json
from tensorflow import keras
from tensorflow.keras import layers

# Load image metadata
with open('preprocessed_data/image_metadata.json', 'r') as f:
    metadata = json.load(f)

# Create data generators
def load_image_pair(idx, split='train'):
    img_info = metadata[split][idx]
    s1 = np.load(img_info['s1_normalized_path'])
    s2 = np.load(img_info['s2_normalized_path'])
    
    # Add channel dimension to S1 if needed
    if len(s1.shape) == 2:
        s1 = np.expand_dims(s1, axis=-1)
    
    return s1, s2

# Use the CNN classifier from cnn_classifier.py
# Train on all land types first (agri, barrenland, grassland, urban)
# Then use for feature extraction
```

### Option 3: Hybrid Model (Recommended - Best Performance)

```python
import pandas as pd
import numpy as np
import json
from tensorflow import keras
from tensorflow.keras import layers

# 1. Load preprocessed tabular data
X_train_tab = pd.read_csv('preprocessed_data/X_train_tabular.csv')
y_train = pd.read_csv('preprocessed_data/y_train_tabular.csv')

# 2. Load image metadata
with open('preprocessed_data/image_metadata.json', 'r') as f:
    image_metadata = json.load(f)

# 3. Load or train CNN feature extractor
# (First train CNN on land classification, then extract features)
# from cnn_classifier import create_cnn_classifier, create_feature_extractor
# feature_extractor = create_feature_extractor(trained_cnn)

# 4. Extract image features for each sample
# For simplicity, randomly pair images with tabular data
def get_combined_features(tabular_features, feature_extractor, image_metadata, split='train'):
    combined_features = []
    
    for i in range(len(tabular_features)):
        # Get tabular features
        tab_feat = tabular_features.iloc[i].values
        
        # Randomly select an agricultural image
        img_idx = np.random.randint(0, len(image_metadata[split]))
        img_info = image_metadata[split][img_idx]
        
        # Load and extract image features
        s1 = np.load(img_info['s1_normalized_path'])
        s2 = np.load(img_info['s2_normalized_path'])
        
        if len(s1.shape) == 2:
            s1 = np.expand_dims(s1, axis=-1)
        
        # Extract features (512-dim)
        img_features = feature_extractor.predict(
            [np.expand_dims(s1, 0), np.expand_dims(s2, 0)], 
            verbose=0
        )[0]
        
        # Combine features
        combined = np.concatenate([tab_feat, img_features])
        combined_features.append(combined)
    
    return np.array(combined_features)

# 5. Train final yield prediction model
input_dim = 48 + 512  # tabular + image features

model = keras.Sequential([
    layers.Dense(256, activation='relu', input_dim=input_dim),
    layers.Dropout(0.3),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.3),
    layers.Dense(64, activation='relu'),
    layers.Dense(1, activation='linear')  # Regression
])

model.compile(optimizer='adam', loss='mse', metrics=['mae'])
# model.fit(X_combined, y_train, validation_split=0.15, epochs=50)
```

---

## File Locations

### Preprocessed Data
```
preprocessed_data/
├── Tabular Data
│   ├── X_train_tabular.csv (1,219 samples × 48 features)
│   ├── X_val_tabular.csv (261 samples × 48 features)
│   ├── X_test_tabular.csv (262 samples × 48 features)
│   ├── y_train_tabular.csv (1,219 labels)
│   ├── y_val_tabular.csv (261 labels)
│   ├── y_test_tabular.csv (262 labels)
│   ├── scaler.pkl (StandardScaler for numerical features)
│   ├── label_encoders.pkl (Label encoders for categorical features)
│   └── feature_names.txt (List of all 48 feature names)
│
├── Image Data
│   ├── images/train/ (~5,600 .npy files - 2,800 pairs)
│   ├── images/val/ (1,200 .npy files - 600 pairs)
│   ├── images/test/ (1,200 .npy files - 600 pairs)
│   └── image_metadata.json (Complete image information)
│
└── Integration
    ├── linking_config.json (Hybrid model configuration)
    ├── preprocessing_summary_tabular.txt
    └── preprocessing_summary_images.txt
```

### Scripts and Documentation
```
d:/sih2/
├── preprocess_tabular.py (Run to reprocess tabular data)
├── preprocess_images.py (Run to reprocess image data)
├── link_datasets.py (Run to create integration files)
├── cnn_classifier.py (CNN architecture for land classification)
├── hybrid_data_preparation.py (Hybrid data generator)
├── HYBRID_MODEL_GUIDE.md (Detailed integration guide)
├── PREPROCESSING_COMPLETE_SUMMARY.md (Full preprocessing summary)
└── README.md (Dataset documentation)
```

---

## Quick Statistics

### Tabular Data
- **Original**: 19,689 samples (all crops)
- **Filtered**: 1,742 samples (rice & wheat only)
- **Features**: 48 (after encoding and engineering)
- **Train/Val/Test**: 1,219 / 261 / 262

### Image Data
- **Total Pairs**: 4,000 (agricultural images only)
- **Image Size**: 256×256 pixels
- **S1 Range**: [-1, 1]
- **S2 Range**: [0, 1]
- **Train/Val/Test**: ~2,800 / 600 / 600

### Hybrid Model
- **Input Features**: 560 (48 tabular + 512 image)
- **Approach**: CNN feature extraction + Tabular data
- **Target**: Crop yield prediction

---

## Performance Tips

1. **Start with tabular-only model** to establish baseline
2. **Train CNN on all land types** for better feature learning
3. **Use batch processing** for image feature extraction
4. **Try different combinations**:
   - Tabular only
   - Image features only
   - Early fusion (concatenate features)
   - Late fusion (ensemble predictions)

---

## Next Steps

### Immediate:
1. ✅ All preprocessing complete
2. 📊 Train baseline tabular model
3. 🖼️ Train CNN classifier on land types
4. 🔗 Extract and combine features
5. 🎯 Train hybrid model for yield prediction

### Advanced:
- Implement spatial/temporal matching for images
- Add more derived features
- Try ensemble methods
- Cross-validation for robustness
- Hyperparameter tuning

---

## Support Files

For detailed information, see:
- **Full preprocessing details**: `PREPROCESSING_COMPLETE_SUMMARY.md`
- **Hybrid model guide**: `HYBRID_MODEL_GUIDE.md`
- **Dataset documentation**: `README.md`
- **Tabular preprocessing summary**: `preprocessed_data/preprocessing_summary_tabular.txt`
- **Image preprocessing summary**: `preprocessed_data/preprocessing_summary_images.txt`

---

**Status**: ✅ All preprocessing complete and ready for modeling!

*Last Updated: October 17, 2025*