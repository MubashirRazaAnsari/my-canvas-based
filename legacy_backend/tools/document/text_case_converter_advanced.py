import os
import uuid
from datetime import datetime
import json
import re
import random
import string

def run_tool(request):
    """Text case converter - Convert text between different cases"""
    try:
        text = request.form.get('text', '').strip()
        case_type = request.form.get('case_type', 'title')
        if not text:
            return {'error': 'Text is required', 'conversion_type': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'conversions': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'output_text': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'case_type': case_type, 'converted_text': converted_text, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if case_type not in ['upper', 'lower', 'title', 'sentence', 'camel', 'pascal', 'snake', 'kebab', 'constant']:
            return {'error': 'Invalid case type'}
        converted_text = convert_text_case(text, case_type)
        all_cases = {'original': text, 'upper': text.upper(), 'lower': text.lower(), 'title': text.title(), 'sentence': text.capitalize(), 'camel': to_camel_case(text), 'pascal': to_pascal_case(text), 'snake': to_snake_case(text), 'kebab': to_kebab_case(text), 'constant': to_constant_case(text)}
        stats = {'character_count': len(text), 'word_count': len(text.split()), 'line_count': len(text.splitlines()), 'sentence_count': len(re.split('[.!?]+', text)), 'paragraph_count': len([p for p in text.split('\n\n') if p.strip()])}
        return {'success': True, 'message': f'Text converted to {case_type} case successfully', 'converted_text': converted_text, 'all_cases': all_cases, 'statistics': stats, 'conversion_info': {'case_type': case_type, 'original_length': len(text), 'converted_length': len(converted_text)}}
    except Exception as e:
        return {'error': f'Text case conversion failed: {str(e)}'}

def convert_text_case(text, case_type):
    """Convert text to specified case type"""
    if case_type == 'upper':
        return text.upper()
    elif case_type == 'lower':
        return text.lower()
    elif case_type == 'title':
        return text.title()
    elif case_type == 'sentence':
        return text.capitalize()
    elif case_type == 'camel':
        return to_camel_case(text)
    elif case_type == 'pascal':
        return to_pascal_case(text)
    elif case_type == 'snake':
        return to_snake_case(text)
    elif case_type == 'kebab':
        return to_kebab_case(text)
    elif case_type == 'constant':
        return to_constant_case(text)
    else:
        return text

def to_camel_case(text):
    """Convert to camelCase"""
    words = re.findall('[a-zA-Z0-9]+', text)
    if not words:
        return text
    return words[0].lower() + ''.join((word.capitalize() for word in words[1:]))

def to_pascal_case(text):
    """Convert to PascalCase"""
    words = re.findall('[a-zA-Z0-9]+', text)
    if not words:
        return text
    return ''.join((word.capitalize() for word in words))

def to_snake_case(text):
    """Convert to snake_case"""
    text = re.sub('([a-z0-9])([A-Z])', '\\1_\\2', text)
    text = re.sub('[\\s\\-]+', '_', text)
    text = re.sub('[^a-zA-Z0-9_]', '', text)
    return text.lower()

def to_kebab_case(text):
    """Convert to kebab-case"""
    text = re.sub('([a-z0-9])([A-Z])', '\\1-\\2', text)
    text = re.sub('[\\s_]+', '-', text)
    text = re.sub('[^a-zA-Z0-9\\-]', '', text)
    return text.lower()

def to_constant_case(text):
    """Convert to CONSTANT_CASE"""
    return to_snake_case(text).upper()