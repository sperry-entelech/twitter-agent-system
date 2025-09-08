"""
Completion vs Chat Model Implementation
Demonstrates the difference between completion and chat-style prompting for better content generation
"""

import openai
import json
from typing import Dict, List, Optional, Union
from datetime import datetime
from config import Config

class CompletionStyleGenerator:
    """
    Implements completion-style prompting that mimics older, more natural language models
    """
    
    def __init__(self, api_key: str = None):
        """Initialize with OpenAI API key"""
        self.api_key = api_key or Config.OPENAI_API_KEY
        if self.api_key:
            openai.api_key = self.api_key
    
    def generate_completion_style(self, 
                                context: str, 
                                prompt_continuation: str, 
                                model: str = "gpt-3.5-turbo-instruct",
                                max_tokens: int = 280,
                                temperature: float = 0.8,
                                stop_sequences: List[str] = None) -> str:
        """
        Generate content using completion-style prompting
        
        This method treats the model like the original GPT models - as a text completion engine
        rather than a conversational assistant, which often produces more natural output.
        """
        
        # Construct the completion prompt
        full_prompt = f"{context}\n\n{prompt_continuation}"
        
        try:
            if model == "gpt-3.5-turbo-instruct":
                # Use the completion endpoint (more natural for text generation)
                response = openai.Completion.create(
                    model=model,
                    prompt=full_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    stop=stop_sequences or ["\n\n", "---", "###"],
                    presence_penalty=0.1,  # Avoid repetition
                    frequency_penalty=0.1   # Avoid repetitive phrases
                )
                return response.choices[0].text.strip()
            else:
                # Fallback to chat completion but with completion-style formatting
                return self._chat_as_completion(full_prompt, model, max_tokens, temperature)
                
        except Exception as e:
            return f"Error generating completion: {str(e)}"
    
    def generate_chat_style(self,
                          system_prompt: str,
                          user_message: str,
                          model: str = "gpt-3.5-turbo",
                          max_tokens: int = 280,
                          temperature: float = 0.7) -> str:
        """
        Generate content using standard chat-style prompting (for comparison)
        """
        
        try:
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating chat response: {str(e)}"
    
    def _chat_as_completion(self, prompt: str, model: str, max_tokens: int, temperature: float) -> str:
        """
        Use chat models but format them to behave more like completion models
        """
        
        # Format the prompt to minimize "assistant-like" behavior
        system_message = "Complete the following text naturally, without being conversational or overly helpful. Just continue the writing in the same style and tone."
        
        response = openai.ChatCompletion.create(
            model=model,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": f"Complete this text:\n\n{prompt}"}
            ],
            max_tokens=max_tokens,
            temperature=temperature,
            presence_penalty=0.2,
            frequency_penalty=0.2
        )
        
        return response.choices[0].message.content.strip()

