import base64
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Encode and decode Base64 text"""
    try:
        action = request.form.get('action', 'encode')
        input_text = request.form.get('input_text', '')
        if not input_text.strip():
            return {'error': 'Input text is required', 'conversion': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'output': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'input': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'operation': operation}
        if action == 'encode':
            try:
                encoding = request.form.get('input_encoding', 'utf-8')
                encoded_bytes = input_text.encode(encoding)
                encoded_text = base64.b64encode(encoded_bytes).decode('ascii')
                result_text = encoded_text
                operation = 'Encoded'
            except UnicodeEncodeError as e:
                return {'error': f'Failed to encode text: {str(e)}'}
        elif action == 'decode':
            try:
                decoded_bytes = base64.b64decode(input_text)
                try:
                    decoded_text = decoded_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    decoded_text = decoded_bytes.hex()
                result_text = decoded_text
                operation = 'Decoded'
            except Exception as e:
                return {'error': f'Failed to decode Base64: {str(e)}'}
        else:
            return {'error': "Invalid action. Choose 'encode' or 'decode'"}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'base64_{action}_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Base64 {operation} Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Action: {action.upper()}\n')
            f.write('=' * 50 + '\n\n')
            f.write(f'Input Text:\n{input_text}\n\n')
            f.write(f'{operation} Result:\n{result_text}\n')
            if action == 'encode':
                f.write(f'\nInput Length: {len(input_text)} characters\n')
                f.write(f'Encoded Length: {len(result_text)} characters\n')
            else:
                f.write(f'\nInput Length: {len(input_text)} characters\n')
                f.write(f'Decoded Length: {len(result_text)} characters\n')
        return {'success': True, 'message': f'Base64 {operation.lower()} completed successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'input_text': input_text, 'result_text': result_text, 'action': action, 'statistics': {'input_length': len(input_text), 'result_length': len(result_text), 'operation': operation}}
    except Exception as e:
        return {'error': f'Base64 operation failed: {str(e)}'}