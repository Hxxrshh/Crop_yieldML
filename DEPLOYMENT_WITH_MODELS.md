# 🚀 Complete Deployment Guide with Models

## Problem: Deployment Needs Trained Models

You're right! For deployment platforms (Heroku, Render, Railway, etc.), the trained model files **must be available** for the app to work.

---

## ✅ **Solution 1: Git LFS (RECOMMENDED)**

Git Large File Storage allows you to store large files in GitHub properly.

### **Step 1: Install Git LFS**

**Windows:**
1. Download from: https://git-lfs.github.com/
2. Run installer
3. Verify: `git lfs version`

**Mac:**
```bash
brew install git-lfs
```

**Linux:**
```bash
sudo apt-get install git-lfs  # Ubuntu/Debian
```

### **Step 2: Initialize Git LFS**

```powershell
cd d:\sih2

# Initialize Git LFS
git lfs install

# This creates .gitattributes file (already created for you)
```

### **Step 3: Track Large Files**

```powershell
# Track model files
git lfs track "models/*.pkl"
git lfs track "preprocessed_data/*.pkl"
git lfs track "*.pkl"

# Verify tracking
git lfs track
```

### **Step 4: Add and Commit**

```powershell
# Add .gitattributes
git add .gitattributes

# Add all files (models will be tracked by LFS)
git add .

# Commit
git commit -m "Add models with Git LFS"

# Push to GitHub
git push origin main
```

### **Step 5: Verify on GitHub**

1. Go to your GitHub repository
2. Navigate to `models/best_tabular_model.pkl`
3. You should see "Stored with Git LFS" label
4. File will be ~100 MB (LFS handles it)

### **GitHub LFS Limits:**

- **Free**: 1 GB storage, 1 GB bandwidth/month
- **Paid**: $5/month for 50 GB storage, 50 GB bandwidth
- **Your models**: ~100-150 MB (well within free tier!)

---

## ✅ **Solution 2: Hybrid Approach (GitHub + External Storage)**

Keep code in GitHub, models in cloud storage, download during deployment.

### **Step 1: Upload Models to Cloud Storage**

**Option A: Google Drive**
1. Upload `models/` folder to Google Drive
2. Get shareable link
3. Use `gdown` to download during deployment

**Option B: Dropbox**
1. Upload to Dropbox
2. Get direct download link

**Option C: AWS S3 / Google Cloud Storage**
1. Upload to S3 bucket
2. Make publicly accessible
3. Use boto3 to download

### **Step 2: Create Download Script**

Create `download_models.py`:

```python
import os
import requests
from pathlib import Path

def download_file(url, destination):
    """Download file from URL"""
    print(f"Downloading {destination}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    
    with open(destination, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    print(f"✅ Downloaded {destination}")

def download_models():
    """Download all required model files"""
    
    # Check if models already exist
    if os.path.exists('models/best_tabular_model.pkl'):
        print("✅ Models already exist, skipping download")
        return
    
    print("📥 Downloading model files...")
    
    # Google Drive links (replace with your actual links)
    MODEL_FILES = {
        'models/best_tabular_model.pkl': 'YOUR_GOOGLE_DRIVE_LINK_1',
        'models/feature_importance.csv': 'YOUR_GOOGLE_DRIVE_LINK_2',
        'preprocessed_data/scaler.pkl': 'YOUR_GOOGLE_DRIVE_LINK_3',
        'preprocessed_data/label_encoders.pkl': 'YOUR_GOOGLE_DRIVE_LINK_4',
        'preprocessed_data/feature_names.txt': 'YOUR_GOOGLE_DRIVE_LINK_5',
    }
    
    for destination, url in MODEL_FILES.items():
        try:
            download_file(url, destination)
        except Exception as e:
            print(f"❌ Failed to download {destination}: {e}")
            raise

if __name__ == "__main__":
    download_models()
    print("\n🎉 All models downloaded successfully!")
```

### **Step 3: Update Requirements**

Add to `requirements.txt`:
```
requests>=2.31.0
gdown>=4.7.1  # For Google Drive downloads
```

### **Step 4: Modify Startup**

Update your deployment to run download script first:

**For Heroku** - Create `Procfile`:
```
web: python download_models.py && uvicorn api:app --host 0.0.0.0 --port $PORT
```

**For Render** - In `render.yaml`:
```yaml
services:
  - type: web
    name: crop-yield-api
    env: python
    buildCommand: pip install -r requirements.txt && python download_models.py
    startCommand: uvicorn api:app --host 0.0.0.0 --port $PORT
```

---

## ✅ **Solution 3: Include Models in Git (Small Models Only)**

If your models are <100 MB total, you can include them directly.

### **Step 1: Update .gitignore**

Comment out model exclusions:

```gitignore
# Allow small models in Git
# models/*.pkl
# preprocessed_data/*.pkl
```

### **Step 2: Add and Commit**

```powershell
git add models/best_tabular_model.pkl
git add preprocessed_data/scaler.pkl
git add preprocessed_data/label_encoders.pkl
git add preprocessed_data/feature_names.txt
git commit -m "Add trained models for deployment"
git push
```

**⚠️ Warning**: GitHub has a 100 MB file size limit. If any file exceeds this, use Solution 1 or 2.

