#!/usr/bin/env python3
"""
Simple APK Demo - Working ML system for APK mod detection
"""

import os
import sys
import numpy as np
from pathlib import Path
from apk_ml_trainer import APKMLTrainer

def simple_training():
    """Simple training demonstration."""
    print("Simple APK Mod Detection Demo")
    print("=" * 50)
    
    # Check available APK files
    apk_files = []
    for file in ["YouTube.apk", "YouTube-Premium-v20.41.34-Modmeme.apk", 
                "limbo-mod_1.21-an1.com.apk", "subway-surfers-mod_3.53.4-an1.com.apk"]:
        if os.path.exists(file):
            apk_files.append(file)
    
    print(f"Found {len(apk_files)} APK files:")
    for file in apk_files:
        print(f"  - {file}")
    
    if len(apk_files) < 2:
        print("Error: Need at least 2 APK files for training")
        return False
    
    # Create labels based on filename patterns
    labels = []
    for file in apk_files:
        filename = os.path.basename(file).lower()
        if any(pattern in filename for pattern in ['mod', 'premium', 'crack', 'hack']):
            labels.append("modded")
        else:
            labels.append("original")
    
    print(f"\nLabels assigned:")
    for file, label in zip(apk_files, labels):
        print(f"  {file} -> {label}")
    
    # Initialize trainer
    trainer = APKMLTrainer()
    
    print(f"\nExtracting features...")
    X, y = trainer.prepare_training_data(apk_files, labels)
    
    print(f"Training models...")
    results = trainer.train_models(X, y)
    
    # Save models
    trainer.save_models()
    
    print(f"\nTraining Results:")
    for name, result in results.items():
        print(f"  {name}: {result['accuracy']:.3f} accuracy")
    
    return True

def simple_prediction():
    """Simple prediction demonstration."""
    print("\nSimple APK Prediction Demo")
    print("=" * 50)
    
    trainer = APKMLTrainer()
    
    # Load trained models
    if not trainer.load_models():
        print("Error: No trained models found. Run training first.")
        return
    
    # Test on available APK files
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
        print(f"\nAnalyzing: {os.path.basename(apk_file)}")
        print("-" * 40)
        
        # Try to predict with available models
        available_models = list(trainer.models.keys())
        if not available_models:
            print("No trained models available")
            continue
        
        # Use the first available model
        model_name = available_models[0]
        result = trainer.predict(apk_file, model_name)
        
        if result:
            prediction = result['prediction']
            confidence = result['confidence']
            
            print(f"Prediction: {prediction.upper()}")
            print(f"Confidence: {confidence:.3f}")
            
            # Show detailed probabilities
            print("Detailed probabilities:")
            for class_name, prob in result['probability'].items():
                bar_length = int(prob * 20)
                bar = "X" * bar_length + "-" * (20 - bar_length)
                print(f"  {class_name:<10}: {prob:.3f} {bar}")
            
            # Interpretation
            if prediction == 'modded':
                if confidence > 0.8:
                    print("  HIGH CONFIDENCE - Likely modded")
                elif confidence > 0.6:
                    print("  MEDIUM CONFIDENCE - Suspicious")
                else:
                    print("  LOW CONFIDENCE - Some suspicious features")
            else:
                if confidence > 0.8:
                    print("  HIGH CONFIDENCE - Likely original")
                else:
                    print("  MEDIUM CONFIDENCE - Mostly appears original")
        else:
            print("  Error: Could not generate prediction")

def main():
    """Main demo function."""
    print("APK Mod Detection - Simple ML Demo")
    print("=" * 60)
    
    # Check dependencies
    try:
        import sklearn
        import pandas
        import numpy
    except ImportError as e:
        print(f"Error: Missing dependency: {e}")
        print("Please install: pip install scikit-learn pandas numpy")
        return
    
    # Run training demo
    if simple_training():
        # Run prediction demo
        simple_prediction()
        
        print("\n" + "=" * 60)
        print("DEMO COMPLETE!")
        print("=" * 60)
        print("The ML system has been trained and tested.")
        print("You can now use it to analyze new APK files:")
        print("  python apk_predictor.py <apk_file>")
        print("  python apk_predictor.py <directory> --directory")

if __name__ == "__main__":
    main()
