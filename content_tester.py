"""
Content Testing and Validation System
Tests generated prompts and validates output quality against original patterns
"""

import json
import time
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import openai
import numpy as np
from textblob import TextBlob
from config import Config
from pattern_analyzer import CommunicationPatternAnalyzer

class ContentValidationSystem:
    def __init__(self):
        """Initialize the content validation system"""
        self.analyzer = CommunicationPatternAnalyzer()
        self.openai_available = bool(Config.OPENAI_API_KEY)
        
        if self.openai_available:
            openai.api_key = Config.OPENAI_API_KEY
        
        self.test_requests = self._generate_test_requests()
        
    def test_generated_prompt(self, system_prompt: str, target_username: str, original_analysis: Dict) -> Dict:
        """
        Test a generated system prompt against quality benchmarks
        
        Args:
            system_prompt: The generated system prompt to test
            target_username: Username the prompt was based on
            original_analysis: Original pattern analysis for comparison
            
        Returns:
            Validation results and quality scores
        """
        print(f"🧪 Testing generated prompt for @{target_username}...")
        
        if not self.openai_available:
            return self._mock_validation_results(system_prompt, original_analysis)
        
        # Generate test content
        test_results = []
        
        for i, test_request in enumerate(self.test_requests[:5], 1):
            print(f"  Test {i}/5: {test_request['description']}")
            
            try:
                # Generate content using the prompt
                generated_content = self._generate_test_content(system_prompt, test_request)
                
                # Analyze the generated content
                content_analysis = self._analyze_generated_content(generated_content)
                
                # Compare against original patterns
                similarity_score = self._calculate_pattern_similarity(content_analysis, original_analysis)
                
                test_result = {
                    "test_id": i,
                    "description": test_request['description'],
                    "request": test_request['prompt'],
                    "generated_content": generated_content,
                    "content_analysis": content_analysis,
                    "similarity_score": similarity_score,
                    "quality_score": self._calculate_quality_score(content_analysis, test_request),
                    "platform_compliance": self._check_platform_compliance(generated_content, test_request['platform'])
                }
                
                test_results.append(test_result)
                
                # Rate limiting
                time.sleep(1)
                
            except Exception as e:
                print(f"    ❌ Test {i} failed: {str(e)}")
                test_results.append({
                    "test_id": i,
                    "description": test_request['description'],
                    "error": str(e)
                })
        
        # Calculate overall metrics
        overall_results = self._calculate_overall_metrics(test_results, original_analysis)
        
        # Save test results
        self._save_test_results(overall_results, target_username)
        
        return overall_results
    
    def _generate_test_content(self, system_prompt: str, test_request: Dict) -> str:
        """Generate content using OpenAI API with the system prompt"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": test_request['prompt']}
                ],
                max_tokens=300,
                temperature=Config.TEMPERATURE
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            # Fallback content for testing structure
            return f"Generated content for: {test_request['description']} (OpenAI Error: {str(e)})"
    
    def _analyze_generated_content(self, content: str) -> Dict:
        """Analyze generated content for pattern matching"""
        if not content:
            return {"error": "No content to analyze"}
        
        # Use existing pattern analyzer on the generated content
        mock_tweet_data = [{
            'text': content,
            'engagement': {'likes': 0, 'retweets': 0, 'replies': 0, 'quotes': 0},
            'timestamp': datetime.now().isoformat(),
            'thread': False,
            'metrics': {'total_engagement': 0, 'engagement_rate': 0}
        }]
        
        mock_user_data = {
            'username': 'generated',
            'tweets': mock_tweet_data
        }
        
        return self.analyzer.analyze_user_patterns(mock_user_data)
    
    def _calculate_pattern_similarity(self, generated_analysis: Dict, original_analysis: Dict) -> float:
        """Calculate similarity score between generated and original patterns"""
        if generated_analysis.get('error') or original_analysis.get('error'):
            return 0.0
        
        similarity_components = []
        
        # Writing style similarity
        gen_style = generated_analysis.get('writing_style', {})
        orig_style = original_analysis.get('writing_style', {})
        
        # Compare key metrics
        style_metrics = ['avg_sentence_length', 'complexity_score', 'profanity_rate', 'question_rate', 'exclamation_rate']
        
        for metric in style_metrics:
            gen_val = gen_style.get(metric, 0)
            orig_val = orig_style.get(metric, 0)
            
            if orig_val > 0:
                # Calculate percentage similarity
                diff_ratio = abs(gen_val - orig_val) / orig_val
                similarity = max(0, 1 - diff_ratio)
                similarity_components.append(similarity)
        
        # Authenticity similarity
        gen_auth = generated_analysis.get('authenticity_markers', {}).get('authenticity_score', 0)
        orig_auth = original_analysis.get('authenticity_markers', {}).get('authenticity_score', 0)
        
        if orig_auth > 0:
            auth_similarity = 1 - abs(gen_auth - orig_auth) / orig_auth
            similarity_components.append(auth_similarity * 2)  # Weight authenticity higher
        
        return np.mean(similarity_components) if similarity_components else 0.0
    
    def _calculate_quality_score(self, content_analysis: Dict, test_request: Dict) -> Dict:
        """Calculate quality score for generated content"""
        scores = {
            "authenticity": 0,
            "engagement_potential": 0,
            "value_delivery": 0,
            "platform_optimization": 0
        }
        
        if content_analysis.get('error'):
            return scores
        
        # Authenticity score
        auth_markers = content_analysis.get('authenticity_markers', {})
        scores["authenticity"] = min(auth_markers.get('authenticity_score', 0) * 100, 100)
        
        # Engagement potential (based on known patterns)
        writing_style = content_analysis.get('writing_style', {})
        engagement_indicators = 0
        
        if writing_style.get('question_rate', 0) > 0:
            engagement_indicators += 20
        if writing_style.get('exclamation_rate', 0) > 0:
            engagement_indicators += 15
        if auth_markers.get('markers', {}).get('specific_details', 0) > 0:
            engagement_indicators += 25
        
        scores["engagement_potential"] = min(engagement_indicators, 100)
        
        # Value delivery (basic heuristics)
        content = test_request.get('generated_content', '')
        value_indicators = 0
        
        if any(word in content.lower() for word in ['how', 'why', 'because', 'tip', 'advice', 'learn']):
            value_indicators += 30
        if re.search(r'\d+', content):  # Contains numbers/data
            value_indicators += 20
        if len(content.split()) > 10:  # Substantial content
            value_indicators += 20
        
        scores["value_delivery"] = min(value_indicators, 100)
        
        # Platform optimization
        platform = test_request.get('platform', 'twitter')
        if platform == 'twitter' and len(content) <= 280:
            scores["platform_optimization"] = 100
        elif platform == 'linkedin' and len(content) <= 1300:
            scores["platform_optimization"] = 100
        else:
            scores["platform_optimization"] = 50
        
        return scores
    
    def _check_platform_compliance(self, content: str, platform: str) -> Dict:
        """Check if content meets platform requirements"""
        compliance = {
            "character_limit": False,
            "format_appropriate": True,
            "guidelines_compliant": True
        }
        
        if platform == 'twitter':
            compliance["character_limit"] = len(content) <= 280
        elif platform == 'linkedin':
            compliance["character_limit"] = len(content) <= 1300
        elif platform == 'thread':
            # Check if it's formatted as a thread
            compliance["format_appropriate"] = '1/' in content or '\n\n' in content
        
        # Basic content guidelines check
        problematic_content = ['buy now', 'click here', 'guarantee', 'make money fast']
        if any(phrase in content.lower() for phrase in problematic_content):
            compliance["guidelines_compliant"] = False
        
        return compliance
    
    def _calculate_overall_metrics(self, test_results: List[Dict], original_analysis: Dict) -> Dict:
        """Calculate overall validation metrics"""
        valid_results = [r for r in test_results if not r.get('error')]
        
        if not valid_results:
            return {"error": "No valid test results"}
        
        # Calculate averages
        avg_similarity = np.mean([r.get('similarity_score', 0) for r in valid_results])
        
        # Quality scores
        quality_scores = []
        for result in valid_results:
            quality_score = result.get('quality_score', {})
            if isinstance(quality_score, dict):
                avg_quality = np.mean(list(quality_score.values()))
                quality_scores.append(avg_quality)
        
        avg_quality = np.mean(quality_scores) if quality_scores else 0
        
        # Compliance rate
        compliance_count = sum(1 for r in valid_results 
                             if r.get('platform_compliance', {}).get('character_limit', False))
        compliance_rate = compliance_count / len(valid_results) if valid_results else 0
        
        # Performance grade
        overall_score = (avg_similarity * 0.4 + avg_quality/100 * 0.4 + compliance_rate * 0.2) * 100
        grade = self._score_to_grade(overall_score)
        
        return {
            "test_summary": {
                "total_tests": len(test_results),
                "successful_tests": len(valid_results),
                "overall_score": overall_score,
                "grade": grade
            },
            "metrics": {
                "average_similarity_score": avg_similarity * 100,
                "average_quality_score": avg_quality,
                "platform_compliance_rate": compliance_rate * 100,
                "authenticity_consistency": self._calculate_authenticity_consistency(valid_results, original_analysis)
            },
            "detailed_results": test_results,
            "recommendations": self._generate_recommendations(valid_results, original_analysis),
            "validation_timestamp": datetime.now().isoformat()
        }
    
    def _calculate_authenticity_consistency(self, results: List[Dict], original_analysis: Dict) -> float:
        """Calculate how consistently the generated content matches authenticity patterns"""
        orig_auth_score = original_analysis.get('authenticity_markers', {}).get('authenticity_score', 0)
        
        generated_auth_scores = []
        for result in results:
            content_analysis = result.get('content_analysis', {})
            auth_score = content_analysis.get('authenticity_markers', {}).get('authenticity_score', 0)
            generated_auth_scores.append(auth_score)
        
        if not generated_auth_scores or orig_auth_score == 0:
            return 0
        
        # Calculate how close generated scores are to original
        differences = [abs(score - orig_auth_score) for score in generated_auth_scores]
        avg_difference = np.mean(differences)
        
        # Convert to consistency percentage
        consistency = max(0, 1 - avg_difference) * 100
        return consistency
    
    def _generate_recommendations(self, results: List[Dict], original_analysis: Dict) -> List[str]:
        """Generate recommendations for prompt improvement"""
        recommendations = []
        
        if not results:
            return ["Unable to generate recommendations - no test results available"]
        
        # Analyze common issues
        low_similarity_count = sum(1 for r in results if r.get('similarity_score', 0) < 0.6)
        if low_similarity_count > len(results) * 0.5:
            recommendations.append("Consider refining communication style guidelines - similarity scores are low")
        
        compliance_issues = sum(1 for r in results 
                              if not r.get('platform_compliance', {}).get('character_limit', True))
        if compliance_issues > 0:
            recommendations.append("Add stronger character limit enforcement for platform compliance")
        
        # Quality analysis
        quality_scores = []
        for result in results:
            quality = result.get('quality_score', {})
            if isinstance(quality, dict):
                quality_scores.extend(quality.values())
        
        if quality_scores and np.mean(quality_scores) < 60:
            recommendations.append("Focus on improving content value delivery and engagement patterns")
        
        # Authenticity check
        orig_auth = original_analysis.get('authenticity_markers', {}).get('authenticity_score', 0)
        if orig_auth > 0.7:
            recommendations.append("Maintain high authenticity standards - original user shows strong personal communication")
        
        return recommendations or ["System prompt appears to be performing well across test scenarios"]
    
    def _score_to_grade(self, score: float) -> str:
        """Convert numeric score to letter grade"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"
    
    def _generate_test_requests(self) -> List[Dict]:
        """Generate standard test requests for validation"""
        return [
            {
                "description": "Business insight tweet",
                "prompt": "Share an insight about startup growth that includes a specific example or metric",
                "platform": "twitter",
                "expected_elements": ["specific_metric", "actionable_insight"]
            },
            {
                "description": "Personal experience thread",
                "prompt": "Write a Twitter thread about learning from a mistake, including personal details",
                "platform": "thread", 
                "expected_elements": ["personal_story", "vulnerability", "lesson_learned"]
            },
            {
                "description": "Technical advice post",
                "prompt": "Give advice about a technical topic you're knowledgeable about",
                "platform": "twitter",
                "expected_elements": ["expertise", "specific_advice", "professional_tone"]
            },
            {
                "description": "Motivational content",
                "prompt": "Create motivational content that's authentic and not generic",
                "platform": "twitter",
                "expected_elements": ["authenticity", "specific_example", "actionable"]
            },
            {
                "description": "LinkedIn professional post",
                "prompt": "Write a LinkedIn post sharing a professional insight with specific details",
                "platform": "linkedin",
                "expected_elements": ["professional_tone", "specific_details", "value_delivery"]
            }
        ]
    
    def _mock_validation_results(self, system_prompt: str, original_analysis: Dict) -> Dict:
        """Generate mock validation results when OpenAI API is not available"""
        print("⚠️  OpenAI API not available - generating mock validation results")
        
        # Simulate reasonable scores based on prompt quality
        prompt_length = len(system_prompt)
        authenticity_score = original_analysis.get('authenticity_markers', {}).get('authenticity_score', 0.5)
        
        # Mock overall score based on prompt characteristics
        base_score = 75 if prompt_length > 5000 else 65
        authenticity_bonus = authenticity_score * 20
        overall_score = min(base_score + authenticity_bonus, 95)
        
        return {
            "test_summary": {
                "total_tests": 5,
                "successful_tests": 5,
                "overall_score": overall_score,
                "grade": self._score_to_grade(overall_score)
            },
            "metrics": {
                "average_similarity_score": 80.0,
                "average_quality_score": 75.0,
                "platform_compliance_rate": 100.0,
                "authenticity_consistency": authenticity_score * 100
            },
            "detailed_results": [{"mock": True, "note": "OpenAI API required for actual testing"}],
            "recommendations": [
                "Install OpenAI API key for comprehensive testing",
                f"Prompt appears well-structured ({prompt_length} characters)",
                "Consider testing with actual content generation"
            ],
            "validation_timestamp": datetime.now().isoformat(),
            "note": "Mock results - OpenAI API required for actual validation"
        }
    
    def _save_test_results(self, results: Dict, username: str):
        """Save test results to file"""
        Config.create_directories()
        
        filename = f"{Config.OUTPUT_DIR}/validation_results_{username}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        print(f"💾 Validation results saved to {filename}")

def validate_prompt_from_file(prompt_file: str, username: str, analysis_file: str = None) -> Dict:
    """Validate a prompt file against original analysis"""
    validator = ContentValidationSystem()
    
    # Load prompt
    try:
        with open(prompt_file, 'r', encoding='utf-8') as f:
            system_prompt = f.read()
    except FileNotFoundError:
        return {"error": f"Prompt file not found: {prompt_file}"}
    
    # Load analysis
    if analysis_file:
        try:
            with open(analysis_file, 'r', encoding='utf-8') as f:
                original_analysis = json.load(f)
        except FileNotFoundError:
            return {"error": f"Analysis file not found: {analysis_file}"}
    else:
        # Try to load from default location
        try:
            from data_collector import TwitterDataCollector
            collector = TwitterDataCollector()
            user_data = collector.load_user_data(username)
            if user_data:
                original_analysis = CommunicationPatternAnalyzer().analyze_user_patterns(user_data)
            else:
                return {"error": f"No cached analysis found for {username}"}
        except:
            return {"error": "Could not load analysis data"}
    
    return validator.test_generated_prompt(system_prompt, username, original_analysis)