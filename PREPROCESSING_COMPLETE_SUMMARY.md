# Data Preprocessing Summary

## Overview
This document summarizes all preprocessing steps performed on both the tabular (crop_yield.csv) and image (v_2) datasets.

---

## Part A: Tabular Data Preprocessing (crop_yield.csv)

### Step 1: Data Filtering
- **Original Dataset**: 19,689 rows × 10 columns
- **Filtered Dataset**: 1,742 rows × 10 columns (Rice and Wheat only)
  - Rice: 1,197 entries (68.7%)
  - Wheat: 545 entries (31.3%)

### Step 2: Outlier Handling (IQR Method with Capping)
| Column | Outliers | Percentage |
|--------|----------|------------|
| Area | 191 | 10.96% |
| Production | 199 | 11.42% |
| Annual_Rainfall | 65 | 3.73% |
| Fertilizer | 192 | 11.02% |
| Pesticide | 189 | 10.85% |
| Yield | 28 | 1.61% |

**Method Used**: IQR Capping (outliers capped to lower/upper bounds rather than removed)

### Step 3: Feature Engineering
Created 5 new derived features:
1. **Fertilizer_per_Hectare**: Fertilizer / Area
2. **Pesticide_per_Hectare**: Pesticide / Area
3. **Production_Efficiency**: Production / Fertilizer
4. **Rainfall_Fertilizer_Ratio**: Annual_Rainfall / Fertilizer_per_Hectare
5. **Input_Cost_Index**: Fertilizer_per_Hectare + Pesticide_per_Hectare

### Step 4: Categorical Encoding
- **Crop**: Label encoded (Rice=0, Wheat=1)
- **Season**: One-hot encoded (6 columns)
  - Autumn, Kharif, Rabi, Summer, Whole Year, Winter
- **State**: One-hot encoded (30 columns)
  - All Indian states where rice/wheat are grown

### Step 5: Numerical Feature Normalization
- **Method**: StandardScaler (zero mean, unit variance)
- **Features Normalized**: 11 numerical features
  - Area, Production, Annual_Rainfall, Fertilizer, Pesticide
  - Fertilizer_per_Hectare, Pesticide_per_Hectare
  - Production_Efficiency, Rainfall_Fertilizer_Ratio, Input_Cost_Index
  - Crop_Year

### Step 6: Data Splitting
- **Training Set**: 1,219 samples (70.0%)
- **Validation Set**: 261 samples (15.0%)
- **Test Set**: 262 samples (15.0%)
- **Stratification**: By crop type to maintain class balance

### Step 7: Output Files
All files saved in `preprocessed_data/`:
- `X_train_tabular.csv`, `y_train_tabular.csv`
- `X_val_tabular.csv`, `y_val_tabular.csv`
- `X_test_tabular.csv`, `y_test_tabular.csv`
- `scaler.pkl` (StandardScaler object)
- `label_encoders.pkl` (Label encoder dictionary)
- `feature_names.txt` (List of all 48 feature names)
- `preprocessing_summary_tabular.txt` (Detailed summary)

**Final Feature Count**: 48 features
- 11 numerical features (normalized)
- 1 encoded crop feature
- 6 season features (one-hot)
- 30 state features (one-hot)

---

## Part B: Image Data Preprocessing (v_2 Dataset)

### Step 1: Data Filtering
- **Source**: Agricultural images only (agri/ folder)
- **Total Valid Pairs**: 4,000 pairs
- **Format**: PNG images (256×256 pixels)

### Step 2: Pair Validation
- **Valid Pairs**: 4,000 (100%)
- **Invalid Pairs**: 0
- All S1 (SAR) images have corresponding S2 (Optical) images

### Step 3: Data Splitting
- **Training Pairs**: ~2,800 (70.0%)
- **Validation Pairs**: 600 (15.0%)
- **Test Pairs**: 600 (15.0%)

### Step 4: Image Normalization

#### S1 (SAR) Images:
- **Normalization**: Scaled to [-1, 1]
- **Process**:
  1. Convert to float32
  2. Normalize to [0, 1]: (img - min) / (max - min)
  3. Scale to [-1, 1]: normalized * 2.0 - 1.0
- **Channels**: Grayscale (1 channel)

#### S2 (Optical) Images:
- **Normalization**: Scaled to [0, 1]
- **Process**: Divide by 255.0
- **Channels**: RGB (3 channels)

### Step 5: Data Augmentation (Training Set Only)
Applied random transformations:
- **Horizontal Flip**: 50% probability
- **Vertical Flip**: 50% probability
- **Rotation**: 90°, 180°, 270° (random)
- **Note**: Same augmentation applied to both S1 and S2 to maintain pairing

### Step 6: Output Format
- **Format**: NumPy arrays (.npy files)
- **Storage**: Preprocessed images saved separately
- **Directory Structure**:
  ```
  preprocessed_data/images/
  ├── train/
  │   ├── s1_0.npy, s1_1.npy, ...
  │   └── s2_0.npy, s2_1.npy, ...
  ├── val/
  │   ├── s1_0.npy, s1_1.npy, ...
  │   └── s2_0.npy, s2_1.npy, ...
  └── test/
      ├── s1_0.npy, s1_1.npy, ...
      └── s2_0.npy, s2_1.npy, ...
  ```