class TwitterContentGenerator:
    """
    Specialized Twitter content generator using completion-style prompting
    """
    
    def __init__(self):
        self.completion_generator = CompletionStyleGenerator()
    
    def generate_tweet_completion_style(self, user_style_context: str, topic: str) -> str:
        """
        Generate a tweet using completion-style prompting based on user analysis
        
        Args:
            user_style_context: Analyzed communication patterns and examples
            topic: Topic to write about
        """
        
        # Build completion-style prompt that mimics natural continuation
        completion_prompt = f"""Here are examples of high-performing tweets from a successful Twitter user:

{user_style_context}

The pattern shows: direct communication, specific examples, authentic personal voice.

Following this exact style and voice, here's a tweet about {topic}:

"""
        
        return self.completion_generator.generate_completion_style(
            context="",
            prompt_continuation=completion_prompt,
            max_tokens=100,
            temperature=0.8,
            stop_sequences=["\n\n", "Tweet:", "Example:", "---"]
        )
    
    def generate_tweet_chat_style(self, system_prompt: str, topic: str) -> str:
        """
        Generate a tweet using chat-style prompting (for comparison)
        """
        
        user_message = f"Write a tweet about {topic}"
        
        return self.completion_generator.generate_chat_style(
            system_prompt=system_prompt,
            user_message=user_message,
            max_tokens=100,
            temperature=0.7
        )
    
    def compare_approaches(self, user_analysis: Dict, topic: str) -> Dict:
        """
        Compare completion vs chat style generation for the same topic
        """
        
        # Extract style context from user analysis
        style_context = self._build_style_context(user_analysis)
        
        # Generate system prompt for chat style
        system_prompt = self._build_chat_system_prompt(user_analysis)
        
        # Generate both versions
        completion_version = self.generate_tweet_completion_style(style_context, topic)
        chat_version = self.generate_tweet_chat_style(system_prompt, topic)
        
        return {
            "topic": topic,
            "completion_style": {
                "content": completion_version,
                "approach": "Text completion continuation",
                "prompt_type": "Context + natural continuation"
            },
            "chat_style": {
                "content": chat_version,
                "approach": "System + user message format",
                "prompt_type": "Instruction-following assistant"
            },
            "analysis": self._analyze_outputs(completion_version, chat_version)
        }
    
    def _build_style_context(self, user_analysis: Dict) -> str:
        """Build context for completion-style prompting"""
        
        writing_style = user_analysis.get('writing_style', {})
        authenticity = user_analysis.get('authenticity_markers', {})
        
        # Create examples in completion format
        context = f"""Style analysis: {user_analysis.get('style_summary', 'Direct communication')}
        
Average sentence length: {writing_style.get('avg_sentence_length', 12):.1f} words
Authenticity level: {authenticity.get('personal_communication_level', 'medium')}
Uses specific details: {authenticity.get('markers', {}).get('specific_details', 0):.1f} per tweet
Personal tone: {authenticity.get('markers', {}).get('personal_pronouns', 0):.1f} per tweet"""
        
        return context
    
    def _build_chat_system_prompt(self, user_analysis: Dict) -> str:
        """Build system prompt for chat-style generation"""
        
        return f"""You are a Twitter content generator. Generate tweets matching this style:

{user_analysis.get('style_summary', 'Direct communication')}

Key characteristics:
- Average {user_analysis.get('writing_style', {}).get('avg_sentence_length', 12):.1f} words per sentence
- {user_analysis.get('authenticity_markers', {}).get('personal_communication_level', 'medium')} authenticity level
- Include specific details and personal elements

Generate authentic, engaging content that matches these patterns."""
    
    def _analyze_outputs(self, completion_output: str, chat_output: str) -> Dict:
        """Analyze the differences between completion and chat outputs"""
        
        return {
            "completion_characteristics": {
                "length": len(completion_output),
                "word_count": len(completion_output.split()),
                "has_ai_phrases": self._detect_ai_phrases(completion_output),
                "naturalness_score": self._calculate_naturalness(completion_output)
            },
            "chat_characteristics": {
                "length": len(chat_output),
                "word_count": len(chat_output.split()),
                "has_ai_phrases": self._detect_ai_phrases(chat_output),
                "naturalness_score": self._calculate_naturalness(chat_output)
            }
        }
    
    def _detect_ai_phrases(self, text: str) -> List[str]:
        """Detect common AI-generated phrases that sound unnatural"""
        
        ai_phrases = [
            "I'd be happy to",
            "I hope this helps",
            "Feel free to",
            "It's important to note",
            "In conclusion",
            "Let me know if",
            "Hope that helps",
            "As an AI",
            "I understand that",
            "Great question",
            "Absolutely!",
            "Here's the thing:",
            "At the end of the day",
            "Game-changer",
            "Dive deep",
            "Level up",
            "Unlock the power"
        ]
        
        detected = []
        text_lower = text.lower()
        
        for phrase in ai_phrases:
            if phrase.lower() in text_lower:
                detected.append(phrase)
        
        return detected
    
    def _calculate_naturalness(self, text: str) -> float:
        """Calculate a basic naturalness score (0-1, higher is more natural)"""
        
        # Simple heuristics for natural writing
        score = 1.0
        
        # Penalize AI phrases
        ai_phrases = self._detect_ai_phrases(text)
        score -= len(ai_phrases) * 0.2
        
        # Penalize overly formal language
        formal_words = ['utilize', 'facilitate', 'implement', 'optimize', 'leverage']
        for word in formal_words:
            if word in text.lower():
                score -= 0.1
        
        # Reward contractions (more natural)
        contractions = ["'re", "'ll", "'ve", "'d", "n't"]
        for contraction in contractions:
            if contraction in text:
                score += 0.05
        
        # Reward shorter sentences (often more natural)
        sentences = text.split('.')
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
        
        if avg_sentence_length < 15:
            score += 0.1
        elif avg_sentence_length > 25:
            score -= 0.1
        
        return max(0, min(1, score))

