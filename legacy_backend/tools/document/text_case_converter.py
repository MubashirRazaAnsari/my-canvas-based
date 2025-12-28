import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert text between different cases"""
    try:
        text_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            text_data = file.read().decode('utf-8')
        elif 'text_input' in request.form:
            text_data = request.form['text_input']
        else:
            return {'error': 'No text data provided', 'conversion_type': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'output_text': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'case_type': case_type, 'converted_text': converted_text, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not text_data.strip():
            return {'error': 'Empty text data'}
        case_type = request.form.get('case_type', 'title')
        converted_text = text_data
        if case_type == 'uppercase':
            converted_text = text_data.upper()
        elif case_type == 'lowercase':
            converted_text = text_data.lower()
        elif case_type == 'title':
            converted_text = text_data.title()
        elif case_type == 'sentence':
            sentences = text_data.split('. ')
            converted_text = '. '.join((sentence.capitalize() for sentence in sentences))
        elif case_type == 'camel':
            words = text_data.split()
            if words:
                converted_text = words[0].lower() + ''.join((word.capitalize() for word in words[1:]))
        elif case_type == 'pascal':
            words = text_data.split()
            converted_text = ''.join((word.capitalize() for word in words))
        elif case_type == 'snake':
            converted_text = text_data.lower().replace(' ', '_')
        elif case_type == 'kebab':
            converted_text = text_data.lower().replace(' ', '-')
        elif case_type == 'alternating':
            result = []
            for i, char in enumerate(text_data):
                if char.isalpha():
                    if i % 2 == 0:
                        result.append(char.upper())
                    else:
                        result.append(char.lower())
                else:
                    result.append(char)
            converted_text = ''.join(result)
        else:
            return {'error': f'Unsupported case type: {case_type}'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'case_converted_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Text Case Conversion Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Case type: {case_type}\n')
            f.write('=' * 50 + '\n\n')
            f.write('CONVERTED TEXT:\n')
            f.write(converted_text)
            f.write('\n\n' + '=' * 50 + '\n')
            f.write('ORIGINAL TEXT:\n')
            f.write(text_data)
        original_length = len(text_data)
        converted_length = len(converted_text)
        word_count = len(text_data.split())
        char_count = len(text_data)
        return {'success': True, 'message': f'Text converted to {case_type} case', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'original_text': text_data, 'converted_text': converted_text, 'conversion': {'case_type': case_type, 'original_length': original_length, 'converted_length': converted_length, 'word_count': word_count, 'char_count': char_count}}
    except Exception as e:
        return {'error': f'Text case conversion failed: {str(e)}'}