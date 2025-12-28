import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re
import base64

def run_tool(request):
    """Base64 encoder/decoder - Encode and decode Base64 strings"""
    try:
        action = request.form.get('action', 'encode')
        input_text = request.form.get('input_text', '').strip()
        format_output = request.form.get('format_output', 'text')
        if not input_text:
            return {'error': 'Input text is required', 'output': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'encoding': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'encoded': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'input': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if action == 'encode':
            try:
                encoded_bytes = input_text.encode('utf-8')
                encoded_text = base64.b64encode(encoded_bytes).decode('utf-8')
                if format_output == 'url_safe':
                    encoded_text = base64.urlsafe_b64encode(encoded_bytes).decode('utf-8')
                elif format_output == 'json':
                    encoded_text = json.dumps({'encoded': encoded_text})
                return {'success': True, 'message': 'Text encoded to Base64 successfully', 'action': 'encode', 'input_text': input_text, 'output_text': encoded_text, 'format': format_output, 'stats': {'input_length': len(input_text), 'output_length': len(encoded_text), 'encoding_ratio': len(encoded_text) / len(input_text) if len(input_text) > 0 else 0}, 'timestamp': datetime.now().isoformat()}
            except Exception as e:
                return {'error': f'Encoding failed: {str(e)}'}
        elif action == 'decode':
            try:
                if format_output == 'url_safe':
                    decoded_bytes = base64.urlsafe_b64decode(input_text)
                else:
                    decoded_bytes = base64.b64decode(input_text)
                decoded_text = decoded_bytes.decode('utf-8')
                return {'success': True, 'message': 'Base64 decoded successfully', 'action': 'decode', 'input_text': input_text, 'output_text': decoded_text, 'format': format_output, 'stats': {'input_length': len(input_text), 'output_length': len(decoded_text), 'decoding_ratio': len(decoded_text) / len(input_text) if len(input_text) > 0 else 0}, 'timestamp': datetime.now().isoformat()}
            except Exception as e:
                return {'error': f'Decoding failed: {str(e)}'}
        else:
            return {'error': "Invalid action. Use 'encode' or 'decode'"}
    except Exception as e:
        return {'error': f'Base64 operation failed: {str(e)}'}

def validate_base64(text):
    """Validate if text is valid Base64"""
    try:
        base64.b64decode(text, validate=True)
        return True
    except:
        return False