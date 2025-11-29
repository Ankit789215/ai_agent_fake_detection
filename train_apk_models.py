#!/usr/bin/env python3
"""
Train APK Models - Complete training pipeline for APK mod detection
Integrates with existing AppShield agent and creates ML models
"""

import os
import json
import time
from pathlib import Path
from apk_ml_trainer import APKMLTrainer, create_training_dataset

def analyze_existing_evidence():
    """Analyze existing AppShield evidence to create training labels."""
    evidence_dir = Path("appshield_evidence")
    if not evidence_dir.exists():
        print("No evidence directory found")
        return {}
    
    # Read detection log
    log_file = evidence_dir / "detections.log"
    if not log_file.exists():
        print("No detection log found")
        return {}
    
    evidence_data = {}
    
    with open(log_file, 'r') as f:
        for line in f:
            try:
                detection = json.loads(line.strip())
                sha256 = detection.get('sha256')
                suspect = detection.get('suspect', '')
                
                # Determine if it's modded based on filename and indicators
                is_modded = False
                filename = os.path.basename(suspect).lower()
                
                # Check filename patterns
                mod_patterns = ['mod', 'crack', 'hack', 'premium', 'unlimited', 'patch']
                if any(pattern in filename for pattern in mod_patterns):
                    is_modded = True
                
                # Check indicators
                indicators = detection.get('indicators', [])
                if 'certificate_mismatch' in indicators or 'no_certificate' in indicators:
                    is_modded = True
                
                evidence_data[sha256] = {
                    'file': suspect,
                    'is_modded': is_modded,
                    'indicators': indicators,
                    'cert_fingerprint': detection.get('cert_fingerprint'),
                    'fuzzy_similarity': detection.get('fuzzy_similarity', 0)
                }
                
            except json.JSONDecodeError:
                continue
    
    return evidence_data

def create_comprehensive_dataset():
    """Create comprehensive training dataset from available APK files."""
    print("Creating comprehensive training dataset...")
    
    # Get APK files and labels
    apk_files = []
    labels = []
    
    # Define dataset directory
    dataset_dir = Path("apk_dataset")
    
    # Scan original directory
    original_dir = dataset_dir / "original"
    if original_dir.exists():
        # Look for .apk and .apkm files
        for ext in ["*.apk", "*.apkm"]:
            for apk_file in original_dir.rglob(ext):
                apk_files.append(str(apk_file))
                labels.append("original")
                print(f"Added original: {apk_file.name}")
            
    # Scan modded directory
    modded_dir = dataset_dir / "modded"
    if modded_dir.exists():
        # Look for .apk and .apkm files
        for ext in ["*.apk", "*.apkm"]:
            for apk_file in modded_dir.rglob(ext):
                apk_files.append(str(apk_file))
                labels.append("modded")
                print(f"Added modded: {apk_file.name}")
            
    # Also look for files in the root directory for backward compatibility
    # Original APKs (known legitimate)
    root_original = ["YouTube.apk", "com.facebook.katana_540.0.0.49.148-467016854_minAPI26(armeabi-v7a)(360,400,420,480dpi)_apkmirror.com.apk"]
    for file in root_original:
        if os.path.exists(file) and file not in [os.path.basename(f) for f in apk_files]:
            apk_files.append(file)
            labels.append("original")
            print(f"Added original (root): {file}")
    
    # Modded APKs (known modded)
    root_modded = [
        "YouTube-Premium-v20.41.34-Modmeme.apk",
        "limbo-mod_1.21-an1.com.apk",
        "subway-surfers-mod_3.53.4-an1.com.apk"
    ]
    
    for file in root_modded:
        if os.path.exists(file) and file not in [os.path.basename(f) for f in apk_files]:
            apk_files.append(file)
            labels.append("modded")
            print(f"Added modded (root): {file}")
    
    # Add evidence files if available
    evidence_dir = Path("appshield_evidence")
    evidence_data = analyze_existing_evidence()
    
    if evidence_dir.exists():
        for apk_file in evidence_dir.glob("*.apk"):
            sha256 = apk_file.stem
            if sha256 in evidence_data:
                # Check if already added
                if str(apk_file) in apk_files:
                    continue
                    
                evidence_info = evidence_data[sha256]
                apk_files.append(str(apk_file))
                labels.append("modded" if evidence_info['is_modded'] else "original")
                print(f"Added evidence: {apk_file.name} -> {'modded' if evidence_info['is_modded'] else 'original'}")
    
    print(f"\nTotal training dataset: {len(apk_files)} files")
    print(f"Original: {labels.count('original')}")
    print(f"Modded: {labels.count('modded')}")
    
    return apk_files, labels

