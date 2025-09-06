"""
Setup script for Twitter Agent System
Handles installation and initial configuration
"""

import os
import sys
import subprocess
from pathlib import Path

def install_dependencies():
    """Install required Python packages"""
    print("📦 Installing dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False
    
    return True

def download_nltk_data():
    """Download required NLTK data"""
    print("📚 Downloading NLTK data...")
    
    try:
        import nltk
        nltk.download('vader_lexicon', quiet=True)
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        print("✅ NLTK data downloaded successfully")
    except Exception as e:
        print(f"⚠️  NLTK data download failed: {e}")
        print("   System will still work but sentiment analysis may be limited")
    
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    dirs = ['data', 'output', 'cache']
    
    for directory in dirs:
        Path(directory).mkdir(exist_ok=True)
        print(f"   Created: {directory}/")
    
    print("✅ Directories created successfully")
    return True

def setup_environment():
    """Set up environment configuration"""
    print("⚙️  Setting up environment...")
    
    env_file = Path('.env')
    
    if not env_file.exists():
        # Copy example file
        example_file = Path('.env.example')
        if example_file.exists():
            with open(example_file, 'r') as f:
                content = f.read()
            
            with open('.env', 'w') as f:
                f.write(content)
            
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env file and add your API keys")
        else:
            print("❌ .env.example not found")
            return False
    else:
        print("✅ .env file already exists")
    
    return True

def validate_installation():
    """Validate the installation"""
    print("🔍 Validating installation...")
    
    try:
        # Test imports
        import tweepy
        import pandas
        import numpy
        import sklearn
        import textblob
        import nltk
        
        print("✅ All required packages imported successfully")
        
        # Test configuration
        from config import Config
        print("✅ Configuration module loaded successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Validation error: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Twitter Agent System Setup")
    print("=" * 40)
    
    success = True
    
    # Step 1: Install dependencies
    if not install_dependencies():
        success = False
    
    # Step 2: Download NLTK data
    if success:
        download_nltk_data()
    
    # Step 3: Create directories
    if success:
        if not create_directories():
            success = False
    
    # Step 4: Setup environment
    if success:
        if not setup_environment():
            success = False
    
    # Step 5: Validate installation
    if success:
        if not validate_installation():
            success = False
    
    print("\n" + "=" * 40)
    
    if success:
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file and add your Twitter Bearer Token")
        print("2. Optionally add OpenAI API key for content testing")
        print("3. Run: python example_usage.py")
        print("\nFor help, see README.md or run with --help")
    else:
        print("❌ Setup failed!")
        print("Please check the error messages above and try again")
    
    return success

if __name__ == "__main__":
    if "--help" in sys.argv:
        print("Twitter Agent System Setup")
        print("\nUsage: python setup.py")
        print("\nThis script will:")
        print("- Install required Python packages")
        print("- Download NLTK data")
        print("- Create necessary directories")
        print("- Set up environment configuration")
        print("- Validate the installation")
        sys.exit(0)
    
    success = main()
    sys.exit(0 if success else 1)