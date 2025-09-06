"""
Example Usage Script for Twitter Agent System
Demonstrates complete workflow from data collection to prompt generation
"""

import json
import os
from datetime import datetime
from data_collector import TwitterDataCollector, quick_collect, load_all_cached_data
from pattern_analyzer import CommunicationPatternAnalyzer, analyze_all_users
from prompt_generator import AgentPromptGenerator, generate_prompt_from_cached_data
from content_tester import ContentValidationSystem, validate_prompt_from_file
from config import Config

def example_full_workflow():
    """
    Complete example workflow demonstrating all system components
    """
    print("🚀 Twitter Agent System - Full Workflow Example")
    print("=" * 60)
    
    # Step 1: Configuration Check
    print("\n📋 Step 1: Configuration Check")
    if not Config.validate_config():
        print("\n❌ Configuration incomplete. Please set up your environment variables:")
        print("1. Copy .env.example to .env")
        print("2. Add your TWITTER_BEARER_TOKEN")
        print("3. Optionally add OPENAI_API_KEY for content testing")
        return
    
    print("✅ Configuration validated")
    
    # Step 2: Data Collection
    print("\n📊 Step 2: Data Collection")
    
    # Check for cached data first
    cached_users = []
    if os.path.exists(Config.DATA_DIR):
        for filename in os.listdir(Config.DATA_DIR):
            if filename.endswith('_tweets.json'):
                username = filename.replace('_tweets.json', '')
                cached_users.append(username)
    
    if cached_users:
        print(f"✅ Found cached data for: {', '.join(cached_users)}")
        use_cached = input("\nUse cached data? (y/n): ").lower().strip()
        
        if use_cached == 'y':
            print("📂 Loading cached data...")
            user_data = load_all_cached_data()
        else:
            user_data = collect_fresh_data()
    else:
        print("🔍 No cached data found. Collecting fresh data...")
        user_data = collect_fresh_data()
    
    if not user_data:
        print("❌ No data available for analysis")
        return
    
    # Step 3: Pattern Analysis
    print(f"\n🔍 Step 3: Communication Pattern Analysis")
    print("Analyzing communication patterns for:", ", ".join([f"@{u}" for u in user_data.keys() if user_data[u]]))
    
    analyzer = CommunicationPatternAnalyzer()
    analyses = analyze_all_users(user_data)
    
    # Display analysis summary
    print("\n📊 Analysis Summary:")
    for username, analysis in analyses.items():
        if not analysis.get('error'):
            print(f"\n@{username}:")
            print(f"  - Tweets analyzed: {analysis.get('tweets_analyzed', 0)}")
            print(f"  - Style: {analysis.get('style_summary', 'N/A')}")
            print(f"  - Authenticity: {analysis.get('authenticity_markers', {}).get('personal_communication_level', 'N/A')}")
            print(f"  - Avg engagement: {analysis.get('overall_metrics', {}).get('average_engagement', 0):.1f}")
    
    # Step 4: Prompt Generation
    print(f"\n🎯 Step 4: Agent Prompt Generation")
    
    generator = AgentPromptGenerator()
    
    # Let user choose target style
    valid_users = [u for u, a in analyses.items() if not a.get('error')]
    if len(valid_users) > 1:
        print(f"\nAvailable users for style modeling: {', '.join(valid_users)}")
        target_user = input(f"Choose primary style model (or press Enter for auto-selection): ").strip()
        if target_user and target_user not in valid_users:
            target_user = None
    else:
        target_user = valid_users[0] if valid_users else None
    
    if not target_user:
        print("🤖 Auto-selecting best style model...")
    
    prompt = generator.generate_agent_prompt(analyses, target_user)
    
    if prompt:
        print(f"✅ Generated {len(prompt)} character system prompt")
        print(f"📁 Saved to: {Config.OUTPUT_DIR}/agent_prompt_{target_user or 'auto'}.txt")
    
    # Step 5: Content Testing (if OpenAI available)
    print(f"\n🧪 Step 5: Content Validation")
    
    if Config.OPENAI_API_KEY:
        validator = ContentValidationSystem()
        
        # Get the primary user for testing
        primary_user = target_user or list(valid_users)[0] if valid_users else None
        if primary_user:
            original_analysis = analyses[primary_user]
            
            print(f"Testing prompt against @{primary_user} patterns...")
            validation_results = validator.test_generated_prompt(prompt, primary_user, original_analysis)
            
            print(f"\n📊 Validation Results:")
            summary = validation_results.get('test_summary', {})
            print(f"  Overall Score: {summary.get('overall_score', 0):.1f}/100 (Grade: {summary.get('grade', 'N/A')})")
            print(f"  Successful Tests: {summary.get('successful_tests', 0)}/{summary.get('total_tests', 0)}")
            
            metrics = validation_results.get('metrics', {})
            print(f"  Pattern Similarity: {metrics.get('average_similarity_score', 0):.1f}%")
            print(f"  Quality Score: {metrics.get('average_quality_score', 0):.1f}/100")
            print(f"  Platform Compliance: {metrics.get('platform_compliance_rate', 0):.1f}%")
    else:
        print("⚠️  OpenAI API key not configured - skipping content testing")
        print("   Add OPENAI_API_KEY to .env for full validation testing")
    
    # Step 6: Summary and Next Steps
    print(f"\n🎉 Workflow Complete!")
    print("=" * 60)
    print("\n📂 Generated Files:")
    
    if os.path.exists(Config.OUTPUT_DIR):
        for filename in os.listdir(Config.OUTPUT_DIR):
            print(f"  - {Config.OUTPUT_DIR}/{filename}")
    
    print("\n🔄 Next Steps:")
    print("1. Review generated system prompt")
    print("2. Test with your preferred AI model")
    print("3. Iterate based on validation results")
    print("4. Deploy for content generation")
    
    print(f"\n💡 Pro Tips:")
    print("- Use generated prompts with Claude, GPT-4, or other language models")
    print("- Adjust temperature (0.7-0.9) for more creative content")
    print("- Combine multiple styles for unique voice blends")
    print("- Regularly update analysis with fresh tweet data")

