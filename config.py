"""
Configuration file for Twitter Agent System
Handles environment variables and system settings
"""

import os
from dotenv import load_dotenv
from typing import List

# Load environment variables
load_dotenv()

class Config:
    # Twitter API Configuration
    TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN')
    
    # OpenAI Configuration (for content testing)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Rate Limiting Settings
    TWITTER_RATE_LIMIT = 300  # Requests per 15 minutes
    RATE_LIMIT_WINDOW = 15 * 60  # 15 minutes in seconds
    
    # Data Collection Settings
    DEFAULT_TWEET_COUNT = 100
    MAX_TWEET_COUNT = 200
    
    # Target users for initial testing
    TARGET_USERS = [
        "naval",
        "elonmusk", 
        "sama",
        "paulg",
        "dhh"
    ]
    
    # Analysis Settings
    MIN_TWEET_LENGTH = 10
    MAX_TWEET_LENGTH = 280
    ENGAGEMENT_THRESHOLD = 10
    
    # File paths
    DATA_DIR = "data"
    OUTPUT_DIR = "output"
    CACHE_DIR = "cache"
    
    # Content Generation Settings
    TEMPERATURE = 0.7
    MAX_TOKENS = 280
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate that required environment variables are set"""
        if not cls.TWITTER_BEARER_TOKEN:
            print("❌ TWITTER_BEARER_TOKEN not found in environment variables")
            return False
        
        if not cls.OPENAI_API_KEY:
            print("⚠️  OPENAI_API_KEY not found - content testing will be limited")
        
        return True
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories for data storage"""
        for directory in [cls.DATA_DIR, cls.OUTPUT_DIR, cls.CACHE_DIR]:
            os.makedirs(directory, exist_ok=True)

# Example .env file content (for user reference)
ENV_TEMPLATE = """
# Twitter API Configuration
TWITTER_BEARER_TOKEN=your_bearer_token_here

# OpenAI API Configuration (optional, for content testing)
OPENAI_API_KEY=your_openai_key_here
"""