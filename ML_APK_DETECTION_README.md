# APK Mod Detection - Machine Learning System

A comprehensive machine learning system for detecting modded APK files versus original ones. This system builds upon your existing AppShield agent and adds advanced ML capabilities for better detection accuracy.

## 🚀 Features

- **Comprehensive Feature Extraction**: Extracts 50+ features from APK files including:
  - File metadata (size, hashes, fuzzy hashing)
  - APK structure (permissions, activities, services)
  - Certificate information
  - Suspicious patterns and obfuscation detection
  - Filename analysis

- **Multiple ML Models**: Trains and compares multiple algorithms:
  - Random Forest Classifier
  - Gradient Boosting Classifier
  - Support Vector Machine (SVM)
  - Neural Network (MLP)

- **Advanced Analysis**: 
  - Cross-validation for robust evaluation
  - Feature selection for optimal performance
  - Confidence scoring for predictions
  - Detailed probability analysis

## 📁 File Structure

```
├── appshield_agent.py          # Your existing detection system
├── apk_ml_trainer.py           # Core ML training system
├── apk_predictor.py            # Prediction system
├── train_apk_models.py         # Complete training pipeline
├── demo_apk_detection.py       # Demo and examples
├── requirements.txt            # Dependencies
├── config.json                 # Configuration
└── appshield_evidence/         # Detection evidence
```

## 🛠️ Installation

1. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

2. **Verify Installation**:
```bash
python -c "import sklearn, pandas, numpy, androguard, ssdeep; print('All dependencies installed!')"
```

## 🎯 Quick Start

### 1. Train Models
```bash
# Complete training pipeline
python train_apk_models.py

# Or run the demo
python demo_apk_detection.py
```

### 2. Predict Single APK
```bash
python apk_predictor.py YouTube.apk
python apk_predictor.py YouTube-Premium-v20.41.34-Modmeme.apk
```

### 3. Predict Directory
```bash
python apk_predictor.py . --directory
```

## 📊 Training Process

The system automatically:

1. **Analyzes your APK files**:
   - `YouTube.apk` → Original (legitimate)
   - `YouTube-Premium-v20.41.34-Modmeme.apk` → Modded
   - `limbo-mod_1.21-an1.com.apk` → Modded
   - `subway-surfers-mod_3.53.4-an1.com.apk` → Modded

2. **Extracts comprehensive features**:
   - File size, hashes, fuzzy hashing
   - APK structure and permissions
   - Certificate fingerprints
   - Suspicious string patterns
   - Filename analysis

3. **Trains multiple ML models**:
   - Random Forest (usually best)
   - Gradient Boosting
   - SVM with RBF kernel
   - Neural Network

4. **Evaluates performance**:
   - Cross-validation scores
   - Test accuracy
   - Classification reports
   - Confusion matrices

## 🔍 Feature Extraction

The system extracts 50+ features from each APK:

### Basic Features
- File size and hashes (SHA256, MD5)
- Fuzzy hashing (ssdeep)
- Filename analysis (mod, crack, premium, etc.)

### APK Structure Features
- Package name and version info
- SDK versions (min, target)
- Permission count and types
- Component counts (activities, services, receivers)
- Native libraries and file types

### Security Features
- Certificate presence and fingerprints
- Certificate issuer and subject
- Suspicious string patterns
- Obfuscation detection

### Filename Patterns
- Detects mod-related keywords
- Analyzes filename length and structure
- Identifies common modding patterns

## 🤖 ML Models

### Random Forest (Recommended)
- **Best for**: General purpose, robust performance
- **Strengths**: Handles mixed data types well, feature importance
- **Use case**: Default choice for most scenarios

### Gradient Boosting
- **Best for**: High accuracy when you have enough data
- **Strengths**: Often highest accuracy, handles complex patterns
- **Use case**: When you have many training samples

### Support Vector Machine
- **Best for**: Small datasets, clear separation
- **Strengths**: Good with high-dimensional data
- **Use case**: When you have limited training data

### Neural Network
- **Best for**: Complex patterns, large datasets
- **Strengths**: Can learn non-linear relationships
- **Use case**: When you have many training samples

## 📈 Usage Examples

### Training with Custom Data
```python
from apk_ml_trainer import APKMLTrainer

trainer = APKMLTrainer()

# Your APK files and labels
apk_files = ["original1.apk", "modded1.apk", "original2.apk"]
labels = ["original", "modded", "original"]

# Train models
X, y = trainer.prepare_training_data(apk_files, labels)
results = trainer.train_models(X, y)
trainer.save_models()
```

