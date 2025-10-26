"""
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
    print("\nNext steps:")
    print("1. Train CNN classifier on all land types")
    print("2. Create feature extractor from trained CNN")
    print("3. Use HybridDataGenerator to combine features")
    print("4. Train final yield prediction model")
