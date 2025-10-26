"""
Part C: Link Both Datasets (Hybrid Model Preparation)
This script prepares the data for a hybrid model combining tabular and image data
"""

import os
import json
import numpy as np
import pandas as pd
import pickle
from sklearn.model_selection import train_test_split

print("="*60)
print("PART C: LINKING BOTH DATASETS FOR HYBRID MODEL")
print("="*60)

# Load preprocessed data
print("\n" + "="*60)
print("Loading Preprocessed Data")
print("="*60)

# Load tabular data
X_train_tabular = pd.read_csv('preprocessed_data/X_train_tabular.csv')
y_train_tabular = pd.read_csv('preprocessed_data/y_train_tabular.csv')

print(f"Tabular training data: {X_train_tabular.shape}")
print(f"Tabular training labels: {y_train_tabular.shape}")

# Load image metadata
with open('preprocessed_data/image_metadata.json', 'r') as f:
    image_metadata = json.load(f)

print(f"Image training pairs: {image_metadata['train_count']}")
print(f"Image validation pairs: {image_metadata['val_count']}")
print(f"Image test pairs: {image_metadata['test_count']}")

# Option 1: Use images for feature extraction only
print("\n" + "="*60)
print("Option 1: Image Feature Extraction Setup")
print("="*60)

print("""
This approach uses a CNN to extract features from satellite images, 
which will then be combined with tabular data for yield prediction.

Workflow:
1. Train a CNN classifier to distinguish agricultural land from other land types
   - Use all 4 categories: agri, barrenland, grassland, urban
   - This helps the CNN learn meaningful features about agricultural land

2. Extract CNN features from agricultural images
   - Use the pre-trained CNN's intermediate layers as feature extractors
   - Extract features for all agricultural images

3. Combine extracted features with tabular data
   - For each tabular sample, randomly assign agricultural image features
   - Or use spatial/temporal matching if metadata allows

4. Train final yield prediction model
   - Input: [Tabular features + CNN image features]
   - Output: Crop yield prediction
""")

# Create a script for CNN classifier training
print("\n" + "="*60)
print("Creating CNN Classifier Training Script")
print("="*60)

cnn_script = '''"""
CNN Classifier for Agricultural Land Classification
This CNN will be used for feature extraction in the hybrid model
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
import numpy as np
import os
import json

# Model architecture
def create_cnn_classifier(input_shape=(256, 256, 3), num_classes=4):
    """
    Create a CNN for classifying land types
    The intermediate layers will be used for feature extraction
    """
    
    # Input branches for S1 and S2
    input_s1 = layers.Input(shape=(256, 256, 1), name='s1_input')  # SAR
    input_s2 = layers.Input(shape=(256, 256, 3), name='s2_input')  # Optical
    
    # S1 branch (SAR)
    s1 = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_s1)
    s1 = layers.MaxPooling2D((2, 2))(s1)
    s1 = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(s1)
    s1 = layers.MaxPooling2D((2, 2))(s1)
    
    # S2 branch (Optical)
    s2 = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_s2)
    s2 = layers.MaxPooling2D((2, 2))(s2)
    s2 = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(input_s2)
    s2 = layers.MaxPooling2D((2, 2))(s2)
    
    # Concatenate both branches
    merged = layers.Concatenate()([s1, s2])
    
    # Shared layers
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(merged)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Conv2D(256, (3, 3), activation='relu', padding='same')(x)
    x = layers.MaxPooling2D((2, 2))(x)
    
    # Feature extraction layer (will be used for hybrid model)
    x = layers.GlobalAveragePooling2D()(x)
    features = layers.Dense(512, activation='relu', name='feature_layer')(x)
    x = layers.Dropout(0.5)(features)
    
    # Classification layer
    outputs = layers.Dense(num_classes, activation='softmax', name='classification')(x)
    
    model = models.Model(inputs=[input_s1, input_s2], outputs=outputs)
    
    return model

# Feature extractor (uses intermediate layer)
def create_feature_extractor(classifier_model):
    """
    Extract features from the 'feature_layer' for hybrid model
    """
    feature_model = models.Model(
        inputs=classifier_model.inputs,
        outputs=classifier_model.get_layer('feature_layer').output
    )
    return feature_model

if __name__ == "__main__":
    # Create and compile model
    model = create_cnn_classifier()
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    print("CNN Classifier Model Summary:")
    model.summary()
    
    # Save model architecture
    model.save('preprocessed_data/cnn_classifier_architecture.h5')
    print("\\nModel architecture saved to: preprocessed_data/cnn_classifier_architecture.h5")
'''

with open('cnn_classifier.py', 'w') as f:
    f.write(cnn_script)

print("Created: cnn_classifier.py")

# Create hybrid model data loader
print("\n" + "="*60)
print("Creating Hybrid Model Data Preparation Script")
print("="*60)