### Making Predictions
```python
from apk_ml_trainer import APKMLTrainer

trainer = APKMLTrainer()
trainer.load_models()

# Predict single APK
result = trainer.predict("suspicious.apk")
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']}")
```

### Batch Prediction
```python
# Predict multiple APKs
for apk_file in ["file1.apk", "file2.apk", "file3.apk"]:
    result = trainer.predict(apk_file)
    print(f"{apk_file}: {result['prediction']} ({result['confidence']:.3f})")
```

## 🎛️ Configuration

### Model Selection
```bash
# Use different models
python apk_predictor.py file.apk --model RandomForest
python apk_predictor.py file.apk --model GradientBoosting
python apk_predictor.py file.apk --model SVM
python apk_predictor.py file.apk --model NeuralNetwork
```

### Training Parameters
You can modify training parameters in `apk_ml_trainer.py`:
- Feature selection (number of features)
- Cross-validation folds
- Model hyperparameters
- Preprocessing options

## 📊 Output Examples

### Training Output
```
APK ML Training Pipeline
==================================================
Found 4 APK files for training
Extracting features from 4 APK files...
Feature extraction completed in 2.34 seconds

Training ML models...
Training RandomForest...
Training GradientBoosting...
Training SVM...
Training NeuralNetwork...

TRAINING RESULTS
============================================================
RandomForest:
  Test Accuracy: 0.950
  Cross-validation: 0.925 (+/- 0.150)
  Classification Report:
                precision    recall  f1-score   support
     modded       0.95      0.90      0.92        10
   original       0.90      0.95      0.92        10
```

### Prediction Output
```
Analyzing: YouTube-Premium-v20.41.34-Modmeme.apk
--------------------------------------------------
Prediction: MODDED
Confidence: 0.892
Probabilities:
  modded: 0.892
  original: 0.108

⚠️  This APK appears to be MODDED
   High confidence - likely contains modifications
```

## 🔧 Integration with AppShield

The ML system integrates seamlessly with your existing AppShield agent:

1. **Uses existing evidence**: Analyzes your `appshield_evidence/` directory
2. **Enhances detection**: Adds ML-based confidence scoring
3. **Maintains compatibility**: Works with existing detection logic
4. **Extends capabilities**: Adds advanced pattern recognition

## 🚨 Troubleshooting

### Common Issues

1. **Missing Dependencies**:
```bash
pip install scikit-learn pandas numpy androguard ssdeep
```

2. **No Training Data**:
- Ensure you have at least 2 APK files
- Check that files are accessible
- Verify file permissions

3. **Low Accuracy**:
- Add more training samples
- Check feature extraction
- Try different models
- Adjust preprocessing

4. **Memory Issues**:
- Reduce feature selection
- Use smaller models
- Process files in batches

### Performance Tips

1. **For Large Datasets**:
- Use feature selection
- Enable parallel processing
- Consider model complexity

2. **For Real-time Detection**:
- Use Random Forest (fastest)
- Pre-compute features
- Cache model predictions

## 📝 Advanced Usage

### Custom Feature Extraction
```python
class CustomFeatureExtractor(APKFeatureExtractor):
    def extract_custom_features(self, apk_path):
        # Add your custom features here
        features = {}
        # ... your feature extraction logic
        return features
```

### Model Ensemble
```python
# Combine multiple models for better accuracy
def ensemble_predict(trainer, apk_path):
    models = ['RandomForest', 'GradientBoosting', 'SVM']
    predictions = []
    
    for model_name in models:
        result = trainer.predict(apk_path, model_name)
        predictions.append(result['prediction'])
    
    # Majority voting
    final_prediction = max(set(predictions), key=predictions.count)
    return final_prediction
```

## 🎯 Best Practices

1. **Training Data**:
   - Use diverse APK samples
   - Balance original vs modded samples
   - Include various modding techniques

2. **Feature Engineering**:
   - Monitor feature importance
   - Remove redundant features
   - Add domain-specific features

3. **Model Selection**:
   - Use cross-validation
   - Compare multiple models
   - Consider interpretability

4. **Deployment**:
   - Save models for reuse
   - Monitor performance
   - Update models regularly

## 📚 References

- [scikit-learn Documentation](https://scikit-learn.org/)
- [Androguard Documentation](https://androguard.readthedocs.io/)
- [APK Analysis Techniques](https://github.com/androguard/androguard)
- [Machine Learning for Security](https://www.oreilly.com/library/view/machine-learning-for/9781491979891/)

---

**Ready to detect modded APKs with machine learning!** 🚀

Run `python demo_apk_detection.py` to get started!
