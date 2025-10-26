# Dataset Documentation

This workspace contains two main datasets:

## 1. v_2 Dataset: Satellite Imagery

### Structure Overview
The v_2 dataset contains paired satellite imagery from Sentinel-1 (S1) and Sentinel-2 (S2) satellites, organized by land type categories.

### Key Characteristics
- **Image Format**: PNG
- **Image Dimensions**: 256x256 pixels
- **File Naming Convention**: `ROIs[year]_[season]_s[satellite#]_[identifier]_p[patch#].png`
  - Example: `ROIs1868_summer_s1_59_p10.png`
- **Image Types**:
  - **Sentinel-1 (S1)**: SAR (Synthetic Aperture Radar) imagery - grayscale
  - **Sentinel-2 (S2)**: Optical/multispectral imagery - RGB
  
### Organization
The dataset is organized hierarchically:
```
v_2/
  ├── agri/            # Agricultural land
  │   ├── s1/          # Sentinel-1 imagery (4,000 images)
  │   └── s2/          # Sentinel-2 imagery (4,000 images)
  ├── barrenland/      # Barren land
  │   ├── s1/          # Sentinel-1 imagery (4,000 images)
  │   └── s2/          # Sentinel-2 imagery (4,000 images)
  ├── grassland/       # Grassland
  │   ├── s1/          # Sentinel-1 imagery (4,000 images)
  │   └── s2/          # Sentinel-2 imagery (4,000 images)
  └── urban/           # Urban areas
      ├── s1/          # Sentinel-1 imagery (4,000 images)
      └── s2/          # Sentinel-2 imagery (4,000 images)
```

### Image Pairing
- Each S1 image has a corresponding S2 image with the same filename pattern (only the satellite identifier differs)
- Example pair:
  - S1: `ROIs1868_summer_s1_59_p10.png`
  - S2: `ROIs1868_summer_s2_59_p10.png`

### Visualization Analysis
- **Alignment**: The S1 and S2 image pairs are properly aligned and correspond to the same geographic locations
- **Visual Characteristics**:
  - **S1 (SAR) images**: Grayscale representation showing radar backscatter intensity
  - **S2 (Optical) images**: Natural color/RGB representation of the same areas
- **Comparison**: While the S1 images provide all-weather imaging capability with unique radar signatures of surface features, the S2 images show natural color and spectral information useful for vegetation analysis
- **Seasonal Information**: Filenames include season indicators (summer, spring, etc.), suggesting data collection across different times of year

### Total Data Summary
- **Total Categories**: 4 (agri, barrenland, grassland, urban)
- **Total Image Pairs**: 16,000 pairs (4,000 per category)
- **Total Individual Images**: 32,000 (16,000 S1 + 16,000 S2)

## 2. crop_yield.csv Dataset

### Structure
This CSV file contains agricultural crop yield data with the following columns:
- Crop: Type of crop cultivated
- Crop_Year: Year of cultivation (1997-2020)
- Season: Growing season (Kharif, Rabi, Whole Year, etc.)
- State: Indian state where the crop was grown
- Area: Cultivation area in hectares
- Production: Total production in tonnes
- Annual_Rainfall: Annual rainfall in mm
- Fertilizer: Amount of fertilizer used
- Pesticide: Amount of pesticide used
- Yield: Crop yield (Production/Area)

### Dataset Overview
- **Size**: 19,689 rows × 10 columns
- **Time Period**: 1997 to 2020 (24 years)
- **Geographic Coverage**: 30 Indian states/territories
- **Crop Diversity**: 55 different crop types
- **Seasons**: Kharif, Rabi, Whole Year, Summer, Winter, Autumn

### Data Quality
- **Missing Values**: No missing values found in the dataset
- **Outliers**: Detected outliers in key numerical columns:
  - Production: 17.13% of data
  - Yield: 15.57% of data
  - Annual_Rainfall: 7.76% of data
  - Fertilizer: 15.71% of data
  - Pesticide: 15.42% of data

