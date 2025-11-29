#!/usr/bin/env python3
"""
Dataset Collector - Help collect and organize APK files for ML training
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime

class APKDatasetCollector:
    """Collect and organize APK files for ML training."""
    
    def __init__(self, dataset_dir: str = "apk_dataset"):
        self.dataset_dir = Path(dataset_dir)
        self.dataset_dir.mkdir(exist_ok=True)
        
        # Create directory structure
        self.original_dir = self.dataset_dir / "original"
        self.modded_dir = self.dataset_dir / "modded"
        self.original_dir.mkdir(exist_ok=True)
        self.modded_dir.mkdir(exist_ok=True)
        
        # Metadata file
        self.metadata_file = self.dataset_dir / "dataset_metadata.json"
        self.metadata = self.load_metadata()
    
    def load_metadata(self):
        """Load existing metadata."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {
            "created": datetime.now().isoformat(),
            "original_count": 0,
            "modded_count": 0,
            "files": []
        }
    
    def save_metadata(self):
        """Save metadata to file."""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def add_apk(self, apk_path: str, label: str, category: str = "", notes: str = ""):
        """Add an APK file to the dataset."""
        if not os.path.exists(apk_path):
            print(f"Error: File {apk_path} not found")
            return False
        
        # Determine target directory
        target_dir = self.original_dir if label == "original" else self.modded_dir
        
        # Generate unique filename
        filename = os.path.basename(apk_path)
        name, ext = os.path.splitext(filename)
        counter = 1
        while (target_dir / filename).exists():
            filename = f"{name}_{counter}{ext}"
            counter += 1
        
        # Copy file
        target_path = target_dir / filename
        shutil.copy2(apk_path, target_path)
        
        # Add to metadata
        file_info = {
            "filename": filename,
            "original_path": apk_path,
            "label": label,
            "category": category,
            "notes": notes,
            "added_date": datetime.now().isoformat(),
            "file_size": os.path.getsize(target_path)
        }
        
        self.metadata["files"].append(file_info)
        
        if label == "original":
            self.metadata["original_count"] += 1
        else:
            self.metadata["modded_count"] += 1
        
        self.save_metadata()
        print(f"Added {filename} as {label}")
        return True
    
    def scan_directory(self, directory: str, auto_label: bool = True):
        """Scan a directory for APK files and add them to dataset."""
        apk_files = list(Path(directory).glob("*.apk"))
        
        if not apk_files:
            print(f"No APK files found in {directory}")
            return
        
        print(f"Found {len(apk_files)} APK files in {directory}")
        
        for apk_file in apk_files:
            filename = apk_file.name.lower()
            
            # Auto-label based on filename patterns
            if auto_label:
                if any(pattern in filename for pattern in ['mod', 'crack', 'hack', 'premium', 'unlimited']):
                    label = "modded"
                    category = "auto-detected"
                else:
                    label = "original"
                    category = "auto-detected"
            else:
                # Manual labeling
                print(f"\nFile: {apk_file.name}")
                print("1. Original")
                print("2. Modded")
                choice = input("Choose label (1/2): ").strip()
                label = "original" if choice == "1" else "modded"
                category = input("Category (optional): ").strip() or "manual"
            
            notes = input(f"Notes for {apk_file.name} (optional): ").strip()
            
            self.add_apk(str(apk_file), label, category, notes)
    
    def get_dataset_stats(self):
        """Get dataset statistics."""
        stats = {
            "total_files": len(self.metadata["files"]),
            "original_count": self.metadata["original_count"],
            "modded_count": self.metadata["modded_count"],
            "categories": {}
        }
        
        # Count by category
        for file_info in self.metadata["files"]:
            category = file_info.get("category", "unknown")
            if category not in stats["categories"]:
                stats["categories"][category] = {"original": 0, "modded": 0}
            stats["categories"][category][file_info["label"]] += 1
        
        return stats
    
    def print_stats(self):
        """Print dataset statistics."""
        stats = self.get_dataset_stats()
        
        print("\n" + "=" * 50)
        print("DATASET STATISTICS")
        print("=" * 50)
        print(f"Total files: {stats['total_files']}")
        print(f"Original: {stats['original_count']}")
        print(f"Modded: {stats['modded_count']}")
        
        if stats['original_count'] > 0 and stats['modded_count'] > 0:
            balance = min(stats['original_count'], stats['modded_count']) / max(stats['original_count'], stats['modded_count'])
            print(f"Balance ratio: {balance:.2f}")
        
        print("\nCategories:")
        for category, counts in stats["categories"].items():
            print(f"  {category}: {counts['original']} original, {counts['modded']} modded")
    
    def export_for_training(self):
        """Export dataset for ML training."""
        training_data = {
            "apk_files": [],
            "labels": []
        }
        
        for file_info in self.metadata["files"]:
            apk_path = self.dataset_dir / file_info["label"] / file_info["filename"]
            if apk_path.exists():
                training_data["apk_files"].append(str(apk_path))
                training_data["labels"].append(file_info["label"])
        
        # Save training data
        training_file = self.dataset_dir / "training_data.json"
        with open(training_file, 'w') as f:
            json.dump(training_data, f, indent=2)
        
        print(f"\nTraining data exported to {training_file}")
        print(f"Ready for ML training with {len(training_data['apk_files'])} files")
        
        return training_data

def main():
    """Main dataset collection interface."""
    print("APK Dataset Collector")
    print("=" * 50)
    
    collector = APKDatasetCollector()
    
    while True:
        print("\nOptions:")
        print("1. Add single APK file")
        print("2. Scan directory for APKs")
        print("3. View dataset statistics")
        print("4. Export for training")
        print("5. Exit")
        
        choice = input("\nChoose option (1-5): ").strip()
        
        if choice == "1":
            apk_path = input("APK file path: ").strip()
            if not apk_path:
                continue
            
            print("1. Original")
            print("2. Modded")
            label_choice = input("Label (1/2): ").strip()
            label = "original" if label_choice == "1" else "modded"
            
            category = input("Category (optional): ").strip()
            notes = input("Notes (optional): ").strip()
            
            collector.add_apk(apk_path, label, category, notes)
        
        elif choice == "2":
            directory = input("Directory path: ").strip()
            if not directory or not os.path.exists(directory):
                print("Invalid directory")
                continue
            
            auto_label = input("Auto-label based on filename? (y/n): ").strip().lower() == 'y'
            collector.scan_directory(directory, auto_label)
        
        elif choice == "3":
            collector.print_stats()
        
        elif choice == "4":
            collector.export_for_training()
        
        elif choice == "5":
            break
        
        else:
            print("Invalid option")

if __name__ == "__main__":
    main()
