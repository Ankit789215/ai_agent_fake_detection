#!/usr/bin/env python3
"""
APK Predictor - Use trained ML models to predict if APK files are modded
"""

import os
import sys
import argparse
from pathlib import Path
from apk_ml_trainer import APKMLTrainer

def predict_apk(apk_path: str, model_name: str = 'RandomForest'):
    """Predict if a single APK is modded."""
    trainer = APKMLTrainer()
    
    # Load trained models
    if not trainer.load_models():
        print("Error: No trained models found. Run apk_ml_trainer.py first.")
        return
    
    if not os.path.exists(apk_path):
        print(f"Error: APK file {apk_path} not found")
        return
    
    print(f"Analyzing: {os.path.basename(apk_path)}")
    print("-" * 50)
    
    # Get prediction
    result = trainer.predict(apk_path, model_name)
    
    if result:
        prediction = result['prediction']
        confidence = result['confidence']
        probabilities = result['probability']
        
        print(f"Prediction: {prediction.upper()}")
        print(f"Confidence: {confidence:.3f}")
        print(f"Probabilities:")
        for class_name, prob in probabilities.items():
            print(f"  {class_name}: {prob:.3f}")
        
        # Interpretation
        if prediction == 'modded':
            print("\n[!] This APK appears to be MODDED")
            if confidence > 0.8:
                print("   High confidence - likely contains modifications")
            elif confidence > 0.6:
                print("   Medium confidence - suspicious characteristics detected")
            else:
                print("   Low confidence - some suspicious features present")
        else:
            print("\n[OK] This APK appears to be ORIGINAL")
            if confidence > 0.8:
                print("   High confidence - appears to be legitimate")
            else:
                print("   Medium confidence - mostly appears legitimate")
    else:
        print("Error: Could not generate prediction")

def predict_directory(directory: str, model_name: str = 'RandomForest'):
    """Predict for all APK files in a directory."""
    trainer = APKMLTrainer()
    
    # Load trained models
    if not trainer.load_models():
        print("Error: No trained models found. Run apk_ml_trainer.py first.")
        return
    
    apk_files = list(Path(directory).glob("*.apk"))
    
    if not apk_files:
        print(f"No APK files found in {directory}")
        return
    
    print(f"Found {len(apk_files)} APK files in {directory}")
    print("=" * 60)
    
    results = []
    
    for apk_path in apk_files:
        print(f"\nAnalyzing: {apk_path.name}")
        print("-" * 40)
        
        result = trainer.predict(str(apk_path), model_name)
        
        if result:
            prediction = result['prediction']
            confidence = result['confidence']
            
            print(f"Prediction: {prediction.upper()}")
            print(f"Confidence: {confidence:.3f}")
            
            results.append({
                'file': apk_path.name,
                'prediction': prediction,
                'confidence': confidence
            })
        else:
            print("Error: Could not generate prediction")
            results.append({
                'file': apk_path.name,
                'prediction': 'ERROR',
                'confidence': 0.0
            })
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    modded_count = sum(1 for r in results if r['prediction'] == 'modded')
    original_count = sum(1 for r in results if r['prediction'] == 'original')
    error_count = sum(1 for r in results if r['prediction'] == 'ERROR')
    
    print(f"Total files analyzed: {len(results)}")
    print(f"Modded: {modded_count}")
    print(f"Original: {original_count}")
    print(f"Errors: {error_count}")
    
    print("\nDetailed Results:")
    for result in results:
        status = "[!] MODDED" if result['prediction'] == 'modded' else "[OK] ORIGINAL" if result['prediction'] == 'original' else "[X] ERROR"
        print(f"  {result['file']:<40} {status} ({result['confidence']:.3f})")

def main():
    parser = argparse.ArgumentParser(description="APK Predictor - Detect modded APK files using ML")
    parser.add_argument("path", help="Path to APK file or directory containing APK files")
    parser.add_argument("--model", default="RandomForest", 
                       choices=["RandomForest", "GradientBoosting", "SVM", "NeuralNetwork"],
                       help="ML model to use for prediction")
    parser.add_argument("--directory", action="store_true", 
                       help="Treat path as directory and analyze all APK files")
    
    args = parser.parse_args()
    
    if args.directory or os.path.isdir(args.path):
        predict_directory(args.path, args.model)
    else:
        predict_apk(args.path, args.model)

if __name__ == "__main__":
    main()
