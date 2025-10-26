"""
Part A: Preprocess Tabular Data (crop_yield.csv)
This script performs all preprocessing steps for the crop yield dataset
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
import os

# Create output directory for preprocessed data
os.makedirs('preprocessed_data', exist_ok=True)

# Load the dataset
print("="*60)
print("PART A: TABULAR DATA PREPROCESSING")
print("="*60)

df = pd.read_csv('datasets/crop_yield.csv')
print(f"\nOriginal dataset shape: {df.shape}")

# Step 1: Filter rice and wheat only
print("\n" + "="*60)
print("Step 1: Filtering Rice and Wheat")
print("="*60)
df_filtered = df[df['Crop'].isin(['Rice', 'Wheat'])].copy()
print(f"Filtered dataset shape: {df_filtered.shape}")
print(f"Rice entries: {len(df_filtered[df_filtered['Crop'] == 'Rice'])}")
print(f"Wheat entries: {len(df_filtered[df_filtered['Crop'] == 'Wheat'])}")

# Step 2: Handle outliers using IQR method
print("\n" + "="*60)
print("Step 2: Handling Outliers (IQR Method)")
print("="*60)

def handle_outliers_iqr(df, columns, method='cap'):
    """
    Handle outliers using IQR method
    method: 'cap' (capping) or 'remove' (removal)
    """
    df_processed = df.copy()
    outlier_info = {}
    
    for col in columns:
        Q1 = df_processed[col].quantile(0.25)
        Q3 = df_processed[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # Count outliers
        outliers_count = len(df_processed[(df_processed[col] < lower_bound) | (df_processed[col] > upper_bound)])
        outlier_info[col] = {
            'count': outliers_count,
            'percentage': (outliers_count / len(df_processed)) * 100,
            'lower_bound': lower_bound,
            'upper_bound': upper_bound
        }
        
        if method == 'cap':
            # Cap outliers
            df_processed[col] = df_processed[col].clip(lower=lower_bound, upper=upper_bound)
            print(f"{col}: Capped {outliers_count} outliers ({outlier_info[col]['percentage']:.2f}%)")
        
    return df_processed, outlier_info

numerical_cols = ['Area', 'Production', 'Annual_Rainfall', 'Fertilizer', 'Pesticide', 'Yield']
df_filtered, outlier_info = handle_outliers_iqr(df_filtered, numerical_cols, method='cap')

# Step 3: Feature Engineering
print("\n" + "="*60)
print("Step 3: Feature Engineering")
print("="*60)

# Create derived features
df_filtered['Fertilizer_per_Hectare'] = df_filtered['Fertilizer'] / (df_filtered['Area'] + 1e-6)
df_filtered['Pesticide_per_Hectare'] = df_filtered['Pesticide'] / (df_filtered['Area'] + 1e-6)
df_filtered['Production_Efficiency'] = df_filtered['Production'] / (df_filtered['Fertilizer'] + 1e-6)
df_filtered['Rainfall_Fertilizer_Ratio'] = df_filtered['Annual_Rainfall'] / (df_filtered['Fertilizer_per_Hectare'] + 1e-6)
df_filtered['Input_Cost_Index'] = df_filtered['Fertilizer_per_Hectare'] + df_filtered['Pesticide_per_Hectare']

print("Created derived features:")
print("- Fertilizer_per_Hectare")
print("- Pesticide_per_Hectare")
print("- Production_Efficiency")
print("- Rainfall_Fertilizer_Ratio")
print("- Input_Cost_Index")

# Step 4: Encode categorical variables
print("\n" + "="*60)
print("Step 4: Encoding Categorical Variables")
print("="*60)

# Label Encoding for ordinal features
label_encoders = {}

# Encode Crop (Rice/Wheat)
le_crop = LabelEncoder()
df_filtered['Crop_Encoded'] = le_crop.fit_transform(df_filtered['Crop'])
label_encoders['Crop'] = le_crop
print(f"Crop encoding: {dict(zip(le_crop.classes_, le_crop.transform(le_crop.classes_)))}")

# One-hot encoding for Season
season_dummies = pd.get_dummies(df_filtered['Season'], prefix='Season')
df_filtered = pd.concat([df_filtered, season_dummies], axis=1)
print(f"Season one-hot encoding created: {list(season_dummies.columns)}")

# One-hot encoding for State
state_dummies = pd.get_dummies(df_filtered['State'], prefix='State')
df_filtered = pd.concat([df_filtered, state_dummies], axis=1)
print(f"State one-hot encoding created: {len(state_dummies.columns)} state columns")

# Step 5: Normalize/scale numerical features
print("\n" + "="*60)
print("Step 5: Normalizing Numerical Features")
print("="*60)

# Select features for scaling
numerical_features = ['Area', 'Production', 'Annual_Rainfall', 'Fertilizer', 'Pesticide',
                      'Fertilizer_per_Hectare', 'Pesticide_per_Hectare', 
                      'Production_Efficiency', 'Rainfall_Fertilizer_Ratio', 'Input_Cost_Index',
                      'Crop_Year']

# Initialize scaler
scaler = StandardScaler()

# Fit and transform numerical features
df_filtered[numerical_features] = scaler.fit_transform(df_filtered[numerical_features])
print(f"Normalized {len(numerical_features)} numerical features using StandardScaler")

# Step 6: Prepare final dataset
print("\n" + "="*60)
print("Step 6: Preparing Final Dataset")
print("="*60)

# Select features for modeling (excluding original categorical columns and target)
feature_columns = numerical_features + ['Crop_Encoded'] + list(season_dummies.columns) + list(state_dummies.columns)
X = df_filtered[feature_columns]
y = df_filtered['Yield']

print(f"Final feature set shape: {X.shape}")
print(f"Target variable shape: {y.shape}")

# Step 7: Split data (70% train, 15% validation, 15% test)
print("\n" + "="*60)
print("Step 7: Splitting Data")
print("="*60)

# First split: 70% train, 30% temp
X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.30, random_state=42, stratify=df_filtered['Crop'])

# Second split: 15% validation, 15% test (from the 30% temp)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.50, random_state=42, stratify=df_filtered.loc[X_temp.index, 'Crop'])

print(f"Training set: {X_train.shape[0]} samples ({(X_train.shape[0]/len(X))*100:.1f}%)")
print(f"Validation set: {X_val.shape[0]} samples ({(X_val.shape[0]/len(X))*100:.1f}%)")
print(f"Test set: {X_test.shape[0]} samples ({(X_test.shape[0]/len(X))*100:.1f}%)")

# Save preprocessed data
print("\n" + "="*60)
print("Saving Preprocessed Data")
print("="*60)

# Save datasets
X_train.to_csv('preprocessed_data/X_train_tabular.csv', index=False)
X_val.to_csv('preprocessed_data/X_val_tabular.csv', index=False)
X_test.to_csv('preprocessed_data/X_test_tabular.csv', index=False)
y_train.to_csv('preprocessed_data/y_train_tabular.csv', index=False, header=['Yield'])
y_val.to_csv('preprocessed_data/y_val_tabular.csv', index=False, header=['Yield'])
y_test.to_csv('preprocessed_data/y_test_tabular.csv', index=False, header=['Yield'])

# Save preprocessors
with open('preprocessed_data/scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)

with open('preprocessed_data/label_encoders.pkl', 'wb') as f:
    pickle.dump(label_encoders, f)

# Save feature names
with open('preprocessed_data/feature_names.txt', 'w') as f:
    f.write('\n'.join(feature_columns))

# Save preprocessing summary
with open('preprocessed_data/preprocessing_summary_tabular.txt', 'w') as f:
    f.write("TABULAR DATA PREPROCESSING SUMMARY\n")
    f.write("="*60 + "\n\n")
    f.write(f"Original dataset: {df.shape}\n")
    f.write(f"Filtered (Rice & Wheat): {df_filtered.shape}\n\n")
    f.write(f"Outliers handled (IQR capping):\n")
    for col, info in outlier_info.items():
        f.write(f"  - {col}: {info['count']} outliers ({info['percentage']:.2f}%)\n")
    f.write(f"\nDerived features created: 5\n")
    f.write(f"Categorical features encoded:\n")
    f.write(f"  - Crop: Label encoded\n")
    f.write(f"  - Season: One-hot encoded ({len(season_dummies.columns)} columns)\n")
    f.write(f"  - State: One-hot encoded ({len(state_dummies.columns)} columns)\n")
    f.write(f"\nNumerical features normalized: {len(numerical_features)}\n")
    f.write(f"\nFinal feature set: {X.shape[1]} features\n")
    f.write(f"\nData split:\n")
    f.write(f"  - Training: {X_train.shape[0]} samples (70%)\n")
    f.write(f"  - Validation: {X_val.shape[0]} samples (15%)\n")
    f.write(f"  - Test: {X_test.shape[0]} samples (15%)\n")

print("\nAll files saved to 'preprocessed_data/' directory")
print("Files created:")
print("  - X_train_tabular.csv, y_train_tabular.csv")
print("  - X_val_tabular.csv, y_val_tabular.csv")
print("  - X_test_tabular.csv, y_test_tabular.csv")
print("  - scaler.pkl")
print("  - label_encoders.pkl")
print("  - feature_names.txt")
print("  - preprocessing_summary_tabular.txt")

print("\n" + "="*60)
print("TABULAR DATA PREPROCESSING COMPLETED!")
print("="*60)