"""
Part B: Preprocess Image Data (v_2 dataset)
This script performs all preprocessing steps for the agricultural satellite imagery
"""

import os
import numpy as np
from PIL import Image
import pickle
from sklearn.model_selection import train_test_split
import json
from tqdm import tqdm
import cv2

print("="*60)
print("PART B: IMAGE DATA PREPROCESSING")
print("="*60)

# Create output directories
os.makedirs('preprocessed_data/images', exist_ok=True)
os.makedirs('preprocessed_data/images/train', exist_ok=True)
os.makedirs('preprocessed_data/images/val', exist_ok=True)
os.makedirs('preprocessed_data/images/test', exist_ok=True)

# Step 1: Filter agricultural images only
print("\n" + "="*60)
print("Step 1: Filtering Agricultural Images")
print("="*60)

base_path = 'datasets/v_2/agri'
s1_path = os.path.join(base_path, 's1')
s2_path = os.path.join(base_path, 's2')

# Get list of S1 files
s1_files = sorted([f for f in os.listdir(s1_path) if f.endswith('.png')])
print(f"Found {len(s1_files)} S1 (SAR) images")

# Step 2: Pair validation
print("\n" + "="*60)
print("Step 2: Validating S1 and S2 Pairs")
print("="*60)

valid_pairs = []
invalid_pairs = []

for s1_file in s1_files:
    s2_file = s1_file.replace('_s1_', '_s2_')
    s2_full_path = os.path.join(s2_path, s2_file)
    
    if os.path.exists(s2_full_path):
        valid_pairs.append((s1_file, s2_file))
    else:
        invalid_pairs.append(s1_file)

print(f"Valid pairs: {len(valid_pairs)}")
print(f"Invalid pairs: {len(invalid_pairs)}")

if len(invalid_pairs) > 0:
    print(f"Warning: {len(invalid_pairs)} S1 images don't have corresponding S2 images")

# Step 3: Split data (70% train, 15% val, 15% test)
print("\n" + "="*60)
print("Step 3: Splitting Image Data")
print("="*60)

# First split: 70% train, 30% temp
train_pairs, temp_pairs = train_test_split(valid_pairs, test_size=0.30, random_state=42)

# Second split: 15% validation, 15% test
val_pairs, test_pairs = train_test_split(temp_pairs, test_size=0.50, random_state=42)

print(f"Training pairs: {len(train_pairs)} ({(len(train_pairs)/len(valid_pairs))*100:.1f}%)")
print(f"Validation pairs: {len(val_pairs)} ({(len(val_pairs)/len(valid_pairs))*100:.1f}%)")
print(f"Test pairs: {len(test_pairs)} ({(len(test_pairs)/len(valid_pairs))*100:.1f}%)")

# Step 4: Normalize and save images
print("\n" + "="*60)
print("Step 4: Normalizing and Saving Images")
print("="*60)

def normalize_s1_image(img_array):
    """
    Normalize S1 (SAR) images to [-1, 1]
    """
    # Convert to float
    img_float = img_array.astype(np.float32)
    
    # Normalize to [0, 1] first
    img_min = img_float.min()
    img_max = img_float.max()
    
    if img_max - img_min > 0:
        img_normalized = (img_float - img_min) / (img_max - img_min)
    else:
        img_normalized = img_float
    
    # Scale to [-1, 1]
    img_normalized = img_normalized * 2.0 - 1.0
    
    return img_normalized

def normalize_s2_image(img_array):
    """
    Normalize S2 (Optical) images by dividing by 255
    """
    return img_array.astype(np.float32) / 255.0

def augment_image(img):
    """
    Apply random augmentation to an image
    """
    # Random horizontal flip
    if np.random.random() > 0.5:
        img = cv2.flip(img, 1)
    
    # Random vertical flip
    if np.random.random() > 0.5:
        img = cv2.flip(img, 0)
    
    # Random rotation (90, 180, 270 degrees)
    k = int(np.random.choice([0, 1, 2, 3]))  # Fix for int32 overflow
    if k > 0:
        img = cv2.rotate(img, [None, cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180, cv2.ROTATE_90_COUNTERCLOCKWISE][k])
    
    return img

