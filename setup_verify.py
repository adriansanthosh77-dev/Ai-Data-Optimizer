#!/usr/bin/env python3
"""
Setup and verification script for AI Data Optimizer
Ensures all dependencies are installed and system is working correctly
"""

import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def check_python_version():
    """Verify Python version"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print("✓ Python version OK")
    return True


def install_dependencies():
    """Install required packages"""
    print_header("Installing Dependencies")
    
    try:
        print("Installing packages from requirements.txt...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"
        ])
        print("✓ Dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False


def download_nltk_data():
    """Download required NLTK data"""
    print_header("Downloading NLTK Data")
    
    try:
        import nltk
        
        print("Downloading 'punkt' tokenizer...")
        nltk.download('punkt', quiet=True)
        
        print("Downloading 'stopwords' corpus...")
        nltk.download('stopwords', quiet=True)
        
        print("✓ NLTK data downloaded")
        return True
    except Exception as e:
        print(f"❌ Failed to download NLTK data: {e}")
        return False


def test_import():
    """Test importing the module"""
    print_header("Testing Module Import")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent / 'src'))
        from document_processor import DocumentProcessor, process_document_to_json
        print("✓ Module imports successfully")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False


def run_basic_test():
    """Run a basic processing test"""
    print_header("Running Basic Processing Test")
    
    try:
        from document_processor import DocumentProcessor
        
        test_text = """
        Machine learning is a subset of artificial intelligence.
        It enables computers to learn from data without explicit programming.
        Neural networks are a popular machine learning technique.
        """
        
        processor = DocumentProcessor()
        result = processor.process_document(test_text)
        
        # Verify result structure
        assert 'chunks' in result
        assert 'document_analysis' in result
        assert len(result['chunks']) > 0
        
        chunk = result['chunks'][0]
        assert 'chunk_id' in chunk
        assert 'text' in chunk
        assert 'scores' in chunk
        
        print(f"✓ Processed {len(result['chunks'])} chunks")
        print(f"✓ Overall quality: {result['document_analysis']['overall_quality']:.2f}")
        return True
        
    except Exception as e:
        print(f"❌ Processing test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_api_dependencies():
    """Check if API dependencies are installed"""
    print_header("Checking API Dependencies")
    
    try:
        import fastapi
        import uvicorn
        print("✓ FastAPI and Uvicorn installed")
        return True
    except ImportError:
        print("⚠ FastAPI/Uvicorn not installed (optional for API server)")
        print("  Install with: pip install fastapi uvicorn[standard]")
        return True  # Not critical


def verify_directory_structure():
    """Verify all required directories exist"""
    print_header("Verifying Directory Structure")
    
    required_dirs = ['src', 'tests', 'examples', 'docs']
    required_files = [
        'src/document_processor.py',
        'src/cli.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_good = True
    
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"✓ {dir_name}/ exists")
        else:
            print(f"❌ {dir_name}/ missing")
            all_good = False
    
    for file_name in required_files:
        if Path(file_name).exists():
            print(f"✓ {file_name} exists")
        else:
            print(f"❌ {file_name} missing")
            all_good = False
    
    return all_good


def print_summary(results):
    """Print summary of all checks"""
    print_header("Setup Summary")
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "❌ FAIL"
        print(f"{status:10} {check}")
    
    print()
    
    if all_passed:
        print("🎉 All checks passed! System is ready to use.")
        print("\nQuick start:")
        print("  python src/cli.py examples/sample_document.txt --summary")
        print("  python src/api_server.py")
        print("  python examples/usage_examples.py")
    else:
        print("⚠ Some checks failed. Please resolve the issues above.")
    
    return all_passed


def main():
    """Run all setup and verification steps"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║   AI Data Observability and Optimization Engine           ║
    ║   Setup and Verification Script                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    results = {}
    
    # Run checks
    results['Python Version'] = check_python_version()
    results['Directory Structure'] = verify_directory_structure()
    results['Dependencies'] = install_dependencies()
    results['NLTK Data'] = download_nltk_data()
    results['Module Import'] = test_import()
    results['Basic Processing'] = run_basic_test()
    results['API Dependencies'] = check_api_dependencies()
    
    # Print summary
    success = print_summary(results)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
