try:
    import androguard
    print(f"Androguard version: {androguard.__version__}")
    from androguard.core.apk import APK
    print("Successfully imported androguard.core.apk.APK")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")