hybrid_script = '''"""
Hybrid Model Data Preparation
Combines tabular features with CNN-extracted image features
"""

import numpy as np
import pandas as pd
import pickle
import json
import os
from tensorflow import keras

class HybridDataGenerator:
    """
    Generator that combines tabular and image features for yield prediction
    """
    
    def __init__(self, tabular_data, image_metadata, feature_extractor=None, batch_size=32):
        self.tabular_data = tabular_data
        self.image_metadata = image_metadata
        self.feature_extractor = feature_extractor
        self.batch_size = batch_size
        
    def generate_batch(self, split='train'):
        """
        Generate batches combining tabular and image features
        
        Strategy: For each tabular sample, randomly select an agricultural image
        and extract its features using the CNN feature extractor
        """
        
        # Load tabular data
        X_tabular = pd.read_csv(f'preprocessed_data/X_{split}_tabular.csv')
        y = pd.read_csv(f'preprocessed_data/y_{split}_tabular.csv').values
        
        # Get image list
        image_data = self.image_metadata[split]
        
        num_samples = len(X_tabular)
        indices = np.arange(num_samples)
        np.random.shuffle(indices)
        
        for start_idx in range(0, num_samples, self.batch_size):
            batch_indices = indices[start_idx:start_idx + self.batch_size]
            
            # Get tabular features
            batch_tabular = X_tabular.iloc[batch_indices].values
            batch_y = y[batch_indices]
            
            # Get random image features for each sample
            batch_image_features = []
            for _ in batch_indices:
                # Randomly select an agricultural image
                img_idx = np.random.randint(0, len(image_data))
                img_info = image_data[img_idx]
                
                # Load images
                s1_img = np.load(img_info['s1_normalized_path'])
                s2_img = np.load(img_info['s2_normalized_path'])
                
                # Add channel dimension to S1 if needed
                if len(s1_img.shape) == 2:
                    s1_img = np.expand_dims(s1_img, axis=-1)
                
                # Extract features using CNN
                if self.feature_extractor is not None:
                    s1_batch = np.expand_dims(s1_img, axis=0)
                    s2_batch = np.expand_dims(s2_img, axis=0)
                    img_features = self.feature_extractor.predict([s1_batch, s2_batch], verbose=0)
                    batch_image_features.append(img_features[0])
                else:
                    # If no feature extractor, use dummy features
                    batch_image_features.append(np.zeros(512))
            
            batch_image_features = np.array(batch_image_features)
            
            # Combine tabular and image features
            batch_combined = np.concatenate([batch_tabular, batch_image_features], axis=1)
            
            yield batch_combined, batch_y

# Example usage
if __name__ == "__main__":
    print("Hybrid Data Generator Example")
    print("="*60)
    
    # Load image metadata
    with open('preprocessed_data/image_metadata.json', 'r') as f:
        image_metadata = json.load(f)
    
    # Create generator (without feature extractor for now)
    generator = HybridDataGenerator(
        tabular_data=None,
        image_metadata=image_metadata,
        feature_extractor=None,
        batch_size=32
    )
    
    print("Hybrid data generator created successfully!")
    print("\\nNext steps:")
    print("1. Train CNN classifier on all land types")
    print("2. Create feature extractor from trained CNN")
    print("3. Use HybridDataGenerator to combine features")
    print("4. Train final yield prediction model")
'''

with open('hybrid_data_preparation.py', 'w') as f:
    f.write(hybrid_script)

print("Created: hybrid_data_preparation.py")

# Create comprehensive documentation
print("\n" + "="*60)
print("Creating Integration Documentation")
print("="*60)

documentation = '''# Hybrid Model Integration Guide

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
'''

with open('HYBRID_MODEL_GUIDE.md', 'w', encoding='utf-8') as f:
    f.write(documentation)

print("Created: HYBRID_MODEL_GUIDE.md")

# Save linking configuration
print("\n" + "="*60)
print("Saving Linking Configuration")
print("="*60)

linking_config = {
    'approach': 'Option 1 - Feature Extraction',
    'tabular_data': {
        'train_samples': len(X_train_tabular),
        'features': X_train_tabular.shape[1],
        'target': 'Yield'
    },
    'image_data': {
        'train_pairs': image_metadata['train_count'],
        'feature_dimension': 512,
        'extraction_method': 'CNN intermediate layer'
    },
    'hybrid_features': {
        'total_dimension': X_train_tabular.shape[1] + 512,
        'composition': {
            'tabular_features': X_train_tabular.shape[1],
            'image_features': 512
        }
    },
    'workflow_steps': [
        '1. Train CNN classifier on all land types',
        '2. Extract 512-dim features from agricultural images',
        '3. Combine with tabular features',
        '4. Train yield prediction model'
    ]
}

with open('preprocessed_data/linking_config.json', 'w') as f:
    json.dump(linking_config, f, indent=2)

print("\nAll integration files created!")
print("Files:")
print("  - cnn_classifier.py")
print("  - hybrid_data_preparation.py")
print("  - HYBRID_MODEL_GUIDE.md")
print("  - preprocessed_data/linking_config.json")

print("\n" + "="*60)
print("DATA LINKING SETUP COMPLETED!")
print("="*60)

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"""
Tabular Data:
  - Training: {len(X_train_tabular)} samples
  - Features: {X_train_tabular.shape[1]}
  
Image Data:
  - Training pairs: {image_metadata['train_count']}
  - Feature dimension: 512 (from CNN)
  
Hybrid Model:
  - Total features: {X_train_tabular.shape[1] + 512}
  - Approach: CNN feature extraction + Tabular data
  
Next Steps:
  1. Run: python cnn_classifier.py (to create CNN architecture)
  2. Train CNN on all land types (agri, barrenland, grassland, urban)
  3. Use trained CNN for feature extraction
  4. Combine features and train yield prediction model
  
See HYBRID_MODEL_GUIDE.md for detailed instructions.
""")