### Rice and Wheat Analysis
- **Rice**:
  - 1,197 entries across different states and years
  - Average yield: 2.22 tonnes/hectare
  - Average annual rainfall: 1,668.58 mm
  - Yield range: 0.02 to 8.78 tonnes/hectare

- **Wheat**:
  - 545 entries across different states and years
  - Average yield: 2.01 tonnes/hectare
  - Average annual rainfall: 1,451.32 mm
  - Yield range: 0.00 to 5.07 tonnes/hectare

### Basic Statistics
```
           Crop_Year        Area   Production  Annual_Rainfall    Fertilizer     Pesticide        Yield
count  19689.000000  19689.000000  1.969e+04     19689.000000  19689.000000  19689.000000  19689.000000
mean    2009.127584    116.463697  3.401e+05      1485.962255    1.109e+07     3.613e+04     79.954009
std        6.498099    376.757467  2.259e+06       787.201006    3.551e+07     1.156e+05    878.306193
min     1997.000000      0.100000  0.000e+00       301.300000    9.517e+03     3.100e+01      0.000000
25%     2004.000000      4.700000  3.880e+03       934.700000    4.471e+05     1.457e+03      0.600000
50%     2010.000000     25.500000  2.318e+04      1320.400000    2.427e+06     7.904e+03      1.030000
75%     2015.000000     88.900000  1.527e+05      1787.600000    8.460e+06     2.756e+04      2.388889
max     2020.000000  10931.000000  5.186e+07      6552.700000    1.041e+09     3.387e+08  21105.000000
```

The data includes information about different crops, their production metrics, environmental factors, and agricultural inputs that affect yield, providing a comprehensive dataset for agricultural analysis and modeling.

---

## Data Preprocessing Status

### ✅ Preprocessing Completed!

All preprocessing steps have been successfully completed for both datasets. See [PREPROCESSING_COMPLETE_SUMMARY.md](PREPROCESSING_COMPLETE_SUMMARY.md) for full details.

#### Part A: Tabular Data (crop_yield.csv)
- ✅ Filtered rice and wheat only (1,742 samples)
- ✅ Outliers handled using IQR capping method
- ✅ Feature engineering: Created 5 derived features
- ✅ Categorical encoding: Season (one-hot), State (one-hot), Crop (label)
- ✅ Numerical normalization: StandardScaler applied
- ✅ Data split: 70% train, 15% validation, 15% test
- 📁 Output: `preprocessed_data/X_[train|val|test]_tabular.csv` + supporting files

#### Part B: Image Data (v_2 dataset)
- ✅ Filtered agricultural images only (4,000 pairs)
- ✅ Pair validation: 100% valid S1-S2 pairs
- ✅ Image normalization:
  - S1 (SAR): [-1, 1]
  - S2 (Optical): [0, 1]
- ✅ Data augmentation: Random flips and rotations (training only)
- ✅ Data split: 70% train, 15% validation, 15% test
- 📁 Output: `preprocessed_data/images/[train|val|test]/`

#### Part C: Hybrid Model Integration
- ✅ CNN classifier architecture created
- ✅ Feature extraction framework prepared
- ✅ Data generator for combining tabular + image features
- 📄 Guide: See [HYBRID_MODEL_GUIDE.md](HYBRID_MODEL_GUIDE.md)

### Preprocessing Scripts
- `preprocess_tabular.py` - Tabular data preprocessing
- `preprocess_images.py` - Image data preprocessing
- `link_datasets.py` - Dataset integration setup
- `cnn_classifier.py` - CNN model for feature extraction
- `hybrid_data_preparation.py` - Hybrid data generator

### Final Feature Dimensions
- **Tabular Features**: 48 (after encoding and engineering)
- **Image Features**: 512 (from CNN feature extraction)
- **Hybrid Model Input**: 560 total features