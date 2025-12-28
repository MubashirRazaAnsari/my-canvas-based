import os
import uuid
from datetime import datetime
import hashlib
import secrets
import string

def run_tool(request):
    """Generate secure passwords with customizable options"""
    try:
        length = request.form.get('length', 12, type=int)
        include_uppercase = request.form.get('include_uppercase', 'true') == 'true'
        include_lowercase = request.form.get('include_lowercase', 'true') == 'true'
        include_numbers = request.form.get('include_numbers', 'true') == 'true'
        include_symbols = request.form.get('include_symbols', 'true') == 'true'
        exclude_chars = request.form.get('exclude_chars', '')
        count = request.form.get('count', 1, type=int)
        if length < 4 or length > 128:
            return {'error': 'Password length must be between 4 and 128 characters', 'strength_analysis': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'settings': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'passwords': passwords}
        if count < 1 or count > 50:
            return {'error': 'Count must be between 1 and 50'}
        char_set = ''
        if include_uppercase:
            char_set += string.ascii_uppercase
        if include_lowercase:
            char_set += string.ascii_lowercase
        if include_numbers:
            char_set += string.digits
        if include_symbols:
            char_set += '!@#$%^&*()_+-=[]{}|;:,.<>?'
        if exclude_chars:
            char_set = ''.join((c for c in char_set if c not in exclude_chars))
        if not char_set:
            return {'error': 'At least one character type must be selected'}
        passwords = []
        for _ in range(count):
            password = ''.join((secrets.choice(char_set) for _ in range(length)))
            passwords.append(password)

        def calculate_strength(password):
            score = 0
            if len(password) >= 8:
                score += 1
            if len(password) >= 12:
                score += 1
            if any((c.islower() for c in password)):
                score += 1
            if any((c.isupper() for c in password)):
                score += 1
            if any((c.isdigit() for c in password)):
                score += 1
            if any((c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)):
                score += 1
            if score <= 2:
                return 'Weak'
            elif score <= 4:
                return 'Medium'
            else:
                return 'Strong'
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'passwords_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Password Generator Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Length: {length} characters\n')
            f.write(f'Count: {count} passwords\n')
            f.write(f'Include Uppercase: {include_uppercase}\n')
            f.write(f'Include Lowercase: {include_lowercase}\n')
            f.write(f'Include Numbers: {include_numbers}\n')
            f.write(f'Include Symbols: {include_symbols}\n')
            if exclude_chars:
                f.write(f'Excluded Characters: {exclude_chars}\n')
            f.write('=' * 50 + '\n\n')
            f.write('Generated Passwords:\n')
            for i, password in enumerate(passwords, 1):
                strength = calculate_strength(password)
                f.write(f'{i:2d}. {password} (Strength: {strength})\n')
        return {'success': True, 'message': f'Successfully generated {count} secure passwords', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'passwords': passwords, 'statistics': {'length': length, 'count': count, 'include_uppercase': include_uppercase, 'include_lowercase': include_lowercase, 'include_numbers': include_numbers, 'include_symbols': include_symbols, 'exclude_chars': exclude_chars, 'generated_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Password generation failed: {str(e)}'}