---

## 🎯 **RECOMMENDED APPROACH FOR YOU**

Based on your project:

### **Use Git LFS (Solution 1)** ✅

**Why?**
- Your models are ~100-150 MB (perfect for LFS)
- Free tier is sufficient
- Automatic deployment
- No external dependencies
- Professional approach

**Steps:**

```powershell
# 1. Install Git LFS
# Download from: https://git-lfs.github.com/

# 2. Initialize in your repo
cd d:\sih2
git lfs install

# 3. .gitattributes already created, just add it
git add .gitattributes

# 4. Add all files (models will use LFS automatically)
git add .

# 5. Commit and push
git commit -m "Add project with models (Git LFS)"
git push origin main
```

---

## 🚀 **Deployment to Different Platforms**

### **1. Heroku**

**Procfile**:
```
web: uvicorn api:app --host 0.0.0.0 --port $PORT
```

**For Dashboard**:
```
web: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

**Deploy:**
```bash
heroku create crop-yield-api
git push heroku main
```

### **2. Render**

**render.yaml**:
```yaml
services:
  - type: web
    name: crop-yield-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn api:app --host 0.0.0.0 --port $PORT
```

Deploy: Connect GitHub repo in Render dashboard

### **3. Railway**

1. Connect GitHub repo
2. Railway auto-detects Python
3. Set start command: `uvicorn api:app --host 0.0.0.0 --port $PORT`

### **4. Streamlit Cloud (For Dashboard)**

1. Go to https://share.streamlit.io/
2. Connect GitHub repo
3. Select `app.py` as main file
4. Deploy!

**Note**: Streamlit Cloud supports Git LFS automatically ✅

---

## 📦 **Model Files You Need for Deployment**

### **Essential Files** (Must have):
```
models/
├── best_tabular_model.pkl      (~100 MB) ✅ REQUIRED
├── feature_importance.csv      (~5 KB)

preprocessed_data/
├── scaler.pkl                  (~10 KB) ✅ REQUIRED
├── label_encoders.pkl          (~50 KB) ✅ REQUIRED
└── feature_names.txt           (~2 KB) ✅ REQUIRED
```

**Total**: ~100 MB

### **Optional Files** (Nice to have):
```
models/
├── model_comparison.csv
├── model_comparison.png
└── feature_importance.png
```

---

## 🔍 **Verify Git LFS is Working**

```powershell
# Check LFS status
git lfs status

# List tracked files
git lfs ls-files

# Should show:
# best_tabular_model.pkl
# scaler.pkl
# label_encoders.pkl
```

---

## ⚠️ **Common Issues & Solutions**

### **Issue 1: Git LFS not installed**
```
Error: git-lfs filter not found
```

**Solution:**
```bash
git lfs install
git lfs track "*.pkl"
git add .gitattributes
```

### **Issue 2: File too large for GitHub**
```
Error: File size exceeds 100 MB
```

**Solution**: Use Git LFS (files can be up to 2 GB with LFS)

### **Issue 3: LFS bandwidth exceeded**
```
Error: LFS bandwidth limit exceeded
```

**Solution**: 
- Wait until next month (resets monthly)
- Or upgrade to paid plan ($5/month)

### **Issue 4: Models not downloading on deployment**
```
Error: model file not found
```

**Solution**:
- Ensure Git LFS is enabled on deployment platform
- Or use download script (Solution 2)

---

## 📊 **Cost Comparison**

| Solution | Cost | Complexity | Best For |
|----------|------|------------|----------|
| **Git LFS** | Free (1GB) | Low | Most projects ✅ |
| **External Storage + Script** | Free | Medium | Very large models |
| **Direct in Git** | Free | Very Low | Models <100MB |
| **S3/Cloud Storage** | $0.02/GB | High | Production scale |

---

## 🎯 **Your Action Plan**

### **Right Now:**

```powershell
# 1. Install Git LFS
# Download: https://git-lfs.github.com/

# 2. Initialize
cd d:\sih2
git lfs install

# 3. .gitattributes is already created, commit it
git add .gitattributes .gitignore

# 4. Add everything (models will use LFS)
git add .

# 5. Commit
git commit -m "Initial commit with models (Git LFS)"

# 6. Create GitHub repo and push
git remote add origin https://github.com/YOUR_USERNAME/crop-yield-prediction.git
git branch -M main
git push -u origin main
```

### **Expected Result:**

✅ Models uploaded to GitHub with LFS  
✅ Repository size appears small  
✅ Deployment platforms can access models  
✅ Everything works automatically  

---

## 🎉 **Summary**

**Problem**: Trained models needed for deployment  
**Solution**: Use Git LFS to store large files in GitHub  
**Result**: Full deployment with models included  

**Benefits:**
- ✅ Single repository contains everything
- ✅ Automatic deployment to any platform
- ✅ Free for your model sizes
- ✅ Professional approach
- ✅ Version control for models

---

## 📞 **Need Help?**

If you encounter issues:
1. Check if Git LFS is installed: `git lfs version`
2. Verify tracking: `git lfs ls-files`
3. Check GitHub repo shows "Stored with Git LFS"

**Ready to deploy! 🚀**
