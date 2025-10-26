"""
Training Script - Option 1: Tabular-Only Model
This script trains a baseline model using only the preprocessed tabular data
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge, Lasso
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import pickle
import matplotlib.pyplot as plt
import seaborn as sns

print("="*70)
print("TRAINING: TABULAR-ONLY MODEL")
print("="*70)

# Load preprocessed data
print("\nLoading preprocessed data...")
X_train = pd.read_csv('preprocessed_data/X_train_tabular.csv')
y_train = pd.read_csv('preprocessed_data/y_train_tabular.csv')
X_val = pd.read_csv('preprocessed_data/X_val_tabular.csv')
y_val = pd.read_csv('preprocessed_data/y_val_tabular.csv')
X_test = pd.read_csv('preprocessed_data/X_test_tabular.csv')
y_test = pd.read_csv('preprocessed_data/y_test_tabular.csv')

print(f"Training set: {X_train.shape}")
print(f"Validation set: {X_val.shape}")
print(f"Test set: {X_test.shape}")

# Flatten target arrays
y_train = y_train.values.ravel()
y_val = y_val.values.ravel()
y_test = y_test.values.ravel()

# Define models to train
models = {
    'Random Forest': RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),
    'Gradient Boosting': GradientBoostingRegressor(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.1,
        random_state=42
    ),
    'Ridge Regression': Ridge(alpha=1.0, random_state=42),
    'Lasso Regression': Lasso(alpha=0.1, random_state=42)
}

# Train and evaluate models
print("\n" + "="*70)
print("TRAINING MODELS")
print("="*70)

results = {}

for name, model in models.items():
    print(f"\n{'='*70}")
    print(f"Training: {name}")
    print(f"{'='*70}")
    
    # Train model
    model.fit(X_train, y_train)
    print("✅ Training complete")
    
    # Validation predictions
    y_val_pred = model.predict(X_val)
    val_mae = mean_absolute_error(y_val, y_val_pred)
    val_rmse = np.sqrt(mean_squared_error(y_val, y_val_pred))
    val_r2 = r2_score(y_val, y_val_pred)
    
    # Test predictions
    y_test_pred = model.predict(X_test)
    test_mae = mean_absolute_error(y_test, y_test_pred)
    test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
    test_r2 = r2_score(y_test, y_test_pred)
    
    # Store results
    results[name] = {
        'model': model,
        'val_mae': val_mae,
        'val_rmse': val_rmse,
        'val_r2': val_r2,
        'test_mae': test_mae,
        'test_rmse': test_rmse,
        'test_r2': test_r2,
        'y_val_pred': y_val_pred,
        'y_test_pred': y_test_pred
    }
    
    print(f"\nValidation Metrics:")
    print(f"  MAE:  {val_mae:.4f}")
    print(f"  RMSE: {val_rmse:.4f}")
    print(f"  R²:   {val_r2:.4f}")
    
    print(f"\nTest Metrics:")
    print(f"  MAE:  {test_mae:.4f}")
    print(f"  RMSE: {test_rmse:.4f}")
    print(f"  R²:   {test_r2:.4f}")

# Find best model based on validation MAE
print("\n" + "="*70)
print("MODEL COMPARISON")
print("="*70)

comparison_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Val MAE': [results[m]['val_mae'] for m in results],
    'Val RMSE': [results[m]['val_rmse'] for m in results],
    'Val R²': [results[m]['val_r2'] for m in results],
    'Test MAE': [results[m]['test_mae'] for m in results],
    'Test RMSE': [results[m]['test_rmse'] for m in results],
    'Test R²': [results[m]['test_r2'] for m in results]
})

print("\n", comparison_df.to_string(index=False))

# Identify best model
best_model_name = comparison_df.loc[comparison_df['Val MAE'].idxmin(), 'Model']
best_model = results[best_model_name]['model']

print(f"\n🏆 Best Model: {best_model_name}")
print(f"   Validation MAE: {results[best_model_name]['val_mae']:.4f}")
print(f"   Test MAE: {results[best_model_name]['test_mae']:.4f}")
print(f"   Test R²: {results[best_model_name]['test_r2']:.4f}")

# Save best model
print("\n" + "="*70)
print("SAVING BEST MODEL")
print("="*70)

with open('models/best_tabular_model.pkl', 'wb') as f:
    pickle.dump(best_model, f)
print(f"✅ Best model saved to: models/best_tabular_model.pkl")

# Save all results
with open('models/all_model_results.pkl', 'wb') as f:
    pickle.dump(results, f)
print(f"✅ All results saved to: models/all_model_results.pkl")

# Save comparison dataframe
comparison_df.to_csv('models/model_comparison.csv', index=False)
print(f"✅ Comparison saved to: models/model_comparison.csv")

# Feature importance (for tree-based models)
if best_model_name in ['Random Forest', 'Gradient Boosting']:
    print("\n" + "="*70)
    print("FEATURE IMPORTANCE")
    print("="*70)
    
    # Load feature names
    with open('preprocessed_data/feature_names.txt', 'r') as f:
        feature_names = [line.strip() for line in f.readlines()]
    
    # Get feature importances
    importances = best_model.feature_importances_
    feature_importance_df = pd.DataFrame({
        'Feature': feature_names,
        'Importance': importances
    }).sort_values('Importance', ascending=False)
    
    print("\nTop 15 Most Important Features:")
    print(feature_importance_df.head(15).to_string(index=False))
    
    # Save feature importance
    feature_importance_df.to_csv('models/feature_importance.csv', index=False)
    print(f"\n✅ Feature importance saved to: models/feature_importance.csv")
    
    # Plot feature importance
    plt.figure(figsize=(10, 8))
    top_features = feature_importance_df.head(20)
    plt.barh(range(len(top_features)), top_features['Importance'])
    plt.yticks(range(len(top_features)), top_features['Feature'])
    plt.xlabel('Importance')
    plt.title(f'Top 20 Feature Importances - {best_model_name}')
    plt.tight_layout()
    plt.savefig('models/feature_importance.png', dpi=300, bbox_inches='tight')
    print(f"✅ Feature importance plot saved to: models/feature_importance.png")

# Create prediction plots
print("\n" + "="*70)
print("CREATING VISUALIZATIONS")
print("="*70)

fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# Plot 1: Validation predictions
axes[0, 0].scatter(y_val, results[best_model_name]['y_val_pred'], alpha=0.5)
axes[0, 0].plot([y_val.min(), y_val.max()], [y_val.min(), y_val.max()], 'r--', lw=2)
axes[0, 0].set_xlabel('Actual Yield')
axes[0, 0].set_ylabel('Predicted Yield')
axes[0, 0].set_title(f'Validation Set - {best_model_name}\nR² = {results[best_model_name]["val_r2"]:.4f}')
axes[0, 0].grid(True, alpha=0.3)

# Plot 2: Test predictions
axes[0, 1].scatter(y_test, results[best_model_name]['y_test_pred'], alpha=0.5, color='green')
axes[0, 1].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
axes[0, 1].set_xlabel('Actual Yield')
axes[0, 1].set_ylabel('Predicted Yield')
axes[0, 1].set_title(f'Test Set - {best_model_name}\nR² = {results[best_model_name]["test_r2"]:.4f}')
axes[0, 1].grid(True, alpha=0.3)

# Plot 3: Validation residuals
val_residuals = y_val - results[best_model_name]['y_val_pred']
axes[1, 0].scatter(results[best_model_name]['y_val_pred'], val_residuals, alpha=0.5)
axes[1, 0].axhline(y=0, color='r', linestyle='--', lw=2)
axes[1, 0].set_xlabel('Predicted Yield')
axes[1, 0].set_ylabel('Residuals')
axes[1, 0].set_title('Validation Residuals')
axes[1, 0].grid(True, alpha=0.3)

# Plot 4: Test residuals
test_residuals = y_test - results[best_model_name]['y_test_pred']
axes[1, 1].scatter(results[best_model_name]['y_test_pred'], test_residuals, alpha=0.5, color='green')
axes[1, 1].axhline(y=0, color='r', linestyle='--', lw=2)
axes[1, 1].set_xlabel('Predicted Yield')
axes[1, 1].set_ylabel('Residuals')
axes[1, 1].set_title('Test Residuals')
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('models/prediction_analysis.png', dpi=300, bbox_inches='tight')
print(f"✅ Prediction analysis plot saved to: models/prediction_analysis.png")

# Model comparison bar chart
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

metrics = ['Val MAE', 'Val RMSE', 'Val R²']
for idx, metric in enumerate(metrics):
    comparison_df.plot(x='Model', y=metric, kind='bar', ax=axes[idx], legend=False)
    axes[idx].set_title(metric)
    axes[idx].set_xlabel('')
    axes[idx].tick_params(axis='x', rotation=45)
    axes[idx].grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('models/model_comparison.png', dpi=300, bbox_inches='tight')
print(f"✅ Model comparison plot saved to: models/model_comparison.png")

# Summary report
print("\n" + "="*70)
print("TRAINING SUMMARY")
print("="*70)

summary = f"""
TABULAR-ONLY MODEL TRAINING SUMMARY
{'='*70}

