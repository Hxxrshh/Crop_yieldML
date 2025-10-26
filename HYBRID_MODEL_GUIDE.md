# Hybrid Model Integration Guide

## Overview
This guide explains how to use the preprocessed tabular and image data for a hybrid crop yield prediction model.

## Data Structure

### Tabular Data (Rice & Wheat only)
- **Training**: 1,219 samples (70%)
- **Validation**: 262 samples (15%)
- **Test**: 261 samples (15%)
- **Features**: ~50+ features (numerical + one-hot encoded categorical)
- **Target**: Crop yield

### Image Data (Agricultural land only)
- **Training**: ~2,800 pairs (70%)
- **Validation**: ~600 pairs (15%)
- **Test**: ~600 pairs (15%)
- **Format**: 256x256 pixels
- **S1**: SAR imagery normalized to [-1, 1]
- **S2**: Optical imagery normalized to [0, 1]

## Workflow

### Step 1: Train CNN Classifier
```python
# Train CNN on all 4 land types (agri, barrenland, grassland, urban)
# This helps the CNN learn meaningful features

python cnn_classifier.py
```

### Step 2: Extract Image Features
```python
from tensorflow import keras
from cnn_classifier import create_feature_extractor

# Load trained classifier
classifier = keras.models.load_model('cnn_classifier_trained.h5')

# Create feature extractor
feature_extractor = create_feature_extractor(classifier)

# Extract features for agricultural images
# (This will give you 512-dimensional feature vectors)
```

### Step 3: Combine with Tabular Data
```python
from hybrid_data_preparation import HybridDataGenerator
import json

# Load metadata
with open('preprocessed_data/image_metadata.json', 'r') as f:
    image_metadata = json.load(f)

# Create generator
generator = HybridDataGenerator(
    tabular_data=None,
    image_metadata=image_metadata,
    feature_extractor=feature_extractor,
    batch_size=32
)

# Generate combined features
for X_combined, y in generator.generate_batch('train'):
    # X_combined shape: (batch_size, num_tabular_features + 512)
    # y shape: (batch_size, 1)
    pass
```

### Step 4: Train Yield Prediction Model
```python
from tensorflow import keras
from tensorflow.keras import layers

# Create final prediction model
input_dim = num_tabular_features + 512  # Combined features

model = keras.Sequential([
    layers.Dense(256, activation='relu', input_dim=input_dim),
    layers.Dropout(0.3),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.3),
    layers.Dense(64, activation='relu'),
    layers.Dense(1, activation='linear')  # Regression output
])

model.compile(optimizer='adam', loss='mse', metrics=['mae'])

# Train the model
# model.fit(...)
```

## Alternative Approach: Spatial/Temporal Matching

If you have metadata linking images to specific locations/times:

1. Match each tabular sample (State, Year, Season) to relevant images
2. Extract features from matched images only
3. This creates a more direct connection between images and yield

## File Structure
```
preprocessed_data/
├── X_train_tabular.csv          # Tabular features (train)
├── X_val_tabular.csv            # Tabular features (val)
├── X_test_tabular.csv           # Tabular features (test)
├── y_train_tabular.csv          # Yield labels (train)
├── y_val_tabular.csv            # Yield labels (val)
├── y_test_tabular.csv           # Yield labels (test)
├── scaler.pkl                   # Feature scaler
├── label_encoders.pkl           # Categorical encoders
├── feature_names.txt            # Feature column names
├── image_metadata.json          # Image dataset information
├── images/
│   ├── train/                   # Training images (normalized .npy)
│   ├── val/                     # Validation images (normalized .npy)
│   └── test/                    # Test images (normalized .npy)
└── cnn_classifier_architecture.h5  # CNN model architecture
```

## Notes
- The image dataset doesn't have direct yield labels
- Images are used for feature extraction only
- Random pairing is used in the example (can be improved with metadata matching)
- The CNN is first trained on land classification to learn useful features
- Extracted features (512-dim) are combined with tabular features
- Final model predicts yield from combined features