def collect_fresh_data():
    """Collect fresh data from Twitter API"""
    print("\n🔧 Data Collection Options:")
    print("1. Use default users (naval, sama, paulg, dhh, elonmusk)")
    print("2. Specify custom users")
    
    choice = input("Choose option (1 or 2): ").strip()
    
    if choice == "2":
        custom_users = input("Enter usernames (comma-separated, no @): ").strip()
        if custom_users:
            usernames = [u.strip().replace('@', '') for u in custom_users.split(',')]
        else:
            print("❌ No users specified, using defaults")
            usernames = Config.TARGET_USERS
    else:
        usernames = Config.TARGET_USERS
    
    print(f"\n📡 Collecting tweets from: {', '.join([f'@{u}' for u in usernames])}")
    
    collector = TwitterDataCollector()
    
    try:
        user_data = collector.collect_multiple_users(usernames, Config.DEFAULT_TWEET_COUNT)
        
        successful_users = len([u for u, data in user_data.items() if data is not None])
        print(f"\n✅ Successfully collected data from {successful_users}/{len(usernames)} users")
        
        return user_data
        
    except Exception as e:
        print(f"❌ Data collection failed: {str(e)}")
        return {}

def example_quick_analysis():
    """
    Quick analysis example using cached data
    """
    print("🔍 Quick Analysis Example")
    print("=" * 40)
    
    # Load cached data
    cached_data = load_all_cached_data()
    
    if not cached_data:
        print("❌ No cached data found. Run full workflow first.")
        return
    
    # Analyze one user in detail
    username = list(cached_data.keys())[0]
    user_data = cached_data[username]
    
    print(f"\n📊 Detailed Analysis for @{username}")
    
    analyzer = CommunicationPatternAnalyzer()
    analysis = analyzer.analyze_user_patterns(user_data)
    
    # Display detailed results
    print(f"\n📝 Writing Style:")
    writing_style = analysis.get('writing_style', {})
    print(f"  Average sentence length: {writing_style.get('avg_sentence_length', 0):.1f} words")
    print(f"  Complexity score: {writing_style.get('complexity_score', 0):.1f}/10")
    print(f"  Profanity rate: {writing_style.get('profanity_rate', 0):.1%}")
    print(f"  Question rate: {writing_style.get('question_rate', 0):.1%}")
    
    print(f"\n🎯 Authenticity Markers:")
    auth_markers = analysis.get('authenticity_markers', {})
    print(f"  Authenticity score: {auth_markers.get('authenticity_score', 0):.2f}/1.0")
    print(f"  Personal communication: {auth_markers.get('personal_communication_level', 'N/A')}")
    
    print(f"\n📈 Engagement Patterns:")
    engagement = analysis.get('engagement_patterns', {})
    if engagement:
        correlations = engagement.get('feature_correlations', {})
        top_correlations = sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True)[:3]
        for feature, corr in top_correlations:
            print(f"  {feature.replace('_', ' ').title()}: {corr:+.2f} correlation")

def example_prompt_testing():
    """
    Example of testing generated prompts
    """
    print("🧪 Prompt Testing Example")
    print("=" * 40)
    
    # Find available prompts
    if not os.path.exists(Config.OUTPUT_DIR):
        print("❌ No generated prompts found. Run full workflow first.")
        return
    
    prompt_files = [f for f in os.listdir(Config.OUTPUT_DIR) if f.startswith('agent_prompt_') and f.endswith('.txt')]
    
    if not prompt_files:
        print("❌ No prompt files found in output directory")
        return
    
    print(f"📁 Available prompts: {', '.join(prompt_files)}")
    
    # Use the first available prompt
    prompt_file = prompt_files[0]
    username = prompt_file.replace('agent_prompt_', '').replace('.txt', '')
    
    full_path = os.path.join(Config.OUTPUT_DIR, prompt_file)
    
    print(f"\n🧪 Testing: {prompt_file}")
    
    validation_results = validate_prompt_from_file(full_path, username)
    
    if validation_results.get('error'):
        print(f"❌ Testing failed: {validation_results['error']}")
        return
    
    # Display results
    summary = validation_results.get('test_summary', {})
    print(f"\n📊 Test Results:")
    print(f"  Grade: {summary.get('grade', 'N/A')}")
    print(f"  Score: {summary.get('overall_score', 0):.1f}/100")
    print(f"  Tests passed: {summary.get('successful_tests', 0)}/{summary.get('total_tests', 0)}")

def main():
    """
    Main function with interactive menu
    """
    print("🤖 Twitter Agent System")
    print("=" * 40)
    print("Choose an example to run:")
    print()
    print("1. Full Workflow (recommended for first time)")
    print("2. Quick Analysis (requires cached data)")  
    print("3. Prompt Testing (requires generated prompts)")
    print("4. Exit")
    print()
    
    while True:
        choice = input("Enter your choice (1-4): ").strip()
        
        if choice == "1":
            example_full_workflow()
            break
        elif choice == "2":
            example_quick_analysis()
            break
        elif choice == "3":
            example_prompt_testing()
            break
        elif choice == "4":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()