### Step 7: Output Files
- `preprocessed_data/images/train/` (normalized .npy files)
- `preprocessed_data/images/val/` (1,200 files - 600 pairs)
- `preprocessed_data/images/test/` (1,200 files - 600 pairs)
- `image_metadata.json` (Complete metadata for all images)
- `preprocessing_summary_images.txt` (Detailed summary)

---

## Part C: Hybrid Model Integration

### Approach: CNN Feature Extraction + Tabular Data

#### Workflow:

**Stage 1: Train CNN Classifier**
- **Input**: All 4 land types (agri, barrenland, grassland, urban)
- **Purpose**: Learn meaningful features about agricultural land
- **Architecture**: Dual-branch CNN (S1 + S2 inputs)
- **Output**: Land type classification (4 classes)

**Stage 2: Feature Extraction**
- **Model**: Use trained CNN's intermediate layer ('feature_layer')
- **Feature Dimension**: 512-dimensional vectors
- **Apply to**: All agricultural images

**Stage 3: Feature Combination**
- **Tabular Features**: 48 features from preprocessed CSV
- **Image Features**: 512 features from CNN
- **Combined**: 560 total features per sample

**Stage 4: Yield Prediction Model**
- **Input**: Combined features (560-dimensional)
- **Output**: Crop yield (regression)
- **Architecture**: Dense neural network or ensemble model

### Integration Files Created:
1. `cnn_classifier.py` - CNN model architecture for land classification
2. `hybrid_data_preparation.py` - Data generator combining tabular + image features
3. `HYBRID_MODEL_GUIDE.md` - Detailed integration guide
4. `preprocessed_data/linking_config.json` - Configuration metadata

### Linking Strategy:
Since images don't have direct yield labels:
- **Option 1 (Implemented)**: Random pairing of agricultural images with tabular samples
- **Option 2 (Future)**: Spatial/temporal matching if metadata available
  - Match by State, Year, Season
  - Requires geolocation data

---

## Summary Statistics

### Tabular Data
| Split | Samples | Features | Target |
|-------|---------|----------|--------|
| Train | 1,219 | 48 | Yield |
| Validation | 261 | 48 | Yield |
| Test | 262 | 48 | Yield |

### Image Data
| Split | Pairs | S1 Images | S2 Images | Size |
|-------|-------|-----------|-----------|------|
| Train | ~2,800 | ~2,800 | ~2,800 | 256×256 |
| Validation | 600 | 600 | 600 | 256×256 |
| Test | 600 | 600 | 600 | 256×256 |

### Hybrid Model
| Component | Dimension | Description |
|-----------|-----------|-------------|
| Tabular Features | 48 | Preprocessed CSV features |
| Image Features | 512 | CNN-extracted features |
| **Combined** | **560** | **Total input features** |

---

## File Structure

```
d:/sih2/
├── datasets/
│   ├── crop_yield.csv
│   └── v_2/
│       ├── agri/ (s1 & s2 folders)
│       ├── barrenland/
│       ├── grassland/
│       └── urban/
│
├── preprocessed_data/
│   ├── X_train_tabular.csv
│   ├── X_val_tabular.csv
│   ├── X_test_tabular.csv
│   ├── y_train_tabular.csv
│   ├── y_val_tabular.csv
│   ├── y_test_tabular.csv
│   ├── scaler.pkl
│   ├── label_encoders.pkl
│   ├── feature_names.txt
│   ├── preprocessing_summary_tabular.txt
│   ├── preprocessing_summary_images.txt
│   ├── image_metadata.json
│   ├── linking_config.json
│   └── images/
│       ├── train/ (normalized .npy files)
│       ├── val/ (normalized .npy files)
│       └── test/ (normalized .npy files)
│
├── preprocess_tabular.py
├── preprocess_images.py
├── link_datasets.py
├── cnn_classifier.py
├── hybrid_data_preparation.py
├── HYBRID_MODEL_GUIDE.md
└── PREPROCESSING_COMPLETE_SUMMARY.md (this file)
```

---

## Next Steps

1. **Train CNN Classifier**:
   ```python
   python cnn_classifier.py
   # Then train on all 4 land types
   ```

2. **Extract Image Features**:
   ```python
   # Use trained CNN to extract 512-dim features
   # from agricultural images
   ```

3. **Train Hybrid Model**:
   ```python
   # Combine tabular (48) + image (512) features
   # Train regression model for yield prediction
   ```

4. **Evaluate**:
   ```python
   # Test on held-out test sets
   # Compare with tabular-only baseline
   ```

---

## Key Achievements

✅ Filtered rice and wheat data (1,742 samples)
✅ Handled outliers using IQR capping
✅ Created 5 meaningful derived features
✅ Encoded categorical variables (Season, State, Crop)
✅ Normalized all numerical features
✅ Split data with stratification (70-15-15)
✅ Validated 4,000 S1-S2 image pairs
✅ Normalized images (S1: [-1,1], S2: [0,1])
✅ Applied data augmentation to training images
✅ Created hybrid model integration framework
✅ Generated comprehensive documentation

---

## Notes

- **No missing values** in tabular data
- **100% valid pairs** in image data
- **Stratified splits** maintain class balance
- **Augmentation** applied only to training set
- **Feature extraction** approach chosen due to lack of direct image-yield labels
- All preprocessing parameters saved for reproducibility

---

*Generated on: October 17, 2025*