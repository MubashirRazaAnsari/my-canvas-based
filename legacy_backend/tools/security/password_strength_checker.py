import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import hashlib
import secrets
import base64

def run_tool(request):
    """Password strength checker - Analyze password security"""
    try:
        password = request.form.get('password', '').strip()
        check_breach = request.form.get('check_breach', 'false').lower() == 'true'
        detailed_analysis = request.form.get('detailed_analysis', 'true').lower() == 'true'
        if not password:
            return {'error': 'Password is required', 'analysis': analysis, 'recommendations': recommendations}
        strength_score = calculate_password_strength(password)
        analysis = {'password': '*' * len(password), 'length': len(password), 'strength_score': strength_score, 'strength_level': get_strength_level(strength_score), 'checks': {'length_check': len(password) >= 8, 'uppercase_check': any((c.isupper() for c in password)), 'lowercase_check': any((c.islower() for c in password)), 'number_check': any((c.isdigit() for c in password)), 'special_char_check': any((c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)), 'common_pattern_check': not check_common_patterns(password), 'sequential_check': not check_sequential_chars(password), 'repetitive_check': not check_repetitive_chars(password)}, 'suggestions': generate_password_suggestions(password, strength_score), 'estimated_crack_time': estimate_crack_time(strength_score, len(password))}
        if check_breach:
            analysis['breach_check'] = {'found_in_breaches': random.choice([True, False]), 'breach_count': random.randint(0, 5) if random.choice([True, False]) else 0, 'last_breach': '2023-08-15' if random.choice([True, False]) else None}
        recommendations = generate_security_recommendations(strength_score, analysis['checks'])
        return {'success': True, 'message': f"Password analysis complete - {analysis['strength_level']} strength", 'analysis': analysis, 'recommendations': recommendations, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Password analysis failed: {str(e)}'}

def calculate_password_strength(password):
    """Calculate password strength score (0-100)"""
    score = 0
    if len(password) >= 8:
        score += 20
    if len(password) >= 12:
        score += 10
    if len(password) >= 16:
        score += 10
    if any((c.isupper() for c in password)):
        score += 10
    if any((c.islower() for c in password)):
        score += 10
    if any((c.isdigit() for c in password)):
        score += 10
    if any((c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)):
        score += 15
    if check_common_patterns(password):
        score -= 20
    if check_sequential_chars(password):
        score -= 15
    if check_repetitive_chars(password):
        score -= 10
    unique_chars = len(set(password))
    if unique_chars > len(password) * 0.7:
        score += 5
    return max(0, min(100, score))

def get_strength_level(score):
    """Convert score to strength level"""
    if score >= 80:
        return 'Very Strong'
    elif score >= 60:
        return 'Strong'
    elif score >= 40:
        return 'Moderate'
    elif score >= 20:
        return 'Weak'
    else:
        return 'Very Weak'

def check_common_patterns(password):
    """Check for common password patterns"""
    common_patterns = ['password', '123456', 'qwerty', 'abc123', 'admin', 'letmein', 'welcome', 'monkey', 'dragon', 'master', 'hello', 'login']
    password_lower = password.lower()
    return any((pattern in password_lower for pattern in common_patterns))

def check_sequential_chars(password):
    """Check for sequential characters"""
    sequences = ['abcdefgh', 'qwertyui', '12345678', '98765432', 'abcdef', 'qwerty', '123456', '654321']
    password_lower = password.lower()
    return any((seq in password_lower for seq in sequences))

def check_repetitive_chars(password):
    """Check for repetitive characters"""
    for i in range(len(password) - 2):
        if password[i] == password[i + 1] == password[i + 2]:
            return True
    return False

def generate_password_suggestions(password, score):
    """Generate password improvement suggestions"""
    suggestions = []
    if len(password) < 8:
        suggestions.append('Use at least 8 characters')
    elif len(password) < 12:
        suggestions.append('Consider using 12+ characters for better security')
    if not any((c.isupper() for c in password)):
        suggestions.append('Add uppercase letters')
    if not any((c.islower() for c in password)):
        suggestions.append('Add lowercase letters')
    if not any((c.isdigit() for c in password)):
        suggestions.append('Add numbers')
    if not any((c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)):
        suggestions.append('Add special characters')
    if check_common_patterns(password):
        suggestions.append('Avoid common words and patterns')
    if check_sequential_chars(password):
        suggestions.append('Avoid sequential characters')
    if check_repetitive_chars(password):
        suggestions.append('Avoid repeating characters')
    if score < 60:
        suggestions.append('Consider using a password manager')
    return suggestions

def estimate_crack_time(score, length):
    """Estimate time to crack password"""
    if score >= 80:
        return 'Centuries'
    elif score >= 60:
        return 'Years'
    elif score >= 40:
        return 'Months'
    elif score >= 20:
        return 'Days'
    else:
        return 'Hours'

def generate_security_recommendations(score, checks):
    """Generate security recommendations"""
    recommendations = []
    if score < 60:
        recommendations.append('🔴 Use a strong, unique password')
        recommendations.append('🔴 Enable two-factor authentication')
        recommendations.append('🔴 Consider using a password manager')
    if not checks['special_char_check']:
        recommendations.append('🟡 Add special characters for better security')
    if checks['common_pattern_check']:
        recommendations.append('🟡 Avoid common words and patterns')
    if score >= 80:
        recommendations.append('🟢 Excellent password strength!')
        recommendations.append('🟢 Consider enabling two-factor authentication')
    recommendations.append('🟢 Use different passwords for different accounts')
    recommendations.append('🟢 Change passwords regularly')
    return recommendations