def train_comprehensive_models():
    """Train comprehensive ML models for APK mod detection."""
    print("APK ML Training Pipeline")
    print("=" * 50)
    
    # Create training dataset
    apk_files, labels = create_comprehensive_dataset()
    
    if len(apk_files) < 2:
        print("Error: Need at least 2 APK files for training")
        return False
    
    # Initialize trainer
    trainer = APKMLTrainer()
    
    print(f"\nExtracting features from {len(apk_files)} APK files...")
    start_time = time.time()
    
    # Prepare training data
    X, y = trainer.prepare_training_data(apk_files, labels)
    
    extraction_time = time.time() - start_time
    print(f"Feature extraction completed in {extraction_time:.2f} seconds")
    
    # Train models
    print("\nTraining ML models...")
    training_start = time.time()
    
    results = trainer.train_models(X, y)
    
    training_time = time.time() - training_start
    print(f"Model training completed in {training_time:.2f} seconds")
    
    # Save models
    trainer.save_models()
    
    # Print detailed results
    print("\n" + "=" * 60)
    print("TRAINING RESULTS")
    print("=" * 60)
    
    best_model = None
    best_accuracy = 0
    
    for name, result in results.items():
        accuracy = result['accuracy']
        cv_mean = result['cv_mean']
        cv_std = result['cv_std']
        
        print(f"\n{name}:")
        print(f"  Test Accuracy: {accuracy:.3f}")
        print(f"  Cross-validation: {cv_mean:.3f} (+/- {cv_std*2:.3f})")
        
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = name
        
        print(f"  Classification Report:")
        print(result['classification_report'])
    
    print(f"\nBest performing model: {best_model} (Accuracy: {best_accuracy:.3f})")
    
    # Save training summary
    summary = {
        'training_time': time.strftime("%Y-%m-%d %H:%M:%S"),
        'total_files': len(apk_files),
        'original_files': labels.count('original'),
        'modded_files': labels.count('modded'),
        'feature_count': X.shape[1],
        'extraction_time': extraction_time,
        'training_time': training_time,
        'best_model': best_model,
        'best_accuracy': best_accuracy,
        'model_results': {name: {
            'accuracy': result['accuracy'],
            'cv_mean': result['cv_mean'],
            'cv_std': result['cv_std']
        } for name, result in results.items()}
    }
    
    with open("training_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nTraining summary saved to training_summary.json")
    print("Models are ready for prediction!")
    
    return True

def test_models():
    """Test the trained models on available APK files."""
    print("\nTesting trained models...")
    print("=" * 40)
    
    trainer = APKMLTrainer()
    
    if not trainer.load_models():
        print("Error: No trained models found")
        return
    
    # Test on all available APK files
    test_files = []
    for file in ["YouTube.apk", "YouTube-Premium-v20.41.34-Modmeme.apk", 
                "limbo-mod_1.21-an1.com.apk", "subway-surfers-mod_3.53.4-an1.com.apk"]:
        if os.path.exists(file):
            test_files.append(file)
    
    if not test_files:
        print("No test files found")
        return
    
    print(f"Testing on {len(test_files)} files:")
    
    for apk_file in test_files:
        print(f"\nTesting: {apk_file}")
        result = trainer.predict(apk_file)
        
        if result:
            prediction = result['prediction']
            confidence = result['confidence']
            print(f"  Prediction: {prediction.upper()}")
            print(f"  Confidence: {confidence:.3f}")
            
            # Show probabilities
            for class_name, prob in result['probability'].items():
                print(f"  {class_name}: {prob:.3f}")

def main():
    """Main training pipeline."""
    print("APK Mod Detection - ML Training Pipeline")
    print("=" * 50)
    
    # Check if we have the required dependencies
    try:
        import sklearn
        import pandas
        import numpy
    except ImportError as e:
        print(f"Error: Missing required dependency: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return
    
    # Train models
    success = train_comprehensive_models()
    
    if success:
        # Test models
        test_models()
        
        print("\n" + "=" * 60)
        print("TRAINING COMPLETE!")
        print("=" * 60)
        print("You can now use the trained models to predict APK files:")
        print("  python apk_predictor.py <apk_file>")
        print("  python apk_predictor.py <directory> --directory")
        print("\nAvailable models: RandomForest, GradientBoosting, SVM, NeuralNetwork")

if __name__ == "__main__":
    main()
