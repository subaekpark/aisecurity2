"""
Verify that the project setup is correct and all dependencies are available.
"""
import sys
import importlib
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Found: {version.major}.{version.minor}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """Check if all required dependencies are installed."""
    required_packages = [
        'torch',
        'torchvision',
        'transformers',
        'numpy',
        'pandas',
        'sklearn',
        'matplotlib',
        'seaborn',
        'tqdm',
        'yaml',
        'opacus',
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package == 'sklearn':
                importlib.import_module('sklearn')
            elif package == 'yaml':
                importlib.import_module('yaml')
            else:
                importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    return len(missing) == 0, missing


def check_project_structure():
    """Check if project structure is correct."""
    required_dirs = [
        'src',
        'src/datasets',
        'src/federated_learning',
        'src/privacy',
        'src/models',
        'src/utils',
        'experiments',
        'experiments/configs',
    ]
    
    required_files = [
        'src/datasets/data_loader.py',
        'src/federated_learning/server.py',
        'src/federated_learning/client.py',
        'src/privacy/adaptive_dp.py',
        'experiments/run_experiments.py',
        'requirements.txt',
        'README.md',
    ]
    
    all_good = True
    
    print("\nChecking project structure...")
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✅ {dir_path}/")
        else:
            print(f"❌ {dir_path}/ - MISSING")
            all_good = False
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            all_good = False
    
    return all_good


def check_cuda():
    """Check CUDA availability."""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA available: {torch.cuda.get_device_name(0)}")
            return True
        else:
            print("⚠️  CUDA not available - will use CPU (slower)")
            return False
    except:
        print("⚠️  Could not check CUDA availability")
        return False


def main():
    print("="*60)
    print("ADP-FL Project Setup Verification")
    print("="*60)
    print()
    
    all_checks_passed = True
    
    # Check Python version
    print("1. Checking Python version...")
    if not check_python_version():
        all_checks_passed = False
    print()
    
    # Check dependencies
    print("2. Checking dependencies...")
    deps_ok, missing = check_dependencies()
    if not deps_ok:
        all_checks_passed = False
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print("   Install with: pip install -r requirements.txt")
    print()
    
    # Check project structure
    print("3. Checking project structure...")
    if not check_project_structure():
        all_checks_passed = False
    print()
    
    # Check CUDA
    print("4. Checking CUDA...")
    check_cuda()
    print()
    
    # Summary
    print("="*60)
    if all_checks_passed:
        print("✅ All checks passed! Project is ready to use.")
        print("\nNext steps:")
        print("  1. Run: python experiments/run_experiments.py --config experiments/configs/paper_config.yaml")
        print("  2. Check QUICKSTART.md for detailed instructions")
    else:
        print("❌ Some checks failed. Please fix the issues above.")
    print("="*60)


if __name__ == '__main__':
    main()

