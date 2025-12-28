import os
import uuid
from datetime import datetime
import re
import json

def run_tool(request):
    """Extract phone numbers from text"""
    try:
        text_input = request.form.get('text_input', '')
        file = request.files.get('file')
        country_code = request.form.get('country_code', 'US')
        if not text_input and (not file):
            return {'error': 'Please provide text input or upload a file', 'phones': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'extracted_phones': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if file:
            try:
                text_content = file.read().decode('utf-8')
            except UnicodeDecodeError:
                return {'error': 'File contains invalid text encoding. Please ensure the file is UTF-8 encoded.'}
        else:
            text_content = text_input
        patterns = {'US': '\\b(?:\\+?1[-.\\s]?)?\\(?([0-9]{3})\\)?[-.\\s]?([0-9]{3})[-.\\s]?([0-9]{4})\\b', 'UK': '\\b(?:\\+?44[-.\\s]?)?(?:\\(0\\))?([0-9]{2,4})[-.\\s]?([0-9]{3,4})[-.\\s]?([0-9]{3,4})\\b', 'CA': '\\b(?:\\+?1[-.\\s]?)?\\(?([0-9]{3})\\)?[-.\\s]?([0-9]{3})[-.\\s]?([0-9]{4})\\b', 'AU': '\\b(?:\\+?61[-.\\s]?)?(?:\\(0\\))?([0-9]{2})[-.\\s]?([0-9]{4})[-.\\s]?([0-9]{4})\\b', 'DE': '\\b(?:\\+?49[-.\\s]?)?(?:\\(0\\))?([0-9]{2,4})[-.\\s]?([0-9]{3,4})[-.\\s]?([0-9]{3,4})\\b', 'FR': '\\b(?:\\+?33[-.\\s]?)?(?:\\(0\\))?([0-9]{1,2})[-.\\s]?([0-9]{2})[-.\\s]?([0-9]{2})[-.\\s]?([0-9]{2})[-.\\s]?([0-9]{2})\\b', 'GENERIC': '\\b(?:\\+?[1-9]\\d{1,14})\\b|\\b(?:\\+?[1-9]\\d{0,3}[-.\\s]?)?\\(?([0-9]{2,4})\\)?[-.\\s]?([0-9]{2,4})[-.\\s]?([0-9]{2,4})\\b'}
        pattern = patterns.get(country_code, patterns['GENERIC'])
        phone_numbers = re.findall(pattern, text_content)
        formatted_numbers = []
        for match in phone_numbers:
            if isinstance(match, tuple):
                number = ''.join([group for group in match if group])
                if len(number) >= 7:
                    formatted_numbers.append(number)
            elif len(match) >= 7:
                formatted_numbers.append(match)
        unique_numbers = []
        seen = set()
        for number in formatted_numbers:
            normalized = re.sub('[^\\d+]', '', number)
            if normalized not in seen:
                unique_numbers.append(number)
                seen.add(normalized)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'extracted_phones_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Phone Number Extractor Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Source: {('File' if file else 'Text Input')}\n")
            f.write(f'Country Code: {country_code}\n')
            if file:
                f.write(f'Filename: {file.filename}\n')
            f.write('=' * 50 + '\n\n')
            f.write(f'Total Phone Numbers Found: {len(unique_numbers)}\n\n')
            f.write('All Phone Numbers:\n')
            for i, number in enumerate(unique_numbers, 1):
                f.write(f'{i:3d}. {number}\n')
        return {'success': True, 'message': f'Successfully extracted {len(unique_numbers)} phone numbers', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'phone_numbers': unique_numbers, 'statistics': {'total_numbers': len(unique_numbers), 'country_code': country_code, 'source': 'file' if file else 'text', 'filename': file.filename if file else None, 'extracted_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Phone number extraction failed: {str(e)}'}