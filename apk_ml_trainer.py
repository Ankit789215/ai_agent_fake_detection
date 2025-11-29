#!/usr/bin/env python3
"""
APK ML Trainer - Machine Learning System for Modded APK Detection
Trains models to identify modded vs original APK files based on extracted features.
"""

import os
import json
import hashlib
import time
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
try:
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.svm import SVC
    from sklearn.neural_network import MLPClassifier
    from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
    from sklearn.preprocessing import StandardScaler, LabelEncoder
    from sklearn.feature_selection import SelectKBest, f_classif
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available. Install with: pip install scikit-learn")

# APK Analysis Libraries
try:
    from androguard.core.apk import APK
    # Try different import paths for AXML and DEX as they change between versions
    try:
        from androguard.core.axml import AXMLPrinter as AXML
    except ImportError:
        try:
            from androguard.core.axml import AXML
        except ImportError:
            AXML = None
            
    try:
        from androguard.core.dex import DEX
    except ImportError:
        DEX = None
        
    ANDROGUARD_AVAILABLE = True
except ImportError as e:
    ANDROGUARD_AVAILABLE = False
    print(f"Warning: androguard not available. Error: {e}")
    print("Install with: pip install androguard")
except Exception as e:
    ANDROGUARD_AVAILABLE = False
    print(f"Warning: Error importing androguard: {e}")

try:
    import ssdeep
    SSDEEP_AVAILABLE = True
except ImportError:
    SSDEEP_AVAILABLE = False
    print("Warning: ssdeep not available. Install with: pip install ssdeep")

class APKFeatureExtractor:
    """Extract comprehensive features from APK files for ML training."""
    
    def __init__(self):
        self.features = {}
        
    def extract_basic_features(self, apk_path: str) -> Dict:
        """Extract basic file features."""
        features = {}
        
        try:
            # File size
            features['file_size'] = os.path.getsize(apk_path)
            
            # File hash
            features['sha256'] = self._calculate_sha256(apk_path)
            features['md5'] = self._calculate_md5(apk_path)
            
            # File name features
            filename = os.path.basename(apk_path).lower()
            features['has_mod_in_name'] = 'mod' in filename
            features['has_crack_in_name'] = 'crack' in filename
            features['has_premium_in_name'] = 'premium' in filename
            features['has_hack_in_name'] = 'hack' in filename
            features['has_unlimited_in_name'] = 'unlimited' in filename
            features['filename_length'] = len(filename)
            
            # Fuzzy hash if available
            if SSDEEP_AVAILABLE:
                try:
                    features['fuzzy_hash'] = ssdeep.hash_from_file(apk_path)
                except:
                    features['fuzzy_hash'] = None
            else:
                features['fuzzy_hash'] = None
                
        except Exception as e:
            print(f"Error extracting basic features from {apk_path}: {e}")
            
        return features
    
    def extract_apk_features(self, apk_path: str) -> Dict:
        """Extract APK-specific features using androguard."""
        features = {}
        
        if not ANDROGUARD_AVAILABLE:
            return features
            
        try:
            apk = APK(apk_path)
            
            # Package info
            features['package_name'] = apk.get_package()
            features['version_name'] = apk.get_androidversion_name()
            features['version_code'] = apk.get_androidversion_code()
            features['min_sdk'] = apk.get_min_sdk_version()
            features['target_sdk'] = apk.get_target_sdk_version()
            
            # Certificate features
            certs = apk.get_certificates()
            features['has_certificate'] = len(certs) > 0
            features['cert_count'] = len(certs)
            
            if certs:
                cert = certs[0]
                features['cert_serial'] = str(cert.serial_number) if hasattr(cert, 'serial_number') else None
                features['cert_issuer'] = str(cert.issuer) if hasattr(cert, 'issuer') else None
                features['cert_subject'] = str(cert.subject) if hasattr(cert, 'subject') else None
                
                # Certificate fingerprint
                if hasattr(cert, 'sha256_fingerprint'):
                    try:
                        # Try calling it as a method
                        features['cert_sha256'] = cert.sha256_fingerprint().replace(':', '').lower()
                    except TypeError:
                        # If not callable, access as property or string
                        features['cert_sha256'] = str(cert.sha256_fingerprint).replace(':', '').lower()
                else:
                    features['cert_sha256'] = hashlib.sha256(cert.original).hexdigest()
            else:
                features['cert_sha256'] = None
                features['cert_serial'] = None
                features['cert_issuer'] = None
                features['cert_subject'] = None
            
            # Permissions
            permissions = apk.get_permissions()
            features['permission_count'] = len(permissions)
            features['dangerous_permissions'] = len([p for p in permissions if 'DANGEROUS' in p])
            
            # Activities and components
            features['activity_count'] = len(apk.get_activities())
            features['service_count'] = len(apk.get_services())
            features['receiver_count'] = len(apk.get_receivers())
            features['provider_count'] = len(apk.get_providers())
            
            # Application info
            features['app_name'] = apk.get_app_name()
            features['app_name_length'] = len(features['app_name']) if features['app_name'] else 0
            
            # Libraries
            features['native_lib_count'] = len(apk.get_libraries())
            
            # File structure
            files = apk.get_files()
            features['total_files'] = len(files)
            features['dex_files'] = len([f for f in files if f.endswith('.dex')])
            features['so_files'] = len([f for f in files if f.endswith('.so')])
            features['xml_files'] = len([f for f in files if f.endswith('.xml')])
            features['png_files'] = len([f for f in files if f.endswith('.png')])
            features['jpg_files'] = len([f for f in files if f.endswith('.jpg')])
            
            # Suspicious patterns
            features['has_suspicious_strings'] = self._check_suspicious_strings(apk_path)
            features['has_obfuscation'] = self._check_obfuscation(apk_path)
            
        except Exception as e:
            print(f"Error extracting APK features from {apk_path}: {e}")
            
        return features
    
    def _calculate_sha256(self, file_path: str) -> str:
        """Calculate SHA256 hash of file."""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _calculate_md5(self, file_path: str) -> str:
        """Calculate MD5 hash of file."""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _check_suspicious_strings(self, apk_path: str) -> bool:
        """Check for suspicious strings that might indicate modding."""
        suspicious_keywords = [
            'mod', 'hack', 'crack', 'premium', 'unlimited', 'free', 'bypass',
            'lucky', 'patch', 'tool', 'cheat', 'inject', 'hook', 'root'
        ]
        
        try:
            with open(apk_path, 'rb') as f:
                content = f.read(1024 * 1024)  # Read first 1MB
                content_lower = content.lower()
                return any(keyword.encode() in content_lower for keyword in suspicious_keywords)
        except:
            return False
    
    def _check_obfuscation(self, apk_path: str) -> bool:
        """Check for signs of obfuscation."""
        try:
            with open(apk_path, 'rb') as f:
                content = f.read(1024 * 1024)  # Read first 1MB
                # Check for common obfuscation patterns
                obfuscation_patterns = [
                    b'proguard', b'obfuscated', b'encrypted', b'packed'
                ]
                return any(pattern in content.lower() for pattern in obfuscation_patterns)
        except:
            return False
    
    def extract_all_features(self, apk_path: str) -> Dict:
        """Extract all available features from an APK."""
        features = {}
        features.update(self.extract_basic_features(apk_path))
        features.update(self.extract_apk_features(apk_path))
        return features

