"""
Twitter API Data Collection System
Handles tweet collection with rate limiting and error handling
"""

import tweepy
import json
import time
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional
from config import Config
import pandas as pd

class TwitterDataCollector:
    def __init__(self):
        """Initialize Twitter API client with authentication"""
        if not Config.validate_config():
            raise ValueError("Missing required configuration")
        
        # Initialize Twitter API client
        self.client = tweepy.Client(bearer_token=Config.TWITTER_BEARER_TOKEN)
        
        # Rate limiting tracking
        self.request_count = 0
        self.window_start = time.time()
        
        # Create data directories
        Config.create_directories()
    
    def _handle_rate_limit(self):
        """Handle Twitter API rate limiting with exponential backoff"""
        current_time = time.time()
        
        # Reset counter if we're in a new window
        if current_time - self.window_start >= Config.RATE_LIMIT_WINDOW:
            self.request_count = 0
            self.window_start = current_time
        
        # If we're approaching the limit, wait
        if self.request_count >= Config.TWITTER_RATE_LIMIT - 10:
            sleep_time = Config.RATE_LIMIT_WINDOW - (current_time - self.window_start) + 60
            print(f"🕐 Rate limit approaching, waiting {sleep_time:.0f} seconds...")
            time.sleep(sleep_time)
            self.request_count = 0
            self.window_start = time.time()
        
        self.request_count += 1
    
    def collect_user_tweets(self, username: str, count: int = None) -> Dict:
        """
        Collect tweets from specified user with comprehensive data extraction
        
        Args:
            username: Twitter username (without @)
            count: Number of tweets to collect (default from config)
        
        Returns:
            Dictionary containing user data and tweets
        """
        if count is None:
            count = Config.DEFAULT_TWEET_COUNT
        
        print(f"📊 Collecting tweets from @{username}...")
        
        try:
            # Handle rate limiting
            self._handle_rate_limit()
            
            # Get user information first
            user = self.client.get_user(username=username)
            if not user.data:
                raise ValueError(f"User @{username} not found")
            
            user_id = user.data.id
            
            # Collect tweets with comprehensive fields
            tweets = tweepy.Paginator(
                self.client.get_users_tweets,
                id=user_id,
                max_results=min(100, count),  # Twitter API limit
                tweet_fields=['created_at', 'public_metrics', 'context_annotations', 
                             'conversation_id', 'in_reply_to_user_id', 'referenced_tweets'],
                expansions=['referenced_tweets.id'],
                limit=min(10, (count // 100) + 1)  # Number of pages
            ).flatten(limit=count)
            
            # Process tweets into structured format
            processed_tweets = []
            tweet_list = list(tweets)
            
            print(f"📝 Processing {len(tweet_list)} tweets...")
            
            for tweet in tweet_list:
                # Determine if tweet is part of a thread
                is_thread = (tweet.conversation_id != tweet.id or 
                           tweet.in_reply_to_user_id is not None)
                
                # Extract referenced tweet info (retweets, quotes)
                referenced_info = self._extract_referenced_tweets(tweet)
                
                processed_tweet = {
                    "id": tweet.id,
                    "text": tweet.text,
                    "engagement": {
                        "likes": tweet.public_metrics.get('like_count', 0),
                        "retweets": tweet.public_metrics.get('retweet_count', 0),
                        "replies": tweet.public_metrics.get('reply_count', 0),
                        "quotes": tweet.public_metrics.get('quote_count', 0)
                    },
                    "timestamp": tweet.created_at.isoformat() if tweet.created_at else None,
                    "thread": is_thread,
                    "conversation_id": tweet.conversation_id,
                    "referenced_tweets": referenced_info,
                    "context_annotations": self._extract_context_annotations(tweet),
                    "metrics": {
                        "total_engagement": sum([
                            tweet.public_metrics.get('like_count', 0),
                            tweet.public_metrics.get('retweet_count', 0),
                            tweet.public_metrics.get('reply_count', 0),
                            tweet.public_metrics.get('quote_count', 0)
                        ]),
                        "engagement_rate": self._calculate_engagement_rate(tweet.public_metrics, user.data.public_metrics)
                    }
                }
                
                processed_tweets.append(processed_tweet)
            
            # Compile user data
            user_data = {
                "username": username,
                "user_id": user_id,
                "display_name": user.data.name,
                "bio": user.data.description or "",
                "followers_count": user.data.public_metrics.get('followers_count', 0),
                "following_count": user.data.public_metrics.get('following_count', 0),
                "tweet_count": user.data.public_metrics.get('tweet_count', 0),
                "collected_at": datetime.now(timezone.utc).isoformat(),
                "tweets_collected": len(processed_tweets),
                "tweets": processed_tweets
            }
            
            # Save to file
            self._save_user_data(username, user_data)
            
            print(f"✅ Successfully collected {len(processed_tweets)} tweets from @{username}")
            return user_data
            
        except tweepy.TooManyRequests:
            print("⚠️ Rate limit exceeded, waiting 15 minutes...")
            time.sleep(900)  # Wait 15 minutes
            return self.collect_user_tweets(username, count)
        
        except tweepy.Unauthorized:
            print(f"❌ Unauthorized access - check API credentials")
            raise
        
        except tweepy.NotFound:
            print(f"❌ User @{username} not found or account is private")
            raise
        
        except Exception as e:
            print(f"❌ Error collecting tweets from @{username}: {str(e)}")
            raise
    
    def _extract_referenced_tweets(self, tweet) -> List[Dict]:
        """Extract information about referenced tweets (retweets, quotes, replies)"""
        referenced = []
        
        if hasattr(tweet, 'referenced_tweets') and tweet.referenced_tweets:
            for ref in tweet.referenced_tweets:
                referenced.append({
                    "type": ref.type,
                    "id": ref.id
                })
        
        return referenced
    
    def _extract_context_annotations(self, tweet) -> List[Dict]:
        """Extract context annotations (topics, entities) from tweet"""
        contexts = []
        
        if hasattr(tweet, 'context_annotations') and tweet.context_annotations:
            for annotation in tweet.context_annotations:
                contexts.append({
                    "domain": annotation.get('domain', {}).get('name', ''),
                    "entity": annotation.get('entity', {}).get('name', '')
                })
        
        return contexts
    
    def _calculate_engagement_rate(self, tweet_metrics: Dict, user_metrics: Dict) -> float:
        """Calculate engagement rate based on followers"""
        total_engagement = sum([
            tweet_metrics.get('like_count', 0),
            tweet_metrics.get('retweet_count', 0),
            tweet_metrics.get('reply_count', 0),
            tweet_metrics.get('quote_count', 0)
        ])
        
        followers = user_metrics.get('followers_count', 1)
        return (total_engagement / followers) * 100 if followers > 0 else 0
    
    def _save_user_data(self, username: str, data: Dict):
        """Save user data to JSON file"""
        filename = f"{Config.DATA_DIR}/{username}_tweets.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Data saved to {filename}")
    
    def collect_multiple_users(self, usernames: List[str], count: int = None) -> Dict[str, Dict]:
        """
        Collect tweets from multiple users with progress tracking
        
        Args:
            usernames: List of Twitter usernames
            count: Number of tweets per user
        
        Returns:
            Dictionary mapping usernames to their data
        """
        results = {}
        
        print(f"🚀 Starting collection for {len(usernames)} users...")
        
        for i, username in enumerate(usernames, 1):
            try:
                print(f"\n[{i}/{len(usernames)}] Processing @{username}...")
                results[username] = self.collect_user_tweets(username, count)
                
                # Add delay between users to be respectful
                if i < len(usernames):
                    print("⏳ Waiting 2 seconds before next user...")
                    time.sleep(2)
                    
            except Exception as e:
                print(f"❌ Failed to collect data for @{username}: {str(e)}")
                results[username] = None
        
        # Save combined results
        combined_filename = f"{Config.DATA_DIR}/combined_results.json"
        with open(combined_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        successful = len([r for r in results.values() if r is not None])
        print(f"\n✅ Collection complete: {successful}/{len(usernames)} users successful")
        
        return results
    
    def load_user_data(self, username: str) -> Optional[Dict]:
        """Load previously collected user data"""
        filename = f"{Config.DATA_DIR}/{username}_tweets.json"
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"No cached data found for @{username}")
            return None
    
    def get_cached_users(self) -> List[str]:
        """Get list of users with cached data"""
        cached_users = []
        
        if os.path.exists(Config.DATA_DIR):
            for filename in os.listdir(Config.DATA_DIR):
                if filename.endswith('_tweets.json'):
                    username = filename.replace('_tweets.json', '')
                    cached_users.append(username)
        
        return cached_users

# Utility functions for quick data access
def load_all_cached_data() -> Dict[str, Dict]:
    """Load all cached user data"""
    collector = TwitterDataCollector()
    cached_users = collector.get_cached_users()
    
    data = {}
    for username in cached_users:
        data[username] = collector.load_user_data(username)
    
    return data

def quick_collect(usernames: List[str] = None, count: int = 100) -> Dict[str, Dict]:
    """Quick collection function for testing"""
    if usernames is None:
        usernames = Config.TARGET_USERS
    
    collector = TwitterDataCollector()
    return collector.collect_multiple_users(usernames, count)