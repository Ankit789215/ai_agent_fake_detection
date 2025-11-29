# APK Mod Detection - Dataset Requirements & Feature List

## 📊 **Dataset Requirements**

### **Data Types Needed:**

#### 1. **Original APKs (Legitimate Apps)**
- **Source**: Google Play Store, official developer websites, APKMirror
- **Quantity**: 50-100+ files
- **Examples**: 
  - Popular apps (WhatsApp, Instagram, YouTube, etc.)
  - Games (PUBG, Free Fire, etc.)
  - Utility apps (File managers, browsers, etc.)

#### 2. **Modded APKs (Modified Apps)**
- **Source**: APKMods, XDA Developers, Telegram channels, GitHub
- **Quantity**: 50-100+ files
- **Types**:
  - **Cracked**: Removed license checks, ads
  - **Premium**: Unlocked premium features
  - **Patched**: Modified functionality
  - **Hacked**: Cheat codes, unlimited resources

### **Data Collection Strategy:**

```
Dataset Structure:
├── original/
│   ├── social_media/
│   ├── games/
│   ├── utilities/
│   └── productivity/
└── modded/
    ├── cracked/
    ├── premium/
    ├── patched/
    └── hacked/
```

## 🔍 **Complete Feature List - Your Agent Capabilities**

### **1. Basic File Features (Always Available)**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `file_size` | Integer | APK file size in bytes | 107544397 |
| `sha256` | String | SHA256 hash of file | "740b0348ac3813039..." |
| `md5` | String | MD5 hash of file | "a1b2c3d4e5f6..." |
| `filename_length` | Integer | Length of filename | 15 |
| `has_mod_in_name` | Boolean | Contains "mod" in filename | True/False |
| `has_crack_in_name` | Boolean | Contains "crack" in filename | True/False |
| `has_premium_in_name` | Boolean | Contains "premium" in filename | True/False |
| `has_hack_in_name` | Boolean | Contains "hack" in filename | True/False |
| `has_unlimited_in_name` | Boolean | Contains "unlimited" in filename | True/False |
| `fuzzy_hash` | String | ssdeep fuzzy hash (if available) | "3:ABCDEF..." |

### **2. APK Structure Features (Requires androguard)**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `package_name` | String | Android package name | "com.google.android.youtube" |
| `version_name` | String | App version name | "20.41.34" |
| `version_code` | Integer | Version code number | 1541234567 |
| `min_sdk` | Integer | Minimum Android SDK | 21 |
| `target_sdk` | Integer | Target Android SDK | 34 |
| `app_name` | String | Application display name | "YouTube" |
| `app_name_length` | Integer | Length of app name | 7 |

### **3. Certificate Features (Security Analysis)**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `has_certificate` | Boolean | Has valid certificate | True/False |
| `cert_count` | Integer | Number of certificates | 1 |
| `cert_sha256` | String | Certificate SHA256 fingerprint | "a1b2c3d4..." |
| `cert_serial` | String | Certificate serial number | "1234567890" |
| `cert_issuer` | String | Certificate issuer | "CN=Google LLC" |
| `cert_subject` | String | Certificate subject | "CN=Google LLC" |

### **4. Permission Features (Security Analysis)**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `permission_count` | Integer | Total permissions requested | 25 |
| `dangerous_permissions` | Integer | Number of dangerous permissions | 8 |

### **5. Component Features (App Structure)**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `activity_count` | Integer | Number of activities | 15 |
| `service_count` | Integer | Number of services | 8 |
| `receiver_count` | Integer | Number of receivers | 12 |
| `provider_count` | Integer | Number of providers | 3 |
| `native_lib_count` | Integer | Number of native libraries | 5 |

### **6. File Structure Features**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `total_files` | Integer | Total files in APK | 1250 |
| `dex_files` | Integer | Number of DEX files | 3 |
| `so_files` | Integer | Number of native libraries | 15 |
| `xml_files` | Integer | Number of XML files | 45 |
| `png_files` | Integer | Number of PNG images | 200 |
| `jpg_files` | Integer | Number of JPG images | 50 |

### **7. Security & Suspicious Features**

| Feature | Type | Description | Example |
|---------|------|-------------|---------|
| `has_suspicious_strings` | Boolean | Contains suspicious keywords | True/False |
| `has_obfuscation` | Boolean | Shows signs of obfuscation | True/False |

### **8. Suspicious Keywords Detected:**
- `mod`, `hack`, `crack`, `premium`, `unlimited`
- `free`, `bypass`, `lucky`, `patch`, `tool`
- `cheat`, `inject`, `hook`, `root`

## 📈 **Dataset Quality Requirements**

### **Minimum Dataset Size:**
- **Small**: 20-50 APK files (basic training)
- **Medium**: 50-100 APK files (good performance)
- **Large**: 100+ APK files (excellent performance)

### **Data Balance:**
- **Original APKs**: 40-60% of dataset
- **Modded APKs**: 40-60% of dataset
- **Balanced classes** for best ML performance

### **Data Quality:**
- **Valid APK files** (not corrupted)
- **Diverse app types** (games, social, utilities)
- **Recent versions** (last 2-3 years)
- **Various modding techniques**

## 🎯 **Recommended Data Collection**

### **Original APKs (50-100 files):**
```
Categories:
├── Social Media (20%)
│   ├── WhatsApp, Instagram, Facebook, Twitter
├── Games (30%)
│   ├── PUBG, Free Fire, Among Us, Minecraft
├── Utilities (25%)
│   ├── File managers, browsers, calculators
└── Productivity (25%)
    ├── Office apps, note-taking, calendars
```

### **Modded APKs (50-100 files):**
```
Categories:
├── Cracked Apps (40%)
│   ├── Removed ads, license checks
├── Premium Unlocked (30%)
│   ├── Unlocked premium features
├── Game Mods (20%)
│   ├── Unlimited coins, unlocked levels
└── Patched Apps (10%)
    ├── Modified functionality
```

## 🚀 **How to Expand Your Dataset**

### **1. Automated Collection:**
```python
# Use your existing agent to analyze new APKs
python appshield_agent.py --directory /path/to/new/apks
```

### **2. Manual Collection:**
- Download from trusted sources
- Verify file integrity
- Label correctly (original vs modded)

### **3. Data Augmentation:**
- Use different versions of same apps
- Include various modding techniques
- Add edge cases (heavily obfuscated, etc.)

## 📊 **Feature Importance Ranking**

### **High Impact Features:**
1. **Filename patterns** (mod, crack, premium)
2. **Certificate presence/absence**
3. **File size anomalies**
4. **Suspicious strings detection**

### **Medium Impact Features:**
1. **Permission count**
2. **Component counts**
3. **File structure**
4. **Version information**

### **Low Impact Features:**
1. **App name length**
2. **Image file counts**
3. **Native library count**

## 🔧 **Integration with Your Agent**

Your existing AppShield agent already provides:
- **Evidence collection** in `appshield_evidence/`
- **Detection logs** with indicators
- **Certificate analysis**
- **Fuzzy hashing** (if ssdeep available)

The ML system enhances this with:
- **Pattern recognition**
- **Confidence scoring**
- **Automated classification**
- **Feature importance analysis**

## 📝 **Next Steps for Dataset Expansion**

1. **Collect more APK files** from diverse sources
2. **Label them correctly** (original vs modded)
3. **Run your agent** on new files to gather evidence
4. **Retrain models** with expanded dataset
5. **Evaluate performance** and iterate

This comprehensive feature set gives your ML system powerful capabilities to distinguish between original and modded APK files! 🎯
