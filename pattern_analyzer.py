"""
Pattern Analysis Engine
Analyzes communication patterns, writing styles, and engagement correlations
"""

import re
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from collections import Counter, defaultdict
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.tokenize import sent_tokenize, word_tokenize
from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns
from config import Config

# Download required NLTK data
try:
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
except:
    pass

class CommunicationPatternAnalyzer:
    def __init__(self):
        """Initialize the pattern analyzer with NLP tools"""
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
    def analyze_user_patterns(self, user_data: Dict) -> Dict:
        """
        Comprehensive analysis of user communication patterns
        
        Args:
            user_data: User data from TwitterDataCollector
            
        Returns:
            Dictionary containing detailed pattern analysis
        """
        tweets = user_data.get('tweets', [])
        if not tweets:
            return {"error": "No tweets to analyze"}
        
        print(f"🔍 Analyzing patterns for @{user_data.get('username', 'unknown')}...")
        
        # Extract tweet texts and metrics
        tweet_texts = [tweet['text'] for tweet in tweets if len(tweet['text']) > Config.MIN_TWEET_LENGTH]
        engagement_data = [tweet['metrics']['total_engagement'] for tweet in tweets]
        
        if not tweet_texts:
            return {"error": "No valid tweets for analysis"}
        
        # Core analysis components
        style_patterns = self._analyze_writing_style(tweet_texts)
        topic_clusters = self._analyze_topics(tweet_texts)
        engagement_patterns = self._analyze_engagement_correlation(tweets)
        authenticity_markers = self._identify_authenticity_markers(tweet_texts)
        communication_framework = self._identify_communication_framework(tweets)
        temporal_patterns = self._analyze_temporal_patterns(tweets)
        
        # Compile comprehensive analysis
        analysis = {
            "username": user_data.get('username'),
            "analysis_date": user_data.get('collected_at'),
            "tweets_analyzed": len(tweet_texts),
            "writing_style": style_patterns,
            "topic_analysis": topic_clusters,
            "engagement_patterns": engagement_patterns,
            "authenticity_markers": authenticity_markers,
            "communication_framework": communication_framework,
            "temporal_patterns": temporal_patterns,
            "overall_metrics": self._calculate_overall_metrics(tweets),
            "personality_indicators": self._extract_personality_indicators(tweet_texts, engagement_data)
        }
        
        # Generate style summary
        analysis["style_summary"] = self._generate_style_summary(analysis)
        
        return analysis
    
    def _analyze_writing_style(self, tweet_texts: List[str]) -> Dict:
        """Analyze writing style patterns"""
        style_data = {
            "sentence_lengths": [],
            "word_counts": [],
            "punctuation_usage": defaultdict(int),
            "capitalization_patterns": {"all_caps": 0, "title_case": 0, "sentence_case": 0},
            "sentiment_distribution": {"positive": 0, "negative": 0, "neutral": 0},
            "complexity_scores": [],
            "profanity_count": 0,
            "question_count": 0,
            "exclamation_count": 0
        }
        
        profanity_words = {'damn', 'shit', 'fuck', 'fucking', 'hell', 'ass', 'bitch', 'crap'}
        
        for text in tweet_texts:
            # Basic metrics
            sentences = sent_tokenize(text)
            words = word_tokenize(text.lower())
            
            style_data["sentence_lengths"].extend([len(sent.split()) for sent in sentences])
            style_data["word_counts"].append(len(words))
            
            # Punctuation analysis
            for char in text:
                if char in "!?.,;:":
                    style_data["punctuation_usage"][char] += 1
            
            # Capitalization patterns
            if text.isupper():
                style_data["capitalization_patterns"]["all_caps"] += 1
            elif text.istitle():
                style_data["capitalization_patterns"]["title_case"] += 1
            else:
                style_data["capitalization_patterns"]["sentence_case"] += 1
            
            # Sentiment analysis
            sentiment = self.sentiment_analyzer.polarity_scores(text)
            if sentiment['compound'] >= 0.05:
                style_data["sentiment_distribution"]["positive"] += 1
            elif sentiment['compound'] <= -0.05:
                style_data["sentiment_distribution"]["negative"] += 1
            else:
                style_data["sentiment_distribution"]["neutral"] += 1
            
            # Complexity (reading level approximation)
            avg_sentence_length = np.mean([len(sent.split()) for sent in sentences]) if sentences else 0
            avg_word_length = np.mean([len(word) for word in words]) if words else 0
            complexity = (avg_sentence_length + avg_word_length) / 2
            style_data["complexity_scores"].append(complexity)
            
            # Special patterns
            style_data["profanity_count"] += sum(1 for word in words if word in profanity_words)
            style_data["question_count"] += text.count('?')
            style_data["exclamation_count"] += text.count('!')
        
        # Calculate averages and patterns
        return {
            "avg_sentence_length": np.mean(style_data["sentence_lengths"]) if style_data["sentence_lengths"] else 0,
            "avg_word_count": np.mean(style_data["word_counts"]) if style_data["word_counts"] else 0,
            "sentence_length_variance": np.var(style_data["sentence_lengths"]) if style_data["sentence_lengths"] else 0,
            "complexity_score": np.mean(style_data["complexity_scores"]) if style_data["complexity_scores"] else 0,
            "punctuation_frequency": dict(style_data["punctuation_usage"]),
            "capitalization_style": max(style_data["capitalization_patterns"], key=style_data["capitalization_patterns"].get),
            "sentiment_profile": style_data["sentiment_distribution"],
            "profanity_rate": style_data["profanity_count"] / len(tweet_texts) if tweet_texts else 0,
            "question_rate": style_data["question_count"] / len(tweet_texts) if tweet_texts else 0,
            "exclamation_rate": style_data["exclamation_count"] / len(tweet_texts) if tweet_texts else 0,
            "style_indicators": {
                "direct": style_data["avg_sentence_length"] < 15,
                "emotional": style_data["exclamation_count"] > len(tweet_texts) * 0.2,
                "conversational": style_data["question_count"] > len(tweet_texts) * 0.1,
                "intense": style_data["capitalization_patterns"]["all_caps"] > 0
            }
        }
    
    def _analyze_topics(self, tweet_texts: List[str]) -> Dict:
        """Analyze topic clusters and themes"""
        try:
            # TF-IDF analysis
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(tweet_texts)
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            
            # Get top terms
            scores = tfidf_matrix.sum(axis=0).A1
            top_terms = [(feature_names[i], scores[i]) for i in scores.argsort()[::-1][:50]]
            
            # Cluster analysis (if enough tweets)
            if len(tweet_texts) >= 10:
                n_clusters = min(5, len(tweet_texts) // 3)
                kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                clusters = kmeans.fit_predict(tfidf_matrix)
                
                # Analyze clusters
                cluster_analysis = []
                for i in range(n_clusters):
                    cluster_tweets = [tweet_texts[j] for j in range(len(tweet_texts)) if clusters[j] == i]
                    cluster_terms = self._extract_cluster_terms(cluster_tweets, feature_names, kmeans.cluster_centers_[i])
                    
                    cluster_analysis.append({
                        "cluster_id": i,
                        "tweet_count": len(cluster_tweets),
                        "top_terms": cluster_terms[:10],
                        "sample_tweet": cluster_tweets[0] if cluster_tweets else ""
                    })
            else:
                cluster_analysis = []
            
            # Topic categories
            topic_categories = self._categorize_topics(top_terms)
            
            return {
                "top_terms": [{"term": term, "score": float(score)} for term, score in top_terms[:20]],
                "topic_clusters": cluster_analysis,
                "topic_categories": topic_categories,
                "topic_diversity": len(set([term for term, _ in top_terms[:50]])),
                "technical_content_ratio": self._calculate_technical_ratio(tweet_texts)
            }
            
        except Exception as e:
            return {"error": f"Topic analysis failed: {str(e)}"}
    
    def _analyze_engagement_correlation(self, tweets: List[Dict]) -> Dict:
        """Analyze correlation between content patterns and engagement"""
        if not tweets:
            return {}
        
        # Prepare data for correlation analysis
        tweet_features = []
        engagement_scores = []
        
        for tweet in tweets:
            text = tweet.get('text', '')
            engagement = tweet.get('metrics', {}).get('total_engagement', 0)
            
            features = {
                'length': len(text),
                'question_marks': text.count('?'),
                'exclamations': text.count('!'),
                'mentions': text.count('@'),
                'hashtags': text.count('#'),
                'urls': len(re.findall(r'http\S+', text)),
                'caps_words': len(re.findall(r'\b[A-Z]{2,}\b', text)),
                'numbers': len(re.findall(r'\d+', text)),
                'sentiment': self.sentiment_analyzer.polarity_scores(text)['compound']
            }
            
            tweet_features.append(features)
            engagement_scores.append(engagement)
        
        # Calculate correlations
        if len(tweets) < 5:
            return {"note": "Insufficient data for correlation analysis"}
        
        df = pd.DataFrame(tweet_features)
        df['engagement'] = engagement_scores
        
        correlations = df.corr()['engagement'].drop('engagement').to_dict()
        
        # Find top performing content patterns
        high_engagement_tweets = [t for t in tweets if t.get('metrics', {}).get('total_engagement', 0) > np.percentile(engagement_scores, 75)]
        top_patterns = self._identify_high_engagement_patterns(high_engagement_tweets)
        
        return {
            "feature_correlations": {k: float(v) if not pd.isna(v) else 0 for k, v in correlations.items()},
            "high_engagement_patterns": top_patterns,
            "engagement_distribution": {
                "mean": float(np.mean(engagement_scores)),
                "median": float(np.median(engagement_scores)),
                "std": float(np.std(engagement_scores)),
                "top_25_percent_threshold": float(np.percentile(engagement_scores, 75))
            }
        }
    
    def _identify_authenticity_markers(self, tweet_texts: List[str]) -> Dict:
        """Identify markers of authentic, personal communication"""
        authenticity_indicators = {
            "personal_pronouns": 0,
            "vulnerability_markers": 0,
            "specific_details": 0,
            "story_elements": 0,
            "honest_admissions": 0,
            "numbers_and_metrics": 0
        }
        
        # Patterns to look for
        personal_pronouns = r'\b(I|my|me|myself|we|us|our)\b'
        vulnerability_words = ['failed', 'mistake', 'wrong', 'learned', 'struggled', 'difficult', 'hard', 'challenge']
        story_words = ['when', 'then', 'after', 'before', 'today', 'yesterday', 'last', 'remember']
        honesty_words = ['honestly', 'truth', 'admit', 'confess', 'real talk', 'actually', 'frankly']
        
        for text in tweet_texts:
            text_lower = text.lower()
            
            # Personal pronouns
            authenticity_indicators["personal_pronouns"] += len(re.findall(personal_pronouns, text, re.IGNORECASE))
            
            # Vulnerability markers
            authenticity_indicators["vulnerability_markers"] += sum(1 for word in vulnerability_words if word in text_lower)
            
            # Specific details (numbers, dates, names)
            authenticity_indicators["specific_details"] += len(re.findall(r'\d+', text))
            authenticity_indicators["numbers_and_metrics"] += len(re.findall(r'\$\d+|\d+%|\d+x|\d+k|\d+m', text))
            
            # Story elements
            authenticity_indicators["story_elements"] += sum(1 for word in story_words if word in text_lower)
            
            # Honest admissions
            authenticity_indicators["honest_admissions"] += sum(1 for word in honesty_words if word in text_lower)
        
        # Calculate rates
        total_tweets = len(tweet_texts)
        authenticity_rates = {k: v / total_tweets if total_tweets > 0 else 0 for k, v in authenticity_indicators.items()}
        
        # Authenticity score
        authenticity_score = (
            authenticity_rates["personal_pronouns"] * 0.2 +
            authenticity_rates["vulnerability_markers"] * 0.3 +
            authenticity_rates["specific_details"] * 0.2 +
            authenticity_rates["story_elements"] * 0.15 +
            authenticity_rates["honest_admissions"] * 0.15
        )
        
        return {
            "authenticity_score": min(authenticity_score, 1.0),
            "markers": authenticity_rates,
            "personal_communication_level": "high" if authenticity_score > 0.7 else "medium" if authenticity_score > 0.3 else "low"
        }
    
    def _identify_communication_framework(self, tweets: List[Dict]) -> Dict:
        """Identify communication frameworks and structures"""
        framework_patterns = {
            "thread_usage": 0,
            "storytelling": 0,
            "list_format": 0,
            "question_answer": 0,
            "before_after": 0,
            "numbered_points": 0
        }
        
        for tweet in tweets:
            text = tweet.get('text', '')
            is_thread = tweet.get('thread', False)
            
            if is_thread:
                framework_patterns["thread_usage"] += 1
            
            # Storytelling patterns
            if any(word in text.lower() for word in ['story', 'when', 'then', 'after', 'remember']):
                framework_patterns["storytelling"] += 1
            
            # List format
            if re.search(r'[-•*]\s', text) or text.count('\n') > 1:
                framework_patterns["list_format"] += 1
            
            # Question-answer format
            if '?' in text and ('answer' in text.lower() or ':' in text):
                framework_patterns["question_answer"] += 1
            
            # Before/after pattern
            if any(phrase in text.lower() for phrase in ['before', 'after', 'used to', 'now']):
                framework_patterns["before_after"] += 1
            
            # Numbered points
            if re.search(r'\d+[.)]\s', text):
                framework_patterns["numbered_points"] += 1
        
        total_tweets = len(tweets)
        framework_rates = {k: v / total_tweets if total_tweets > 0 else 0 for k, v in framework_patterns.items()}
        
        # Identify dominant framework
        dominant_framework = max(framework_rates, key=framework_rates.get) if framework_rates else "conversational"
        
        return {
            "framework_usage": framework_rates,
            "dominant_framework": dominant_framework,
            "structured_communication": framework_rates["thread_usage"] + framework_rates["list_format"] + framework_rates["numbered_points"] > 0.3
        }
    
    def _analyze_temporal_patterns(self, tweets: List[Dict]) -> Dict:
        """Analyze posting patterns and timing"""
        timestamps = [tweet.get('timestamp') for tweet in tweets if tweet.get('timestamp')]
        
        if not timestamps:
            return {"error": "No timestamp data available"}
        
        # Convert to datetime
        try:
            from datetime import datetime
            dates = [datetime.fromisoformat(ts.replace('Z', '+00:00')) for ts in timestamps]
            
            # Analyze posting frequency
            hours = [date.hour for date in dates]
            days_of_week = [date.weekday() for date in dates]
            
            return {
                "posting_hours": Counter(hours).most_common(),
                "posting_days": Counter(days_of_week).most_common(),
                "most_active_hour": max(set(hours), key=hours.count),
                "consistency_score": self._calculate_consistency_score(dates)
            }
        except Exception as e:
            return {"error": f"Temporal analysis failed: {str(e)}"}
    
    def _calculate_overall_metrics(self, tweets: List[Dict]) -> Dict:
        """Calculate overall performance metrics"""
        if not tweets:
            return {}
        
        total_engagement = sum(tweet.get('metrics', {}).get('total_engagement', 0) for tweet in tweets)
        engagement_scores = [tweet.get('metrics', {}).get('total_engagement', 0) for tweet in tweets]
        
        return {
            "total_tweets": len(tweets),
            "total_engagement": total_engagement,
            "average_engagement": total_engagement / len(tweets) if tweets else 0,
            "engagement_variance": float(np.var(engagement_scores)) if engagement_scores else 0,
            "top_performing_threshold": float(np.percentile(engagement_scores, 90)) if len(engagement_scores) > 10 else 0
        }
    
    def _extract_personality_indicators(self, tweet_texts: List[str], engagement_data: List[int]) -> Dict:
        """Extract personality indicators from communication style"""
        personality_scores = {
            "confidence": 0,
            "expertise": 0,
            "relatability": 0,
            "directness": 0,
            "humor": 0
        }
        
        confidence_words = ['definitely', 'absolutely', 'certain', 'sure', 'confident', 'know', 'fact']
        expertise_words = ['experience', 'learned', 'research', 'data', 'analysis', 'study', 'expert']
        relatability_words = ['we', 'us', 'everyone', 'most people', 'struggle', 'challenge', 'understand']
        humor_words = ['lol', 'haha', '😂', '😄', 'funny', 'joke', 'irony']
        
        for i, text in enumerate(tweet_texts):
            text_lower = text.lower()
            
            # Confidence score
            personality_scores["confidence"] += sum(1 for word in confidence_words if word in text_lower)
            
            # Expertise score
            personality_scores["expertise"] += sum(1 for word in expertise_words if word in text_lower)
            
            # Relatability score
            personality_scores["relatability"] += sum(1 for word in relatability_words if word in text_lower)
            
            # Directness (short, declarative sentences)
            if len(text.split()) < 20 and '.' in text:
                personality_scores["directness"] += 1
            
            # Humor score
            personality_scores["humor"] += sum(1 for word in humor_words if word in text_lower)
        
        # Normalize scores
        total_tweets = len(tweet_texts)
        normalized_scores = {k: v / total_tweets if total_tweets > 0 else 0 for k, v in personality_scores.items()}
        
        return {
            "personality_scores": normalized_scores,
            "dominant_traits": sorted(normalized_scores.items(), key=lambda x: x[1], reverse=True)[:3]
        }
    
    def _generate_style_summary(self, analysis: Dict) -> str:
        """Generate a human-readable style summary"""
        writing_style = analysis.get('writing_style', {})
        personality = analysis.get('personality_indicators', {})
        authenticity = analysis.get('authenticity_markers', {})
        
        # Build style description
        summary_parts = []
        
        # Sentence structure
        avg_length = writing_style.get('avg_sentence_length', 0)
        if avg_length < 10:
            summary_parts.append("concise, punchy statements")
        elif avg_length < 20:
            summary_parts.append("clear, direct communication")
        else:
            summary_parts.append("detailed, comprehensive explanations")
        
        # Emotional tone
        sentiment = writing_style.get('sentiment_profile', {})
        if sentiment.get('positive', 0) > sentiment.get('negative', 0) * 2:
            summary_parts.append("optimistic tone")
        elif sentiment.get('negative', 0) > sentiment.get('positive', 0):
            summary_parts.append("critical/realistic perspective")
        
        # Authenticity level
        auth_level = authenticity.get('personal_communication_level', 'low')
        if auth_level == 'high':
            summary_parts.append("highly personal and authentic")
        elif auth_level == 'medium':
            summary_parts.append("moderately personal")
        
        # Profanity usage
        if writing_style.get('profanity_rate', 0) > 0.1:
            summary_parts.append("occasional strong language for emphasis")
        
        return ", ".join(summary_parts) if summary_parts else "neutral communication style"
    
    # Helper methods
    def _extract_cluster_terms(self, cluster_tweets: List[str], feature_names: np.ndarray, cluster_center: np.ndarray) -> List[str]:
        """Extract top terms for a topic cluster"""
        top_indices = cluster_center.argsort()[::-1][:10]
        return [feature_names[i] for i in top_indices]
    
    def _categorize_topics(self, top_terms: List[Tuple[str, float]]) -> Dict:
        """Categorize topics into business, technical, personal, etc."""
        categories = {
            'business': ['business', 'startup', 'revenue', 'growth', 'customer', 'market', 'product', 'sales', 'marketing'],
            'technical': ['code', 'programming', 'software', 'development', 'api', 'database', 'algorithm', 'tech'],
            'personal': ['life', 'family', 'personal', 'feeling', 'experience', 'story', 'today', 'yesterday'],
            'advice': ['advice', 'tip', 'should', 'recommend', 'suggest', 'learn', 'important', 'remember']
        }
        
        category_scores = defaultdict(float)
        
        for term, score in top_terms[:30]:
            for category, keywords in categories.items():
                if any(keyword in term.lower() for keyword in keywords):
                    category_scores[category] += score
        
        return dict(category_scores)
    
    def _calculate_technical_ratio(self, tweet_texts: List[str]) -> float:
        """Calculate ratio of technical content"""
        technical_terms = ['api', 'code', 'programming', 'software', 'development', 'algorithm', 'database', 'framework', 'library', 'deployment']
        
        technical_count = 0
        for text in tweet_texts:
            if any(term in text.lower() for term in technical_terms):
                technical_count += 1
        
        return technical_count / len(tweet_texts) if tweet_texts else 0
    
    def _identify_high_engagement_patterns(self, high_engagement_tweets: List[Dict]) -> List[str]:
        """Identify common patterns in high-engagement content"""
        patterns = []
        
        if not high_engagement_tweets:
            return patterns
        
        texts = [tweet['text'] for tweet in high_engagement_tweets]
        
        # Common patterns
        if sum(1 for text in texts if '?' in text) / len(texts) > 0.3:
            patterns.append("Questions generate high engagement")
        
        if sum(1 for text in texts if text.count('!') > 1) / len(texts) > 0.2:
            patterns.append("Multiple exclamations increase engagement")
        
        if sum(1 for text in texts if len(re.findall(r'\d+', text)) > 0) / len(texts) > 0.4:
            patterns.append("Specific numbers/metrics perform well")
        
        return patterns
    
    def _calculate_consistency_score(self, dates: List) -> float:
        """Calculate posting consistency score"""
        if len(dates) < 2:
            return 0
        
        # Calculate time differences
        sorted_dates = sorted(dates)
        time_diffs = [(sorted_dates[i+1] - sorted_dates[i]).total_seconds() for i in range(len(sorted_dates)-1)]
        
        # Lower variance = higher consistency
        if not time_diffs:
            return 0
        
        mean_diff = np.mean(time_diffs)
        variance = np.var(time_diffs)
        
        # Normalize to 0-1 score
        consistency = 1 / (1 + variance / (mean_diff ** 2)) if mean_diff > 0 else 0
        return min(consistency, 1.0)

def analyze_all_users(user_data_dict: Dict[str, Dict]) -> Dict[str, Dict]:
    """Analyze patterns for multiple users"""
    analyzer = CommunicationPatternAnalyzer()
    results = {}
    
    for username, user_data in user_data_dict.items():
        if user_data:
            print(f"Analyzing @{username}...")
            results[username] = analyzer.analyze_user_patterns(user_data)
        else:
            results[username] = {"error": "No user data available"}
    
    return results