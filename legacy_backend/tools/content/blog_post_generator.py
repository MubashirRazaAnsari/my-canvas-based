import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re

def run_tool(request):
    """Blog post generator - Generate blog post content"""
    try:
        topic = request.form.get('topic', '').strip()
        post_type = request.form.get('post_type', 'informative')
        word_count = request.form.get('word_count', 500, type=int)
        tone = request.form.get('tone', 'professional')
        include_seo = request.form.get('include_seo', 'true').lower() == 'true'
        if not topic:
            return {'error': 'Blog topic is required', 'post_type': post_type, 'tone': tone, 'blog_content': blog_content, 'topic': topic}
        if word_count < 100 or word_count > 2000:
            return {'error': 'Word count must be between 100 and 2000'}
        blog_content = generate_blog_post(topic, post_type, word_count, tone, include_seo)
        return {'success': True, 'message': f"Blog post generated successfully ({len(blog_content['content'].split())} words)", 'topic': topic, 'post_type': post_type, 'tone': tone, 'blog_content': blog_content, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Blog post generation failed: {str(e)}'}

def generate_blog_post(topic, post_type, word_count, tone, include_seo):
    """Generate blog post content"""
    title = generate_title(topic, post_type)
    meta_description = generate_meta_description(topic, post_type)
    introduction = generate_introduction(topic, post_type, tone)
    sections = generate_content_sections(topic, post_type, word_count, tone)
    conclusion = generate_conclusion(topic, post_type, tone)
    content_parts = [introduction] + sections + [conclusion]
    content = '\n\n'.join(content_parts)
    seo_elements = {}
    if include_seo:
        seo_elements = {'meta_description': meta_description, 'keywords': generate_keywords(topic), 'headings': extract_headings(content), 'word_count': len(content.split()), 'readability_score': calculate_readability(content)}
    return {'title': title, 'content': content, 'seo_elements': seo_elements, 'structure': {'introduction': introduction, 'sections': sections, 'conclusion': conclusion}}

def generate_title(topic, post_type):
    """Generate blog post title"""
    title_templates = {'informative': [f'The Complete Guide to {topic}', f'Understanding {topic}: A Comprehensive Overview', f'Everything You Need to Know About {topic}', f'{topic}: The Ultimate Guide'], 'tutorial': [f'How to {topic}: A Step-by-Step Guide', f'Learn {topic} in 5 Easy Steps', f"Master {topic}: A Beginner's Tutorial", f'The Ultimate {topic} Tutorial'], 'review': [f'{topic} Review: Is It Worth It?', f'My Honest Review of {topic}', f'{topic}: Pros, Cons, and Verdict', f'Testing {topic}: A Detailed Review'], 'news': [f'Latest Updates on {topic}', f"{topic}: What's New and What's Changed", f'Breaking: {topic} News and Updates', f'{topic} in 2024: What You Need to Know']}
    templates = title_templates.get(post_type, title_templates['informative'])
    return random.choice(templates)

def generate_meta_description(topic, post_type):
    """Generate meta description"""
    return f'Discover everything about {topic}. Learn the latest insights, tips, and best practices in this comprehensive {post_type} guide.'

def generate_introduction(topic, post_type, tone):
    """Generate blog post introduction"""
    introductions = {'professional': f"In today's fast-paced world, understanding {topic} has become increasingly important. This comprehensive guide will provide you with the knowledge and insights you need to navigate this complex subject effectively.", 'casual': f"Hey there! Let's talk about {topic}. Whether you're a complete beginner or looking to brush up on your knowledge, this post has got you covered.", 'friendly': f"Welcome! I'm excited to share everything I know about {topic} with you. This topic has been a game-changer for many people, and I hope it will be for you too.", 'authoritative': f'As an expert in the field, I can confidently say that {topic} is one of the most critical areas to understand. This definitive guide will equip you with the essential knowledge.'}
    return introductions.get(tone, introductions['professional'])

def generate_content_sections(topic, post_type, word_count, tone):
    """Generate main content sections"""
    sections = []
    if post_type == 'tutorial':
        sections = [f'## Getting Started with {topic}', f"Before diving into {topic}, it's important to understand the basics. This section will cover the fundamental concepts that form the foundation of your knowledge.", f'## Step-by-Step Process', f"Now that you understand the basics, let's walk through the process step by step. Follow these instructions carefully to achieve the best results.", f'## Common Challenges and Solutions', f'When working with {topic}, you might encounter some common challenges. Here are the most frequent issues and how to solve them.', f'## Best Practices', f'To get the most out of {topic}, follow these proven best practices that have helped countless others succeed.']
    elif post_type == 'review':
        sections = [f'## What is {topic}?', f"Let's start by understanding what {topic} actually is and what it offers. This will help you make an informed decision.", f'## Key Features and Benefits', f'Here are the main features and benefits that make {topic} stand out from the competition.', f'## Potential Drawbacks', f'No product or service is perfect. Here are some areas where {topic} could be improved.', f'## Final Verdict', f"After thorough testing and analysis, here's my honest assessment of {topic} and whether it's worth your time and money."]
    else:
        sections = [f'## Understanding {topic}', f'The first step in mastering {topic} is understanding what it is and why it matters. This foundational knowledge will serve you well.', f'## Key Components and Elements', f"Let's break down the main components that make up {topic}. Understanding these elements is crucial for success.", f'## Practical Applications', f"Knowledge without application is incomplete. Here's how you can apply your understanding of {topic} in real-world scenarios.", f'## Tips and Strategies', f'Based on extensive research and experience, here are the most effective tips and strategies for working with {topic}.']
    return sections

def generate_conclusion(topic, post_type, tone):
    """Generate blog post conclusion"""
    conclusions = {'professional': f"In conclusion, {topic} is a complex but rewarding subject that requires dedication and continuous learning. By following the guidelines and strategies outlined in this post, you'll be well-equipped to succeed.", 'casual': f"And that's a wrap! I hope this post helped you understand {topic} better. Remember, practice makes perfect, so don't be afraid to experiment and learn from your experiences.", 'friendly': f"Thanks for reading! I hope you found this guide helpful. If you have any questions about {topic}, feel free to reach out. I'm always happy to help!", 'authoritative': f'To summarize, mastery of {topic} requires a systematic approach and consistent practice. The information provided in this comprehensive guide will serve as your roadmap to success.'}
    return conclusions.get(tone, conclusions['professional'])

def generate_keywords(topic):
    """Generate SEO keywords"""
    base_keywords = [topic.lower()]
    related_keywords = [f'{topic} guide', f'{topic} tutorial', f'{topic} tips', f'{topic} best practices', f'how to {topic}', f'{topic} for beginners']
    return base_keywords + related_keywords[:5]

def extract_headings(content):
    """Extract headings from content"""
    headings = re.findall('^## (.+)$', content, re.MULTILINE)
    return headings

def calculate_readability(content):
    """Calculate basic readability score"""
    words = content.split()
    sentences = re.split('[.!?]+', content)
    if len(sentences) == 0:
        return 0
    avg_words_per_sentence = len(words) / len(sentences)
    if avg_words_per_sentence <= 10:
        return 90
    elif avg_words_per_sentence <= 15:
        return 70
    elif avg_words_per_sentence <= 20:
        return 50
    else:
        return 30