def process_and_save_pairs(pairs, split_name, apply_augmentation=False):
    """
    Process and save image pairs
    """
    processed_data = []
    
    print(f"\nProcessing {split_name} set...")
    for idx, (s1_file, s2_file) in enumerate(tqdm(pairs)):
        try:
            # Load images
            s1_img = np.array(Image.open(os.path.join(s1_path, s1_file)))
            s2_img = np.array(Image.open(os.path.join(s2_path, s2_file)))
            
            # Apply augmentation only to training set
            if apply_augmentation and split_name == 'train':
                # Apply same augmentation to both S1 and S2
                seed = np.random.randint(0, 2**32 - 1)
                np.random.seed(seed)
                s1_img_aug = augment_image(s1_img)
                np.random.seed(seed)
                s2_img_aug = augment_image(s2_img)
                s1_img = s1_img_aug
                s2_img = s2_img_aug
            
            # Normalize images
            s1_normalized = normalize_s1_image(s1_img)
            s2_normalized = normalize_s2_image(s2_img)
            
            # Save normalized images as numpy arrays
            s1_save_path = os.path.join('preprocessed_data/images', split_name, f's1_{idx}.npy')
            s2_save_path = os.path.join('preprocessed_data/images', split_name, f's2_{idx}.npy')
            
            np.save(s1_save_path, s1_normalized)
            np.save(s2_save_path, s2_normalized)
            
            processed_data.append({
                'index': idx,
                's1_file': s1_file,
                's2_file': s2_file,
                's1_normalized_path': s1_save_path,
                's2_normalized_path': s2_save_path,
                's1_shape': s1_normalized.shape,
                's2_shape': s2_normalized.shape,
                's1_min': float(s1_normalized.min()),
                's1_max': float(s1_normalized.max()),
                's2_min': float(s2_normalized.min()),
                's2_max': float(s2_normalized.max())
            })
            
        except Exception as e:
            print(f"Error processing {s1_file}: {str(e)}")
            continue
    
    return processed_data

# Process all splits
train_data = process_and_save_pairs(train_pairs, 'train', apply_augmentation=True)
val_data = process_and_save_pairs(val_pairs, 'val', apply_augmentation=False)
test_data = process_and_save_pairs(test_pairs, 'test', apply_augmentation=False)

# Step 5: Save metadata
print("\n" + "="*60)
print("Step 5: Saving Metadata")
print("="*60)

metadata = {
    'train': train_data,
    'val': val_data,
    'test': test_data,
    'total_pairs': len(valid_pairs),
    'train_count': len(train_data),
    'val_count': len(val_data),
    'test_count': len(test_data),
    'image_size': [256, 256],
    's1_normalization': 'normalized to [-1, 1]',
    's2_normalization': 'normalized to [0, 1] by dividing by 255',
    'augmentation': 'applied to training set (flips and rotations)'
}

with open('preprocessed_data/image_metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)

# Save preprocessing summary
with open('preprocessed_data/preprocessing_summary_images.txt', 'w') as f:
    f.write("IMAGE DATA PREPROCESSING SUMMARY\n")
    f.write("="*60 + "\n\n")
    f.write(f"Source: datasets/v_2/agri/\n")
    f.write(f"Total valid pairs: {len(valid_pairs)}\n\n")
    f.write(f"Data split:\n")
    f.write(f"  - Training: {len(train_data)} pairs (70%)\n")
    f.write(f"  - Validation: {len(val_data)} pairs (15%)\n")
    f.write(f"  - Test: {len(test_data)} pairs (15%)\n\n")
    f.write(f"Image specifications:\n")
    f.write(f"  - Image size: 256x256 pixels\n")
    f.write(f"  - S1 (SAR) normalization: [-1, 1]\n")
    f.write(f"  - S2 (Optical) normalization: [0, 1]\n\n")
    f.write(f"Data augmentation (training only):\n")
    f.write(f"  - Random horizontal flips\n")
    f.write(f"  - Random vertical flips\n")
    f.write(f"  - Random rotations (90°, 180°, 270°)\n\n")
    f.write(f"Output format: NumPy arrays (.npy)\n")
    f.write(f"Output location: preprocessed_data/images/[train|val|test]/\n")

print("\nAll files saved to 'preprocessed_data/images/' directory")
print("Files created:")
print(f"  - preprocessed_data/images/train/ ({len(train_data)*2} files)")
print(f"  - preprocessed_data/images/val/ ({len(val_data)*2} files)")
print(f"  - preprocessed_data/images/test/ ({len(test_data)*2} files)")
print("  - image_metadata.json")
print("  - preprocessing_summary_images.txt")

print("\n" + "="*60)
print("IMAGE DATA PREPROCESSING COMPLETED!")
print("="*60)

# Display sample statistics
print("\nSample Statistics:")
if len(train_data) > 0:
    sample = train_data[0]
    print(f"S1 image range: [{sample['s1_min']:.4f}, {sample['s1_max']:.4f}]")
    print(f"S2 image range: [{sample['s2_min']:.4f}, {sample['s2_max']:.4f}]")
    print(f"S1 shape: {sample['s1_shape']}")
    print(f"S2 shape: {sample['s2_shape']}")