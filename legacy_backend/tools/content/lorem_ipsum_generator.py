import os
import uuid
from datetime import datetime
import json
import re
import random
import string

def run_tool(request):
    """Lorem ipsum generator - Generate placeholder text"""
    try:
        text_type = request.form.get('text_type', 'paragraph')
        count = request.form.get('count', 1, type=int)
        length = request.form.get('length', 'medium')
        language = request.form.get('language', 'latin')
        if count < 1 or count > 20:
            return {'error': 'Count must be between 1 and 20', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'generated_text': generated_text}
        if text_type not in ['paragraph', 'sentence', 'word', 'title']:
            return {'error': 'Invalid text type'}
        if length not in ['short', 'medium', 'long']:
            return {'error': 'Invalid length'}
        if language not in ['latin', 'english', 'mixed']:
            return {'error': 'Invalid language'}
        generated_text = generate_lorem_text(text_type, count, length, language)
        stats = {'character_count': len(generated_text), 'word_count': len(generated_text.split()), 'sentence_count': len(re.split('[.!?]+', generated_text)), 'paragraph_count': len([p for p in generated_text.split('\n\n') if p.strip()])}
        return {'success': True, 'message': f'Generated {count} {text_type}(s) successfully', 'generated_text': generated_text, 'text_info': {'type': text_type, 'count': count, 'length': length, 'language': language}, 'statistics': stats}
    except Exception as e:
        return {'error': f'Lorem ipsum generation failed: {str(e)}'}

def generate_lorem_text(text_type, count, length, language):
    """Generate lorem ipsum text based on parameters"""
    lorem_words = ['lorem', 'ipsum', 'dolor', 'sit', 'amet', 'consectetur', 'adipiscing', 'elit', 'sed', 'do', 'eiusmod', 'tempor', 'incididunt', 'ut', 'labore', 'et', 'dolore', 'magna', 'aliqua', 'enim', 'ad', 'minim', 'veniam', 'quis', 'nostrud', 'exercitation', 'ullamco', 'laboris', 'nisi', 'aliquip', 'ex', 'ea', 'commodo', 'consequat', 'duis', 'aute', 'irure', 'in', 'reprehenderit', 'voluptate', 'velit', 'esse', 'cillum', 'fugiat', 'nulla', 'pariatur', 'excepteur', 'sint', 'occaecat', 'cupidatat', 'non', 'proident', 'sunt', 'culpa', 'qui', 'officia', 'deserunt', 'mollit', 'anim', 'id', 'est', 'laborum']
    english_words = ['the', 'quick', 'brown', 'fox', 'jumps', 'over', 'lazy', 'dog', 'hello', 'world', 'this', 'is', 'a', 'test', 'sample', 'text', 'generated', 'by', 'lorem', 'ipsum', 'generator', 'tool', 'for', 'placeholder', 'content', 'web', 'development', 'design', 'mockup', 'prototype', 'demo', 'example']
    if language == 'latin':
        words = lorem_words
    elif language == 'english':
        words = english_words
    else:
        words = lorem_words + english_words
    if text_type == 'word':
        return ' '.join(random.choices(words, k=count))
    elif text_type == 'sentence':
        sentences = []
        for _ in range(count):
            sentence_length = get_sentence_length(length)
            sentence_words = random.choices(words, k=sentence_length)
            sentence = ' '.join(sentence_words).capitalize() + '.'
            sentences.append(sentence)
        return ' '.join(sentences)
    elif text_type == 'paragraph':
        paragraphs = []
        for _ in range(count):
            paragraph_sentences = []
            sentence_count = get_paragraph_sentence_count(length)
            for _ in range(sentence_count):
                sentence_length = get_sentence_length(length)
                sentence_words = random.choices(words, k=sentence_length)
                sentence = ' '.join(sentence_words).capitalize() + '.'
                paragraph_sentences.append(sentence)
            paragraph = ' '.join(paragraph_sentences)
            paragraphs.append(paragraph)
        return '\n\n'.join(paragraphs)
    elif text_type == 'title':
        titles = []
        for _ in range(count):
            title_length = get_title_length(length)
            title_words = random.choices(words, k=title_length)
            title = ' '.join((word.capitalize() for word in title_words))
            titles.append(title)
        return '\n'.join(titles)
    return ''

def get_sentence_length(length):
    """Get sentence length based on length parameter"""
    if length == 'short':
        return random.randint(3, 6)
    elif length == 'medium':
        return random.randint(6, 12)
    else:
        return random.randint(12, 20)

def get_paragraph_sentence_count(length):
    """Get paragraph sentence count based on length parameter"""
    if length == 'short':
        return random.randint(2, 4)
    elif length == 'medium':
        return random.randint(4, 7)
    else:
        return random.randint(7, 12)

def get_title_length(length):
    """Get title length based on length parameter"""
    if length == 'short':
        return random.randint(2, 4)
    elif length == 'medium':
        return random.randint(4, 6)
    else:
        return random.randint(6, 8)