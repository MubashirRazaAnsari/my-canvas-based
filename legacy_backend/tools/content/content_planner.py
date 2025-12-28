import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re

def run_tool(request):
    """Content planner - Plan and organize content strategy"""
    try:
        content_type = request.form.get('content_type', 'blog')
        topic = request.form.get('topic', '').strip()
        duration = request.form.get('duration', 30, type=int)
        frequency = request.form.get('frequency', 'daily')
        target_audience = request.form.get('target_audience', 'general')
        if not topic:
            return {'error': 'Topic is required', 'plan': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'schedule': schedule, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if duration < 7 or duration > 365:
            return {'error': 'Duration must be between 7 and 365 days'}
        content_plan = generate_content_plan(content_type, topic, duration, frequency, target_audience)
        return {'success': True, 'message': f'Content plan generated for {duration} days', 'content_type': content_type, 'topic': topic, 'duration': duration, 'frequency': frequency, 'target_audience': target_audience, 'content_plan': content_plan, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Content planning failed: {str(e)}'}

def generate_content_plan(content_type, topic, duration, frequency, target_audience):
    """Generate comprehensive content plan"""
    schedule = calculate_posting_schedule(duration, frequency)
    content_ideas = generate_content_ideas(content_type, topic, len(schedule))
    themes = generate_content_themes(topic, duration)
    strategy = generate_strategy_recommendations(content_type, target_audience, frequency)
    metrics = generate_tracking_metrics(content_type)
    return {'posting_schedule': schedule, 'content_ideas': content_ideas, 'content_themes': themes, 'strategy_recommendations': strategy, 'tracking_metrics': metrics, 'summary': {'total_posts': len(schedule), 'posting_frequency': frequency, 'content_diversity': len(set([idea['type'] for idea in content_ideas])), 'theme_count': len(themes)}}

def calculate_posting_schedule(duration, frequency):
    """Calculate posting schedule"""
    frequency_days = {'daily': 1, 'weekly': 7, 'bi-weekly': 14, 'monthly': 30}
    interval = frequency_days.get(frequency, 7)
    posts = []
    current_date = datetime.now()
    for i in range(0, duration, interval):
        post_date = current_date + timedelta(days=i)
        posts.append({'date': post_date.strftime('%Y-%m-%d'), 'day_of_week': post_date.strftime('%A'), 'post_number': len(posts) + 1})
    return posts

def generate_content_ideas(content_type, topic, count):
    """Generate content ideas"""
    idea_templates = {'blog': [f'The Complete Guide to {topic}', f'Common Mistakes in {topic} and How to Avoid Them', f'5 Tips for Better {topic}', f'The Future of {topic}', f'Case Study: Success with {topic}', f"Beginner's Guide to {topic}", f'Advanced Techniques in {topic}', f'{topic} vs. Alternatives: A Comparison', f'How to Get Started with {topic}', f'The Science Behind {topic}'], 'social_media': [f'Quick tip about {topic}', f'Did you know? {topic} fact', f'Behind the scenes: {topic}', f"Question: What's your experience with {topic}?", f'Inspiration: {topic} success story', f'Tutorial: {topic} basics', f'Trending: {topic} news', f'Community spotlight: {topic}', f'Poll: {topic} preferences', f'Quote: {topic} wisdom'], 'email': [f'Welcome to {topic}', f'Weekly {topic} update', f'Special offer: {topic}', f'Thank you for your interest in {topic}', f'Reminder: {topic} event', f'Survey: {topic} feedback', f'Newsletter: {topic} insights', f'Invitation: {topic} webinar', f'Follow-up: {topic} discussion', f'Announcement: {topic} news'], 'video': [f'How-to: {topic} tutorial', f'Review: {topic} product', f'Interview: {topic} expert', f'Demo: {topic} in action', f'Q&A: {topic} questions', f'Comparison: {topic} options', f'Tips: {topic} best practices', f'Story: {topic} journey', f'Analysis: {topic} trends', f'Guide: {topic} fundamentals']}
    templates = idea_templates.get(content_type, idea_templates['blog'])
    selected_ideas = random.sample(templates, min(count, len(templates)))
    while len(selected_ideas) < count:
        base_idea = random.choice(templates)
        variation = f'{base_idea} (Part {len(selected_ideas) + 1})'
        selected_ideas.append(variation)
    formatted_ideas = []
    for i, idea in enumerate(selected_ideas[:count]):
        formatted_ideas.append({'id': i + 1, 'title': idea, 'type': content_type, 'estimated_time': estimate_content_time(content_type), 'difficulty': random.choice(['Easy', 'Medium', 'Hard']), 'priority': random.choice(['High', 'Medium', 'Low'])})
    return formatted_ideas

def generate_content_themes(topic, duration):
    """Generate content themes"""
    themes = [{'name': 'Educational', 'description': f'Focus on teaching and explaining {topic}', 'content_ratio': 0.4, 'examples': [f'Tutorials on {topic}', f'Guides for {topic}', f'Tips for {topic}']}, {'name': 'Inspirational', 'description': f'Motivate and inspire through {topic}', 'content_ratio': 0.2, 'examples': [f'Success stories with {topic}', f'Motivational quotes about {topic}', f'Inspirational {topic} content']}, {'name': 'Community', 'description': f'Build community around {topic}', 'content_ratio': 0.2, 'examples': [f'User-generated {topic} content', f'Community challenges', f'Interactive {topic} discussions']}, {'name': 'Behind the Scenes', 'description': f'Show the process behind {topic}', 'content_ratio': 0.1, 'examples': [f'Making of {topic}', f'Development process', f'Team insights on {topic}']}, {'name': 'Trending', 'description': f'Stay current with {topic} trends', 'content_ratio': 0.1, 'examples': [f'Latest {topic} news', f'Trending {topic} topics', f'Current {topic} events']}]
    return themes

def generate_strategy_recommendations(content_type, target_audience, frequency):
    """Generate strategy recommendations"""
    recommendations = {'posting_strategy': {'optimal_times': get_optimal_posting_times(content_type), 'frequency': f'Post {frequency} for maximum engagement', 'consistency': 'Maintain consistent posting schedule'}, 'engagement_strategy': {'call_to_action': 'Include clear call-to-action in every post', 'questions': 'Ask questions to encourage comments', 'responses': 'Respond to comments within 2 hours'}, 'content_strategy': {'variety': 'Mix different content types to keep audience engaged', 'value': 'Always provide value to your audience', 'authenticity': 'Be authentic and genuine in your content'}, 'audience_strategy': {'target_audience': f'Tailor content for {target_audience} audience', 'language': 'Use language appropriate for your audience', 'interests': 'Focus on topics that interest your audience'}}
    return recommendations

def generate_tracking_metrics(content_type):
    """Generate metrics to track"""
    base_metrics = ['Engagement rate', 'Reach', 'Impressions', 'Click-through rate', 'Shares', 'Comments', 'Likes', 'Follower growth']
    content_specific_metrics = {'blog': ['Page views', 'Time on page', 'Bounce rate', 'Subscriber growth'], 'social_media': ['Story views', 'Profile visits', 'Saves', 'Direct messages'], 'email': ['Open rate', 'Click rate', 'Unsubscribe rate', 'Forward rate'], 'video': ['View duration', 'Completion rate', 'Thumbs up/down', 'Subscriptions']}
    specific_metrics = content_specific_metrics.get(content_type, [])
    all_metrics = base_metrics + specific_metrics
    return {'primary_metrics': all_metrics[:5], 'secondary_metrics': all_metrics[5:], 'tracking_frequency': 'Weekly', 'reporting_schedule': 'Monthly'}

def get_optimal_posting_times(content_type):
    """Get optimal posting times for content type"""
    times = {'blog': 'Tuesday-Thursday, 9-11 AM', 'social_media': 'Tuesday-Thursday, 1-3 PM', 'email': 'Tuesday-Thursday, 10 AM-2 PM', 'video': 'Tuesday-Thursday, 2-4 PM'}
    return times.get(content_type, 'Tuesday-Thursday, 10 AM-2 PM')

def estimate_content_time(content_type):
    """Estimate time needed to create content"""
    times = {'blog': '2-4 hours', 'social_media': '30-60 minutes', 'email': '1-2 hours', 'video': '4-8 hours'}
    return times.get(content_type, '1-2 hours')