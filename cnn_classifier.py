"""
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
    print("\nModel architecture saved to: preprocessed_data/cnn_classifier_architecture.h5")
