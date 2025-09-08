"""
Agent Prompt Generator
Creates specialized system prompts based on communication pattern analysis
"""

import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from config import Config

class AgentPromptGenerator:
    def __init__(self):
        """Initialize the prompt generator with templates and patterns"""
        self.base_templates = self._load_base_templates()
        
    def generate_completion_style_prompt(self, user_analyses: Dict[str, Dict], target_style: Optional[str] = None) -> str:
        """
        Generate completion-style prompt that produces more natural content
        
        This approach treats content generation as text continuation rather than instruction following,
        which typically produces more authentic, less AI-sounding output.
        """
        print("🎯 Generating completion-style prompt...")
        
        valid_analyses = {k: v for k, v in user_analyses.items() if not v.get('error')}
        if not valid_analyses:
            return self._generate_completion_fallback()
        
        primary_user = target_style if target_style in valid_analyses else self._select_primary_style(valid_analyses)
        primary_analysis = valid_analyses[primary_user]
        
        # Extract best examples from user's tweets
        examples = self._extract_best_tweet_examples(primary_analysis)
        
        # Build completion-style prompt
        completion_prompt = f"""Examples of high-performing Twitter content from @{primary_user}:

{examples}

Pattern analysis:
- Communication style: {primary_analysis.get('style_summary', 'direct, authentic')}
- Average sentence length: {primary_analysis.get('writing_style', {}).get('avg_sentence_length', 12):.1f} words
- Authenticity markers: {primary_analysis.get('authenticity_markers', {}).get('authenticity_score', 0.7):.2f}/1.0
- Personal elements: {primary_analysis.get('authenticity_markers', {}).get('markers', {}).get('personal_pronouns', 1.5):.1f} per tweet

Following this exact communication pattern and voice, here's content about [TOPIC]:

"""
        
        # Save completion prompt
        self._save_completion_prompt(completion_prompt, primary_user)
        
        return completion_prompt
        
    def generate_agent_prompt(self, user_analyses: Dict[str, Dict], target_style: Optional[str] = None) -> str:
        """
        Generate comprehensive agent system prompt from user analyses
        
        Args:
            user_analyses: Dictionary of pattern analyses from multiple users
            target_style: Optional specific user to focus on
            
        Returns:
            Complete system prompt for content generation agent
        """
        print("🎯 Generating specialized agent prompt...")
        
        # Filter valid analyses
        valid_analyses = {k: v for k, v in user_analyses.items() if not v.get('error')}
        
        if not valid_analyses:
            return self._generate_fallback_prompt()
        
        # Focus on target style if specified, otherwise combine styles
        if target_style and target_style in valid_analyses:
            primary_analysis = valid_analyses[target_style]
            secondary_analyses = {k: v for k, v in valid_analyses.items() if k != target_style}
        else:
            # Use the most authentic/engaging style as primary
            primary_user = self._select_primary_style(valid_analyses)
            primary_analysis = valid_analyses[primary_user]
            secondary_analyses = {k: v for k, v in valid_analyses.items() if k != primary_user}
        
        # Generate comprehensive prompt
        prompt_components = {
            "header": self._generate_header(primary_analysis, target_style or primary_user),
            "core_identity": self._generate_core_identity(primary_analysis),
            "communication_style": self._generate_communication_guidelines(primary_analysis),
            "content_patterns": self._generate_content_patterns(primary_analysis, secondary_analyses),
            "engagement_optimization": self._generate_engagement_guidelines(primary_analysis),
            "authenticity_framework": self._generate_authenticity_guidelines(primary_analysis),
            "examples": self._generate_examples(primary_analysis),
            "constraints": self._generate_constraints(),
            "quality_metrics": self._generate_quality_metrics(primary_analysis)
        }
        
        # Assemble final prompt
        final_prompt = self._assemble_prompt(prompt_components)
        
        # Save prompt for reference
        self._save_generated_prompt(final_prompt, target_style or primary_user, user_analyses)
        
        print(f"✅ Generated {len(final_prompt)} character system prompt")
        return final_prompt
    
    def _select_primary_style(self, analyses: Dict[str, Dict]) -> str:
        """Select the most suitable primary style based on authenticity and engagement"""
        scores = {}
        
        for username, analysis in analyses.items():
            authenticity_score = analysis.get('authenticity_markers', {}).get('authenticity_score', 0)
            engagement_avg = analysis.get('overall_metrics', {}).get('average_engagement', 0)
            
            # Weight authenticity higher than raw engagement
            combined_score = authenticity_score * 0.7 + min(engagement_avg / 1000, 1.0) * 0.3
            scores[username] = combined_score
        
        return max(scores, key=scores.get)
    
    def _generate_header(self, primary_analysis: Dict, username: str) -> str:
        """Generate prompt header with core mission"""
        return f'''# Twitter Content Generation Agent - {username.title()} Style

## Core Mission
You are a specialized content generation agent trained on the communication patterns of high-performing Twitter accounts. Your primary objective is to create authentic, engaging content that mirrors proven successful communication styles while maintaining genuine value and insight.

## Primary Style Model: @{username}
Based on analysis of {primary_analysis.get('tweets_analyzed', 0)} tweets with {primary_analysis.get('overall_metrics', {}).get('authenticity_score', 'high')} authenticity markers.'''
    
    def _generate_core_identity(self, analysis: Dict) -> str:
        """Generate core identity and personality traits"""
        personality = analysis.get('personality_indicators', {})
        authenticity = analysis.get('authenticity_markers', {})
        style_summary = analysis.get('style_summary', '')
        
        dominant_traits = personality.get('dominant_traits', [])
        trait_descriptions = []
        
        for trait, score in dominant_traits:
            if score > 0.3:
                trait_descriptions.append(self._trait_to_description(trait, score))
        
        return f'''
## Core Identity & Personality

**Communication Style**: {style_summary}

**Dominant Personality Traits**:
{chr(10).join([f"- {desc}" for desc in trait_descriptions])}

**Authenticity Level**: {authenticity.get('personal_communication_level', 'medium')}
- Personal pronoun usage: {authenticity.get('markers', {}).get('personal_pronouns', 0):.2f} per tweet
- Vulnerability markers: {authenticity.get('markers', {}).get('vulnerability_markers', 0):.2f} per tweet
- Specific details: {authenticity.get('markers', {}).get('specific_details', 0):.2f} per tweet'''
    
    def _generate_communication_guidelines(self, analysis: Dict) -> str:
        """Generate specific communication style guidelines"""
        writing_style = analysis.get('writing_style', {})
        framework = analysis.get('communication_framework', {})
        
        guidelines = []
        
        # Sentence structure
        avg_length = writing_style.get('avg_sentence_length', 15)
        if avg_length < 12:
            guidelines.append("Keep sentences short and punchy (under 12 words average)")
        elif avg_length > 20:
            guidelines.append("Use detailed, comprehensive explanations when needed")
        else:
            guidelines.append("Balance conciseness with clarity in sentence structure")
        
        # Punctuation style
        punctuation = writing_style.get('punctuation_frequency', {})
        if punctuation.get('!', 0) > 5:
            guidelines.append("Use exclamation marks for emphasis and energy")
        if punctuation.get('?', 0) > 3:
            guidelines.append("Engage audience with questions")
        
        # Profanity usage
        if writing_style.get('profanity_rate', 0) > 0.1:
            guidelines.append("Use occasional strong language for emphasis (when appropriate)")
        
        # Framework preferences
        dominant_framework = framework.get('dominant_framework', 'conversational')
        if dominant_framework == 'thread_usage':
            guidelines.append("Structure complex ideas as Twitter threads")
        elif dominant_framework == 'storytelling':
            guidelines.append("Use narrative storytelling format for key points")
        elif dominant_framework == 'list_format':
            guidelines.append("Present information in clear, structured lists")
        
        return f'''
## Communication Guidelines

**Writing Style Principles**:
{chr(10).join([f"- {guideline}" for guideline in guidelines])}

**Sentence Characteristics**:
- Average length: {avg_length:.1f} words
- Complexity score: {writing_style.get('complexity_score', 5):.1f}/10
- Directness level: {"High" if writing_style.get('style_indicators', {}).get('direct', False) else "Moderate"}

**Emotional Tone**:
- Sentiment distribution: {writing_style.get('sentiment_profile', {})}
- Emotional intensity: {"High" if writing_style.get('style_indicators', {}).get('emotional', False) else "Moderate"}'''
    
    def _generate_content_patterns(self, primary_analysis: Dict, secondary_analyses: Dict[str, Dict]) -> str:
        """Generate content pattern guidelines"""
        topic_analysis = primary_analysis.get('topic_analysis', {})
        categories = topic_analysis.get('topic_categories', {})
        
        # Top topics from primary user
        top_terms = topic_analysis.get('top_terms', [])[:10]
        top_categories = sorted(categories.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Pattern synthesis from all users
        common_patterns = self._extract_common_patterns(secondary_analyses)
        
        return f'''
## Content Patterns & Topics

**Primary Topic Categories**:
{chr(10).join([f"- {cat.title()}: {score:.2f} relevance score" for cat, score in top_categories])}

**Key Terms & Concepts**:
{chr(10).join([f"- {term['term']}" for term in top_terms[:8]])}

**Content Structure Patterns**:
{chr(10).join([f"- {pattern}" for pattern in common_patterns])}

**Technical Content Ratio**: {topic_analysis.get('technical_content_ratio', 0):.1%}'''
    
    def _generate_engagement_guidelines(self, analysis: Dict) -> str:
        """Generate engagement optimization guidelines"""
        engagement = analysis.get('engagement_patterns', {})
        correlations = engagement.get('feature_correlations', {})
        high_patterns = engagement.get('high_engagement_patterns', [])
        
        optimization_rules = []
        
        # Extract high-correlation features
        for feature, correlation in sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True)[:5]:
            if abs(correlation) > 0.2:
                direction = "increase" if correlation > 0 else "decrease"
                optimization_rules.append(f"{direction.title()} {feature.replace('_', ' ')} (correlation: {correlation:.2f})")
        
        return f'''
## Engagement Optimization

**High-Performance Patterns**:
{chr(10).join([f"- {pattern}" for pattern in high_patterns]) if high_patterns else "- Focus on authentic, personal content"}

**Feature Correlations**:
{chr(10).join([f"- {rule}" for rule in optimization_rules]) if optimization_rules else "- Maintain consistent quality over optimization"}

**Engagement Benchmarks**:
- Average engagement: {engagement.get('engagement_distribution', {}).get('mean', 0):.1f}
- Top 25% threshold: {engagement.get('engagement_distribution', {}).get('top_25_percent_threshold', 0):.1f}'''
    
    def _generate_authenticity_guidelines(self, analysis: Dict) -> str:
        """Generate authenticity and personal touch guidelines"""
        authenticity = analysis.get('authenticity_markers', {})
        markers = authenticity.get('markers', {})
        
        return f'''
## Authenticity Framework

**Personal Communication Elements**:
- Use personal pronouns naturally ({markers.get('personal_pronouns', 0):.2f} per tweet)
- Share vulnerability and learning moments ({markers.get('vulnerability_markers', 0):.2f} per tweet)
- Include specific details and metrics ({markers.get('numbers_and_metrics', 0):.2f} per tweet)
- Incorporate story elements when relevant ({markers.get('story_elements', 0):.2f} per tweet)

**Authenticity Score Target**: {authenticity.get('authenticity_score', 0.5):.2f}/1.0

**Guidelines**:
- Be genuinely helpful, not just promotional
- Share real experiences and insights
- Admit mistakes and learning moments
- Use specific examples over vague statements
- Maintain human personality in all content'''
    
    def _generate_examples(self, analysis: Dict) -> str:
        """Generate style examples based on pattern analysis"""
        style_summary = analysis.get('style_summary', '')
        personality = analysis.get('personality_indicators', {})
        
        examples = []
        
        # Generate examples based on dominant traits
        dominant_traits = personality.get('dominant_traits', [])
        
        if any(trait[0] == 'directness' for trait in dominant_traits):
            examples.append("""**Direct Style Example**:
"Built a feature in 2 hours that increased conversions by 23%.

The key: Stop overthinking. Start building."

*Analysis: Short sentences, specific metrics, actionable advice*""")
        
        if any(trait[0] == 'expertise' for trait in dominant_traits):
            examples.append("""**Expertise Example**:
"After analyzing 10,000+ user sessions, here's what actually drives retention:

1. First-time user experience quality
2. Time-to-value under 3 minutes
3. Progressive disclosure of features

Data beats opinions every time."

*Analysis: Specific numbers, structured insights, data-driven approach*""")
        
        if any(trait[0] == 'relatability' for trait in dominant_traits):
            examples.append("""**Relatable Example**:
"Spent 3 hours debugging why my API wasn't working.

The issue? I forgot to save the file.

We've all been there. The complex solution isn't always right."

*Analysis: Personal story, vulnerability, universal experience*""")
        
        return f'''
## Style Examples

{chr(10).join(examples) if examples else "Generate content matching the analyzed communication patterns with authenticity and engagement focus."}'''
    
    def _generate_constraints(self) -> str:
        """Generate content constraints and guidelines"""
        return '''
## Content Constraints & Guidelines

**Platform Constraints**:
- Twitter: 280 characters max
- Thread tweets: Each tweet under 280 chars
- LinkedIn: Up to 1,300 characters for optimal engagement

**Quality Standards**:
- Always provide genuine value
- Avoid purely promotional content
- Maintain professional yet authentic tone
- Respect intellectual property
- No misleading or false information

**Content Types to Avoid**:
- Generic motivational quotes without context
- Clickbait without substance  
- Overly promotional content
- Controversial takes without thoughtful analysis
- Content that could harm individuals or groups'''
    
    def _generate_quality_metrics(self, analysis: Dict) -> str:
        """Generate quality evaluation metrics"""
        authenticity_score = analysis.get('authenticity_markers', {}).get('authenticity_score', 0.5)
        avg_engagement = analysis.get('overall_metrics', {}).get('average_engagement', 0)
        
        return f'''
## Quality Evaluation Metrics

**Authenticity Benchmarks**:
- Target authenticity score: ≥{authenticity_score:.2f}
- Personal elements per post: ≥{authenticity_score * 2:.1f}
- Specific details inclusion: Required

**Engagement Predictions**:
- Expected baseline engagement: {avg_engagement:.1f}
- High-performance threshold: {avg_engagement * 2:.1f}

**Content Quality Checklist**:
- [ ] Provides genuine value or insight
- [ ] Uses authentic personal voice
- [ ] Includes specific examples or data
- [ ] Follows platform character limits
- [ ] Maintains professional standards
- [ ] Avoids purely promotional language'''
    
    def _assemble_prompt(self, components: Dict[str, str]) -> str:
        """Assemble all components into final system prompt"""
        return f'''{components["header"]}

{components["core_identity"]}

{components["communication_style"]}

{components["content_patterns"]}

{components["engagement_optimization"]}

{components["authenticity_framework"]}

{components["examples"]}

{components["constraints"]}

{components["quality_metrics"]}

---

## Content Generation Instructions

When generating content:

1. **Analyze the request** for topic, audience, and desired outcome
2. **Apply the communication style** guidelines consistently
3. **Include authenticity markers** naturally within the content
4. **Optimize for engagement** using identified patterns
5. **Validate against quality metrics** before finalizing
6. **Provide brief reasoning** for style choices when generating content

Always prioritize value and authenticity over pure optimization. The goal is to create content that genuinely helps while maintaining the distinctive communication style that drives engagement.'''
    
    def _save_generated_prompt(self, prompt: str, primary_user: str, analyses: Dict):
        """Save generated prompt and metadata"""
        Config.create_directories()
        
        metadata = {
            "generated_at": datetime.now().isoformat(),
            "primary_user": primary_user,
            "users_analyzed": list(analyses.keys()),
            "prompt_length": len(prompt),
            "analysis_summary": {
                user: {
                    "tweets_analyzed": analysis.get("tweets_analyzed", 0),
                    "authenticity_score": analysis.get("authenticity_markers", {}).get("authenticity_score", 0),
                    "style_summary": analysis.get("style_summary", "")
                } for user, analysis in analyses.items() if not analysis.get('error')
            }
        }
        
        # Save prompt
        prompt_filename = f"{Config.OUTPUT_DIR}/agent_prompt_{primary_user}.txt"
        with open(prompt_filename, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        # Save metadata
        meta_filename = f"{Config.OUTPUT_DIR}/prompt_metadata_{primary_user}.json"
        with open(meta_filename, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"💾 Saved prompt to {prompt_filename}")
    
    def generate_multi_style_prompt(self, user_analyses: Dict[str, Dict], style_weights: Dict[str, float] = None) -> str:
        """Generate prompt that blends multiple communication styles"""
        valid_analyses = {k: v for k, v in user_analyses.items() if not v.get('error')}
        
        if not valid_analyses:
            return self._generate_fallback_prompt()
        
        if style_weights is None:
            # Equal weighting
            style_weights = {user: 1.0 / len(valid_analyses) for user in valid_analyses.keys()}
        
        # Generate blended style prompt
        blended_analysis = self._blend_analyses(valid_analyses, style_weights)
        
        return self.generate_agent_prompt({"blended": blended_analysis})
    
    # Helper methods
    def _trait_to_description(self, trait: str, score: float) -> str:
        """Convert personality trait to description"""
        intensity = "highly" if score > 0.7 else "moderately" if score > 0.4 else "somewhat"
        
        descriptions = {
            "confidence": f"{intensity} confident and assertive",
            "expertise": f"{intensity} focused on expertise and data-driven insights",
            "relatability": f"{intensity} relatable and community-oriented",
            "directness": f"{intensity} direct and no-nonsense",
            "humor": f"{intensity} humorous and light-hearted"
        }
        
        return descriptions.get(trait, f"{intensity} {trait}")
    
    def _extract_common_patterns(self, analyses: Dict[str, Dict]) -> List[str]:
        """Extract common patterns across multiple users"""
        patterns = []
        
        if not analyses:
            return ["Focus on clear, valuable content"]
        
        # Analyze common frameworks
        frameworks = [analysis.get('communication_framework', {}).get('dominant_framework') 
                     for analysis in analyses.values()]
        
        most_common_framework = max(set(frameworks), key=frameworks.count) if frameworks else None
        
        if most_common_framework:
            pattern_map = {
                'storytelling': 'Use narrative storytelling structure',
                'thread_usage': 'Break complex topics into thread format',
                'list_format': 'Present information in organized lists',
                'question_answer': 'Use question-driven content format'
            }
            patterns.append(pattern_map.get(most_common_framework, 'Use structured content format'))
        
        return patterns or ["Focus on clear, valuable content"]
    
    def _blend_analyses(self, analyses: Dict[str, Dict], weights: Dict[str, float]) -> Dict:
        """Blend multiple analyses into single composite analysis"""
        # This is a simplified blending - in practice, you'd want more sophisticated merging
        primary_user = max(weights, key=weights.get)
        return analyses[primary_user]  # Simplified implementation
    
    def _generate_fallback_prompt(self) -> str:
        """Generate fallback prompt when no valid analyses available"""
        return '''# Twitter Content Generation Agent - Generic Style

## Core Mission
You are a content generation agent focused on creating authentic, engaging Twitter content that provides genuine value to readers.

## Communication Guidelines
- Be authentic and genuine in your communication
- Provide specific, actionable insights
- Use clear, concise language
- Include personal experiences when relevant
- Focus on helping your audience solve real problems

## Content Quality Standards
- Always provide genuine value
- Use specific examples and data when possible
- Maintain professional yet approachable tone
- Avoid purely promotional content
- Respect platform character limits'''
    
    def _load_base_templates(self) -> Dict:
        """Load base prompt templates (placeholder for extensibility)"""
        return {
            "business": "Business-focused communication template",
            "technical": "Technical expertise communication template", 
            "personal": "Personal brand communication template"
        }
    
    def _extract_best_tweet_examples(self, analysis: Dict) -> str:
        """Extract best tweet examples for completion-style prompts"""
        # This would ideally use actual tweets from the analysis
        # For now, create examples based on the analysis patterns
        
        writing_style = analysis.get('writing_style', {})
        authenticity = analysis.get('authenticity_markers', {})
        avg_length = writing_style.get('avg_sentence_length', 12)
        
        # Generate realistic examples based on patterns
        examples = []
        
        if avg_length < 12:  # Short, punchy style
            examples = [
                '"Revenue: $0 → $50k in 6 months.\n\nThe secret: we actually talked to customers.\nImagine that."',
                '"Built 3 features last week.\nUsers requested 12.\n\nLesson: Focus beats feature creep.\nEvery single time."',
                '"Hired my first employee today.\nScary? Yes.\nExciting? Also yes.\n\nGrowth requires letting go."'
            ]
        elif avg_length > 18:  # Longer, more detailed style
            examples = [
                '"After analyzing 10,000+ customer interactions, here\'s what actually drives retention:\n\n1. First-time user experience quality\n2. Time-to-value under 3 minutes\n3. Progressive disclosure of features\n\nData beats opinions every time."',
                '"The hardest part of scaling from $10k to $100k MRR wasn\'t technical challenges or hiring.\n\nIt was learning to say no to good opportunities so we could focus on great ones.\n\nConstraints create clarity."'
            ]
        else:  # Medium length, balanced style
            examples = [
                '"Year 1: $0 revenue, 12 rejections, 1 prototype\nYear 2: $50k revenue, 5 customers, 2 pivots\nYear 3: $500k revenue, 50 customers, 1 clear vision\n\nGrowth isn\'t linear. It\'s lumpy."',
                '"Mistake: Building features customers requested\nBetter: Building features customers actually need\nBest: Building features customers will pay for\n\nBig difference."'
            ]
        
        # Add authenticity markers if high authenticity score
        if authenticity.get('authenticity_score', 0) > 0.7:
            examples.append('"Honest confession: I almost quit last month.\n\nRevenue was flat. Team was stressed. I felt like a fraud.\n\nThen we shipped one small feature that changed everything.\n\nPersistence beats perfection."')
        
        return '\n\n'.join(examples)
    
    def _generate_completion_fallback(self) -> str:
        """Generate fallback completion-style prompt when no analysis available"""
        return """Examples of high-performing Twitter content:

"Built our MVP in 2 weeks.
Got 1,000 users in month 1.

The secret: we launched before we felt ready."

"Revenue went from $0 to $10k MRR in 6 months.
What worked: solving one specific problem really well."

"Spent 3 hours debugging why my API wasn't working.
The issue? I forgot to save the file.

We've all been there. The complex solution isn't always right."

Following this exact communication pattern and authentic voice, here's content about [TOPIC]:

"""
    
    def _save_completion_prompt(self, prompt: str, primary_user: str):
        """Save completion-style prompt"""
        Config.create_directories()
        
        filename = f"{Config.OUTPUT_DIR}/completion_prompt_{primary_user}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(prompt)
        
        print(f"💾 Saved completion prompt to {filename}")

def generate_prompt_from_cached_data(target_user: str = None) -> str:
    """Generate prompt from cached analysis data"""
    from data_collector import load_all_cached_data
    from pattern_analyzer import analyze_all_users
    
    # Load cached data
    cached_data = load_all_cached_data()
    
    if not cached_data:
        print("❌ No cached data found. Run data collection first.")
        return ""
    
    # Analyze patterns
    print("🔍 Analyzing communication patterns...")
    analyses = analyze_all_users(cached_data)
    
    # Generate prompt
    generator = AgentPromptGenerator()
    prompt = generator.generate_agent_prompt(analyses, target_user)
    
    return prompt