def demonstrate_completion_vs_chat():
    """
    Demonstrate the difference between completion and chat-style generation
    """
    
    print("🔍 Completion vs Chat Style Comparison")
    print("=" * 50)
    
    # Example user analysis (you'd get this from your pattern analyzer)
    sample_analysis = {
        "style_summary": "concise, direct statements with specific metrics",
        "writing_style": {
            "avg_sentence_length": 11.5,
            "complexity_score": 6.2,
            "profanity_rate": 0.02
        },
        "authenticity_markers": {
            "authenticity_score": 0.85,
            "personal_communication_level": "high",
            "markers": {
                "specific_details": 1.2,
                "personal_pronouns": 2.1
            }
        }
    }
    
    generator = TwitterContentGenerator()
    topic = "startup growth"
    
    print(f"Topic: {topic}\n")
    
    # Compare both approaches
    comparison = generator.compare_approaches(sample_analysis, topic)
    
    print("📝 COMPLETION STYLE:")
    print(f"Content: {comparison['completion_style']['content']}")
    print(f"Approach: {comparison['completion_style']['approach']}")
    
    print("\n🤖 CHAT STYLE:")  
    print(f"Content: {comparison['chat_style']['content']}")
    print(f"Approach: {comparison['chat_style']['approach']}")
    
    print("\n📊 ANALYSIS:")
    analysis = comparison['analysis']
    
    print("Completion Style:")
    print(f"  - Length: {analysis['completion_characteristics']['length']} chars")
    print(f"  - AI phrases detected: {analysis['completion_characteristics']['has_ai_phrases']}")
    print(f"  - Naturalness score: {analysis['completion_characteristics']['naturalness_score']:.2f}")
    
    print("\nChat Style:")
    print(f"  - Length: {analysis['chat_characteristics']['length']} chars")
    print(f"  - AI phrases detected: {analysis['chat_characteristics']['has_ai_phrases']}")
    print(f"  - Naturalness score: {analysis['chat_characteristics']['naturalness_score']:.2f}")

# Advanced completion techniques
class AdvancedCompletionTechniques:
    """
    Advanced techniques for making modern LLMs behave more like older completion models
    """
    
    @staticmethod
    def few_shot_completion_prompt(examples: List[str], context: str) -> str:
        """
        Create a few-shot completion prompt that trains the model on examples
        """
        
        prompt_parts = []
        
        # Add examples without explicit instruction
        for i, example in enumerate(examples, 1):
            prompt_parts.append(f"Example {i}: {example}")
        
        # Add context naturally
        prompt_parts.append(f"\nFollowing the same pattern:\n{context}")
        
        return "\n\n".join(prompt_parts)
    
    @staticmethod
    def narrative_continuation_prompt(setup: str, continuation_start: str) -> str:
        """
        Frame generation as story/narrative continuation
        """
        
        return f"""The following is a continuation of natural writing:

{setup}

{continuation_start}"""
    
    @staticmethod
    def style_mimicry_prompt(original_text: str, new_topic: str) -> str:
        """
        Create prompt that focuses on mimicking style rather than following instructions
        """
        
        return f"""Text sample showing writing style:
"{original_text}"

Writing in the same style about {new_topic}:
\""""
    
    @staticmethod
    def completion_with_constraints(base_prompt: str, constraints: Dict) -> str:
        """
        Add constraints naturally to completion prompts
        """
        
        constraint_text = []
        
        if constraints.get('length'):
            constraint_text.append(f"approximately {constraints['length']} words")
        
        if constraints.get('tone'):
            constraint_text.append(f"maintaining a {constraints['tone']} tone")
        
        if constraints.get('include_elements'):
            elements = ', '.join(constraints['include_elements'])
            constraint_text.append(f"including elements like {elements}")
        
        if constraint_text:
            constraints_phrase = f"({', '.join(constraint_text)})"
            return f"{base_prompt} {constraints_phrase}:\n\n"
        
        return f"{base_prompt}:\n\n"

if __name__ == "__main__":
    # Run demonstration if OpenAI key is available
    if Config.OPENAI_API_KEY:
        demonstrate_completion_vs_chat()
    else:
        print("⚠️  Set OPENAI_API_KEY in .env to run live demonstrations")
        print("This module provides completion-style prompting techniques for more natural AI text generation.")