Dataset Statistics:
  - Training samples: {len(X_train)}
  - Validation samples: {len(X_val)}
  - Test samples: {len(X_test)}
  - Number of features: {X_train.shape[1]}

Best Model: {best_model_name}
  Validation Performance:
    - MAE:  {results[best_model_name]['val_mae']:.4f}
    - RMSE: {results[best_model_name]['val_rmse']:.4f}
    - R²:   {results[best_model_name]['val_r2']:.4f}
  
  Test Performance:
    - MAE:  {results[best_model_name]['test_mae']:.4f}
    - RMSE: {results[best_model_name]['test_rmse']:.4f}
    - R²:   {results[best_model_name]['test_r2']:.4f}

All Models Trained:
"""

for name in results:
    summary += f"  - {name}: Val MAE = {results[name]['val_mae']:.4f}, Test MAE = {results[name]['test_mae']:.4f}\n"

summary += f"""
Files Created:
  - models/best_tabular_model.pkl (Best trained model)
  - models/all_model_results.pkl (All results)
  - models/model_comparison.csv (Comparison table)
  - models/feature_importance.csv (Feature importances)
  - models/feature_importance.png (Feature importance plot)
  - models/prediction_analysis.png (Prediction plots)
  - models/model_comparison.png (Model comparison chart)
  - models/training_summary.txt (This summary)

Next Steps:
  1. ✅ Baseline established with tabular-only model
  2. 🖼️ Train CNN classifier on satellite images (all land types)
  3. 🔗 Extract image features and create hybrid model
  4. 🎯 Compare hybrid model with this baseline

Training completed successfully!
{'='*70}
"""

print(summary)

# Save summary
with open('models/training_summary.txt', 'w', encoding='utf-8') as f:
    f.write(summary)

print(f"\n✅ Training summary saved to: models/training_summary.txt")

print("\n" + "="*70)
print("🎉 TRAINING COMPLETED SUCCESSFULLY!")
print("="*70)
print("\nYou can now proceed to:")
print("  1. Review the results in the 'models/' directory")
print("  2. Train the CNN classifier for image features")
print("  3. Build the hybrid model combining both data types")
print("="*70)