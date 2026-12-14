"""
Setup Verification Script
Checks all dependencies and system requirements
"""

import os
import sys
from pathlib import Path

def check_python_version():
    """Check Python version (3.8+)"""
    print("\n[CHECK] Python Version")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  [OK] Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  [FAIL] Python {version.major}.{version.minor} (need 3.8+)")
        return False

def check_packages():
    """Check required packages"""
    print("\n[CHECK] Required Packages")
    
    packages = {
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'cv2': 'OpenCV',
        'numpy': 'NumPy',
        'PIL': 'Pillow',
        'flask': 'Flask',
        'sklearn': 'Scikit-learn',
        'matplotlib': 'Matplotlib',
        'tqdm': 'TQDM'
    }
    
    all_ok = True
    for pkg, name in packages.items():
        try:
            __import__(pkg)
            print(f"  [OK] {name:20} installed")
        except ImportError:
            print(f"  [FAIL] {name:20} NOT installed")
            all_ok = False
    
    return all_ok

def check_pytorch():
    """Check PyTorch and CUDA"""
    print("\n[CHECK] PyTorch & GPU")
    
    try:
        import torch
        print(f"  [OK] PyTorch {torch.__version__}")
        
        if torch.cuda.is_available():
            print(f"  [OK] CUDA Available")
            print(f"  [OK] GPU: {torch.cuda.get_device_name(0)}")
            print(f"  [OK] CUDA Version: {torch.version.cuda}")
            return True
        else:
            print(f"  [WARN] CUDA NOT available (CPU mode - slower training)")
            return True
    except ImportError:
        print(f"  [FAIL] PyTorch not installed")
        return False

def check_directories():
    """Check directory structure"""
    print("\n[CHECK] Directory Structure")
    
    dirs = {
        'dataset': 'Dataset storage',
        'models': 'Trained models',
        'static': 'Web assets',
        'templates': 'Web templates'
    }
    
    all_ok = True
    for dir_name, desc in dirs.items():
        if os.path.exists(dir_name):
            print(f"  [OK] {dir_name:15} {desc}")
        else:
            print(f"  [WARN] {dir_name:15} {desc} (will be created)")
    
    return True

def check_files():
    """Check essential files"""
    print("\n[CHECK] Essential Files")
    
    files = {
        'dataset.py': 'Dataset collection',
        'trainer.py': 'Model training',
        'test.py': 'Model testing',
        'models.py': 'MobileNet builder',
        'data_loader.py': 'Data loader',
        'requirements.txt': 'Dependencies'
    }
    
    all_ok = True
    for file_name, desc in files.items():
        if os.path.exists(file_name):
            print(f"  [OK] {file_name:20} {desc}")
        else:
            print(f"  [FAIL] {file_name:20} {desc} (MISSING)")
            all_ok = False
    
    return all_ok

def check_webcam():
    """Check webcam access"""
    print("\n[CHECK] Webcam Access")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        ret = cap.isOpened()
        cap.release()
        
        if ret:
            print(f"  [OK] Webcam available")
            return True
        else:
            print(f"  [FAIL] Webcam NOT accessible")
            print(f"     → Check camera permissions/USB connection")
            return False
    except Exception as e:
        print(f"  [FAIL] Error checking webcam: {e}")
        return False

def check_disk_space():
    """Check available disk space"""
    print("\n[CHECK] Disk Space")
    
    try:
        import shutil
        free = shutil.disk_usage('.').free / (1024**3)  # GB
        print(f"  [OK] Free disk space: {free:.1f} GB")
        
        if free < 10:
            print(f"  [WARN] Low disk space (need 10GB+ for models)")
            return False
        else:
            print(f"  [OK] Sufficient space for datasets and models")
            return True
    except Exception as e:
        print(f"  [WARN] Could not check disk space: {e}")
        return True

def main():
    """Run all checks"""
    print("="*60)
    print("=== TrioSecure Setup Verification ===")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Packages", check_packages),
        ("PyTorch & GPU", check_pytorch),
        ("Directories", check_directories),
        ("Files", check_files),
        ("Webcam", check_webcam),
        ("Disk Space", check_disk_space)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n  [FAIL] Error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("=== SUMMARY ===")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[OK] PASS" if result else "[FAIL] FAIL"
        print(f"{status:8} {name}")
    
    print("="*60)
    print(f"Result: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n[OK] ALL CHECKS PASSED!")
        print("\nYou're ready to use the system:")
        print("  1. python dataset.py  (collect dataset)")
        print("  2. python trainer.py  (train models)")
        print("  3. python test.py     (test models)")
    else:
        print("\n[WARN] Some checks failed. Please fix issues above.")
        print("\nCommon fixes:")
        print("  • pip install -r requirements.txt")
        print("  • Check camera permissions")
        print("  • Ensure Python 3.8+")
    
    print("="*60)

if __name__ == "__main__":
    main()
