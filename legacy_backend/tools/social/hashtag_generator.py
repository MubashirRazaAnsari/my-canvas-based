import os
import uuid
from datetime import datetime
import requests
import json
import re
from urllib.parse import urlparse, parse_qs
import time

def run_tool(request):
    """Hashtag generator - Generate relevant hashtags for social media posts"""
    try:
        text = request.form.get('text', '').strip()
        platform = request.form.get('platform', 'general')
        hashtag_count = request.form.get('hashtag_count', 10, type=int)
        include_trending = request.form.get('include_trending', 'false') == 'true'
        if not text:
            return {'error': 'Text content is required', 'style': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'analysis': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'platform': platform, 'hashtags': hashtags}
        if hashtag_count < 1 or hashtag_count > 30:
            return {'error': 'Hashtag count must be between 1 and 30'}
        if platform not in ['general', 'instagram', 'twitter', 'tiktok', 'linkedin', 'facebook']:
            return {'error': 'Invalid platform'}
        keywords = extract_keywords(text)
        hashtags = generate_hashtags(keywords, platform, hashtag_count)
        if include_trending:
            trending_hashtags = get_trending_hashtags(platform)
            hashtags.extend(trending_hashtags[:5])
        hashtags = list(dict.fromkeys(hashtags))[:hashtag_count]
        categorized_hashtags = categorize_hashtags(hashtags, keywords)
        combinations = generate_hashtag_combinations(hashtags, platform)
        return {'success': True, 'message': f'Generated {len(hashtags)} hashtags for {platform}', 'hashtags': {'all': hashtags, 'categorized': categorized_hashtags, 'combinations': combinations}, 'analysis': {'platform': platform, 'text_length': len(text), 'keywords_found': len(keywords), 'hashtags_generated': len(hashtags), 'include_trending': include_trending}}
    except Exception as e:
        return {'error': f'Hashtag generation failed: {str(e)}'}

def extract_keywords(text):
    """Extract relevant keywords from text"""
    clean_text = re.sub('[^\\w\\s]', ' ', text.lower())
    words = clean_text.split()
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
    keywords = [word for word in words if word not in stop_words and len(word) > 2]
    word_freq = {}
    for word in keywords:
        word_freq[word] = word_freq.get(word, 0) + 1
    return sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:20]

def generate_hashtags(keywords, platform, count):
    """Generate hashtags based on keywords and platform"""
    hashtags = []
    if platform == 'instagram':
        for word, freq in keywords[:count // 2]:
            hashtags.append(f'#{word}')
            hashtags.append(f'#{word}life')
            hashtags.append(f'#{word}love')
        lifestyle_tags = ['#lifestyle', '#photography', '#instagood', '#beautiful', '#happy', '#nature', '#art', '#fashion', '#food', '#travel']
        hashtags.extend(lifestyle_tags[:count // 4])
    elif platform == 'twitter':
        for word, freq in keywords[:count // 2]:
            hashtags.append(f'#{word}')
        trending_tags = ['#news', '#trending', '#viral', '#breaking', '#update', '#tech', '#business', '#politics']
        hashtags.extend(trending_tags[:count // 4])
    elif platform == 'tiktok':
        for word, freq in keywords[:count // 3]:
            hashtags.append(f'#{word}')
            hashtags.append(f'#{word}tok')
        viral_tags = ['#fyp', '#foryou', '#viral', '#trending', '#dance', '#comedy', '#funny', '#challenge']
        hashtags.extend(viral_tags[:count // 3])
    elif platform == 'linkedin':
        for word, freq in keywords[:count // 2]:
            hashtags.append(f'#{word}')
        professional_tags = ['#business', '#career', '#professional', '#networking', '#leadership', '#innovation', '#success', '#motivation']
        hashtags.extend(professional_tags[:count // 4])
    else:
        for word, freq in keywords[:count]:
            hashtags.append(f'#{word}')
    return hashtags[:count]

def get_trending_hashtags(platform):
    """Get trending hashtags for platform (mock implementation)"""
    trending = {'instagram': ['#instagood', '#photooftheday', '#fashion', '#beautiful', '#happy', '#cute', '#followme', '#like4like', '#follow', '#me'], 'twitter': ['#trending', '#breaking', '#news', '#viral', '#update', '#tech', '#business', '#politics', '#sports', '#entertainment'], 'tiktok': ['#fyp', '#foryou', '#viral', '#trending', '#dance', '#comedy', '#funny', '#challenge', '#duet', '#stitch'], 'linkedin': ['#business', '#career', '#professional', '#networking', '#leadership', '#innovation', '#success', '#motivation', '#entrepreneur', '#startup'], 'facebook': ['#facebook', '#social', '#community', '#friends', '#family', '#memories', '#life', '#love', '#happy', '#fun']}
    return trending.get(platform, trending['instagram'])

def categorize_hashtags(hashtags, keywords):
    """Categorize hashtags by type"""
    categories = {'keywords': [], 'lifestyle': [], 'trending': [], 'platform_specific': []}
    keyword_words = [word for word, freq in keywords]
    for hashtag in hashtags:
        tag = hashtag[1:].lower()
        if any((word in tag for word in keyword_words)):
            categories['keywords'].append(hashtag)
        elif tag in ['lifestyle', 'photography', 'beautiful', 'happy', 'nature', 'art', 'fashion', 'food', 'travel']:
            categories['lifestyle'].append(hashtag)
        elif tag in ['trending', 'viral', 'fyp', 'foryou', 'breaking', 'news']:
            categories['trending'].append(hashtag)
        else:
            categories['platform_specific'].append(hashtag)
    return categories

def generate_hashtag_combinations(hashtags, platform):
    """Generate hashtag combinations for different post types"""
    combinations = {'short_post': hashtags[:5], 'medium_post': hashtags[:10], 'long_post': hashtags[:20] if len(hashtags) > 20 else hashtags}
    if platform == 'instagram':
        combinations['story'] = hashtags[:3]
        combinations['reel'] = hashtags[:8]
    elif platform == 'twitter':
        combinations['tweet'] = hashtags[:3]
        combinations['thread'] = hashtags[:5]
    return combinations