class APKMLTrainer:
    """Machine Learning trainer for APK mod detection."""
    
    def __init__(self, data_dir: str = "training_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.feature_extractor = APKFeatureExtractor()
        self.models = {}
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_selector = None
        
    def prepare_training_data(self, apk_files: List[str], labels: List[str]) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare training data from APK files and labels."""
        print("Extracting features from APK files...")
        
        features_list = []
        valid_labels = []
        
        for i, (apk_path, label) in enumerate(zip(apk_files, labels)):
            print(f"Processing {i+1}/{len(apk_files)}: {os.path.basename(apk_path)}")
            
            try:
                features = self.feature_extractor.extract_all_features(apk_path)
                features_list.append(features)
                valid_labels.append(label)
            except Exception as e:
                print(f"Error processing {apk_path}: {e}")
                continue
        
        # Convert to DataFrame
        df = pd.DataFrame(features_list)
        
        # Handle missing values
        df = df.fillna(0)
        
        # Encode categorical variables
        categorical_columns = df.select_dtypes(include=['object']).columns
        for col in categorical_columns:
            if col != 'fuzzy_hash':  # Skip fuzzy hash for now
                df[col] = df[col].astype(str)
                df[col] = self.label_encoder.fit_transform(df[col])
        
        # Remove non-numeric columns for ML
        numeric_df = df.select_dtypes(include=[np.number])
        
        # Save feature names
        self.feature_names = numeric_df.columns.tolist()
        
        X = numeric_df.values
        y = np.array(valid_labels)
        
        print(f"Extracted {X.shape[1]} features from {X.shape[0]} APK files")
        return X, y
    
    def train_models(self, X: np.ndarray, y: np.ndarray) -> Dict:
        """Train multiple ML models."""
        if not SKLEARN_AVAILABLE:
            print("scikit-learn not available. Cannot train models.")
            return {}
        
        print("Training ML models...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Feature selection
        self.feature_selector = SelectKBest(f_classif, k=min(20, X_train_scaled.shape[1]))
        X_train_selected = self.feature_selector.fit_transform(X_train_scaled, y_train)
        X_test_selected = self.feature_selector.transform(X_test_scaled)
        
        # Define models
        models = {
            'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42),
            'GradientBoosting': GradientBoostingClassifier(random_state=42),
            'SVM': SVC(kernel='rbf', random_state=42),
            'NeuralNetwork': MLPClassifier(hidden_layer_sizes=(100, 50), random_state=42, max_iter=1000)
        }
        
        # Train and evaluate models
        results = {}
        for name, model in models.items():
            print(f"Training {name}...")
            
            # Train model
            model.fit(X_train_selected, y_train)
            
            # Predictions
            y_pred = model.predict(X_test_selected)
            accuracy = accuracy_score(y_test, y_pred)
            
        # Cross-validation (skip for very small datasets)
        if len(y_train) >= 4:
            cv_folds = min(3, len(y_train))
            cv_scores = cross_val_score(model, X_train_selected, y_train, cv=cv_folds)
        else:
            # For very small datasets, use simple train/test split
            cv_scores = np.array([accuracy])
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'classification_report': classification_report(y_test, y_pred),
            'confusion_matrix': confusion_matrix(y_test, y_pred)
        }
        
        print(f"{name} - Accuracy: {accuracy:.3f}, CV: {cv_scores.mean():.3f} (+/- {cv_scores.std()*2:.3f})")
    
        self.models = results
        return results
    
    def save_models(self, filename: str = "apk_ml_models.pkl"):
        """Save trained models and preprocessing objects."""
        model_data = {
            'models': self.models,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'feature_selector': self.feature_selector,
            'feature_names': self.feature_names
        }
        
        filepath = self.data_dir / filename
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Models saved to {filepath}")
    
    def load_models(self, filename: str = "apk_ml_models.pkl"):
        """Load trained models and preprocessing objects."""
        filepath = self.data_dir / filename
        if not filepath.exists():
            print(f"Model file {filepath} not found")
            return False
        
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.models = model_data['models']
        self.scaler = model_data['scaler']
        self.label_encoder = model_data['label_encoder']
        self.feature_selector = model_data['feature_selector']
        self.feature_names = model_data['feature_names']
        
        print(f"Models loaded from {filepath}")
        return True
    
    def predict(self, apk_path: str, model_name: str = 'RandomForest') -> Dict:
        """Predict if an APK is modded using trained model."""
        if model_name not in self.models:
            print(f"Model {model_name} not found")
            return {}
        
        # Extract features
        features = self.feature_extractor.extract_all_features(apk_path)
        
        # Convert to DataFrame
        df = pd.DataFrame([features])
        df = df.fillna(0)
        
        # Handle categorical variables
        categorical_columns = df.select_dtypes(include=['object']).columns
        for col in categorical_columns:
            if col != 'fuzzy_hash':
                df[col] = df[col].astype(str)
                try:
                    df[col] = self.label_encoder.transform(df[col])
                except ValueError:
                    df[col] = 0  # Handle unseen categories
        
        # Select numeric features
        numeric_df = df.select_dtypes(include=[np.number])
        
        # Ensure same features as training
        X = numeric_df.reindex(columns=self.feature_names, fill_value=0).values
        
        # Preprocess
        X_scaled = self.scaler.transform(X)
        X_selected = self.feature_selector.transform(X_scaled)
        
        # Predict
        model = self.models[model_name]['model']
        prediction = model.predict(X_selected)[0]
        probability = model.predict_proba(X_selected)[0]
        
        return {
            'prediction': prediction,
            'probability': dict(zip(model.classes_, probability)),
            'confidence': max(probability)
        }

def create_training_dataset():
    """Create training dataset from available APK files."""
    trainer = APKMLTrainer()
    
    # Define APK files and their labels
    apk_files = []
    labels = []
    
    # Original APKs
    if os.path.exists("YouTube.apk"):
        apk_files.append("YouTube.apk")
        labels.append("original")
    
    # Modded APKs
    modded_files = [
        "YouTube-Premium-v20.41.34-Modmeme.apk",
        "limbo-mod_1.21-an1.com.apk", 
        "subway-surfers-mod_3.53.4-an1.com.apk"
    ]
    
    for file in modded_files:
        if os.path.exists(file):
            apk_files.append(file)
            labels.append("modded")
    
    print(f"Found {len(apk_files)} APK files for training")
    print("Original APKs:", [f for f, l in zip(apk_files, labels) if l == "original"])
    print("Modded APKs:", [f for f, l in zip(apk_files, labels) if l == "modded"])
    
    return apk_files, labels

def main():
    """Main training function."""
    print("APK ML Trainer - Training models for modded APK detection")
    print("=" * 60)
    
    # Create training dataset
    apk_files, labels = create_training_dataset()
    
    if len(apk_files) < 2:
        print("Error: Need at least 2 APK files for training")
        return
    
    # Initialize trainer
    trainer = APKMLTrainer()
    
    # Prepare training data
    X, y = trainer.prepare_training_data(apk_files, labels)
    
    # Train models
    results = trainer.train_models(X, y)
    
    # Save models
    trainer.save_models()
    
    # Print results
    print("\n" + "=" * 60)
    print("TRAINING RESULTS")
    print("=" * 60)
    
    for name, result in results.items():
        print(f"\n{name}:")
        print(f"  Accuracy: {result['accuracy']:.3f}")
        print(f"  Cross-validation: {result['cv_mean']:.3f} (+/- {result['cv_std']*2:.3f})")
        print(f"  Classification Report:")
        print(result['classification_report'])
    
    print("\nModels saved! You can now use them for prediction.")
    print("Use trainer.predict('path/to/apk') to predict new APK files.")

if __name__ == "__main__":
    main()
