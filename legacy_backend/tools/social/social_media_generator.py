import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re

def run_tool(request):
    """Social media post generator - Generate posts for different platforms"""
    try:
        content_type = request.form.get('content_type', 'promotional')
        platform = request.form.get('platform', 'facebook')
        topic = request.form.get('topic', '').strip()
        tone = request.form.get('tone', 'friendly')
        include_hashtags = request.form.get('include_hashtags', 'true').lower() == 'true'
        if not topic:
            return {'error': 'Topic is required', 'avg_length': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'generated_posts': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'suggestions': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'post_count': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'platform_breakdown': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'hashtag_count': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'platform_count': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        post_content = generate_social_post(content_type, platform, topic, tone, include_hashtags)
        return {'success': True, 'message': f'Social media post generated for {platform}', 'platform': platform, 'content_type': content_type, 'tone': tone, 'post_content': post_content, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Social media post generation failed: {str(e)}'}

def generate_social_post(content_type, platform, topic, tone, include_hashtags):
    """Generate social media post content"""
    limits = {'twitter': 280, 'facebook': 2000, 'instagram': 2200, 'linkedin': 3000}
    char_limit = limits.get(platform, 2000)
    main_content = generate_main_content(content_type, topic, tone)
    hashtags = []
    if include_hashtags:
        hashtags = generate_hashtags(topic, platform)
    cta = generate_call_to_action(content_type, platform, tone)
    post_parts = [main_content]
    if cta:
        post_parts.append(cta)
    if hashtags:
        post_parts.append(' '.join(hashtags))
    full_post = '\n\n'.join(post_parts)
    if len(full_post) > char_limit:
        truncated_content = main_content[:char_limit - 50] + '...'
        full_post = truncated_content
        if hashtags:
            full_post += '\n\n' + ' '.join(hashtags[:3])
    return {'main_content': main_content, 'hashtags': hashtags, 'call_to_action': cta, 'full_post': full_post, 'character_count': len(full_post), 'character_limit': char_limit, 'platform_optimized': len(full_post) <= char_limit}

def generate_main_content(content_type, topic, tone):
    """Generate main post content"""
    content_templates = {'promotional': {'friendly': f"Exciting news! 🎉 We're thrilled to share {topic} with you! This is something you won't want to miss.", 'professional': f"We're pleased to announce {topic}. This represents a significant step forward in our commitment to excellence.", 'casual': f'Hey everyone! Check this out - {topic}! Pretty cool, right? 😊', 'enthusiastic': f"OMG! 🤩 {topic} is finally here! This is absolutely amazing and I'm so excited to share it with you!"}, 'educational': {'friendly': f'Did you know that {topic}? Let me share some interesting facts that might surprise you! 📚', 'professional': f'Understanding {topic} is crucial for success. Here are the key insights you need to know.', 'casual': f"Quick question: do you know about {topic}? Here's what I learned recently!", 'enthusiastic': f"Mind-blowing facts about {topic}! 🤯 You won't believe what I discovered!"}, 'entertaining': {'friendly': f"Here's something fun about {topic} that made me smile today! 😄 Hope it brightens your day too!", 'professional': f"Let's take a lighthearted look at {topic}. Sometimes the best insights come from unexpected places.", 'casual': f'Random thought: {topic} is actually pretty interesting when you think about it! 🤔', 'enthusiastic': f'This is hilarious! 😂 {topic} never fails to amaze me!'}, 'news': {'friendly': f"Breaking news! 📰 {topic} just happened and it's pretty significant!", 'professional': f'Important update: {topic} has occurred. Here are the details you need to know.', 'casual': f'Just heard about {topic} - pretty big news!', 'enthusiastic': f'Wow! 🚨 {topic} just happened! This is huge news!'}}
    templates = content_templates.get(content_type, content_templates['promotional'])
    return templates.get(tone, templates['friendly'])

def generate_hashtags(topic, platform):
    """Generate relevant hashtags"""
    base_hashtags = [f"#{topic.replace(' ', '')}"]
    if platform == 'twitter':
        hashtags = base_hashtags + ['#trending', '#news', '#tips']
    elif platform == 'instagram':
        hashtags = base_hashtags + ['#instagood', '#photooftheday', '#followme']
    elif platform == 'linkedin':
        hashtags = base_hashtags + ['#professional', '#business', '#career']
    else:
        hashtags = base_hashtags + ['#facebook', '#community', '#share']
    max_hashtags = {'twitter': 3, 'facebook': 5, 'instagram': 10, 'linkedin': 3}
    return hashtags[:max_hashtags.get(platform, 5)]

def generate_call_to_action(content_type, platform, tone):
    """Generate call-to-action"""
    cta_templates = {'promotional': {'friendly': 'What do you think? Let me know in the comments! 👇', 'professional': "We'd love to hear your thoughts on this development.", 'casual': 'Drop a comment and tell me what you think!', 'enthusiastic': "I'm so excited! What are your thoughts? Tell me everything! 🎉"}, 'educational': {'friendly': 'Did this help? Share your own tips in the comments! 💡', 'professional': 'Share your experience and insights on this topic.', 'casual': 'Have you tried this? Let me know how it went!', 'enthusiastic': 'This is amazing! Share your own experiences! 🚀'}, 'entertaining': {'friendly': 'Made you smile? Share this with someone who needs a laugh! 😊', 'professional': 'Feel free to share this with your network.', 'casual': 'Funny, right? Share it if you agree!', 'enthusiastic': 'This is hilarious! Share the laughter! 😂'}, 'news': {'friendly': "What's your take on this? Comment below! 💬", 'professional': 'We welcome your perspective on this development.', 'casual': 'Thoughts? Drop them in the comments!', 'enthusiastic': 'This is huge! What do you think? Share your thoughts! 🔥'}}
    templates = cta_templates.get(content_type, cta_templates['promotional'])
    return templates.get(tone, templates['friendly'])