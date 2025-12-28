import hashlib
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Generate various types of hashes"""
    try:
        input_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            input_data = file.read()
        elif 'text_data' in request.form:
            input_data = request.form['text_data'].encode('utf-8')
        else:
            return {'error': 'No input data provided', 'hashes': hashes, 'verification': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'input_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not input_data:
            return {'error': 'Empty input data'}
        hash_types = request.form.getlist('hash_types') or ['md5', 'sha1', 'sha256']
        include_salt = request.form.get('include_salt', 'false').lower() == 'true'
        salt = request.form.get('salt', '')
        hashes = {}
        for hash_type in hash_types:
            if hash_type == 'md5':
                hasher = hashlib.md5()
            elif hash_type == 'sha1':
                hasher = hashlib.sha1()
            elif hash_type == 'sha256':
                hasher = hashlib.sha256()
            elif hash_type == 'sha512':
                hasher = hashlib.sha512()
            elif hash_type == 'blake2b':
                hasher = hashlib.blake2b()
            elif hash_type == 'blake2s':
                hasher = hashlib.blake2s()
            else:
                continue
            if include_salt and salt:
                hasher.update(salt.encode('utf-8'))
            hasher.update(input_data)
            hashes[hash_type] = hasher.hexdigest()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'hashes_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Hash Generation Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Input type: {('File' if 'file' in request.files else 'Text')}\n")
            f.write(f'Include salt: {include_salt}\n')
            if include_salt and salt:
                f.write(f'Salt: {salt}\n')
            f.write('=' * 50 + '\n\n')
            f.write('Generated Hashes:\n')
            for hash_type, hash_value in hashes.items():
                f.write(f'{hash_type.upper()}: {hash_value}\n')
            f.write('\n' + '=' * 50 + '\n')
            if 'file' in request.files:
                f.write(f"File: {request.files['file'].filename}\n")
                f.write(f'File size: {len(input_data)} bytes\n')
            else:
                f.write(f"Text input: {request.form['text_data'][:100]}{('...' if len(request.form['text_data']) > 100 else '')}\n")
        return {'success': True, 'message': 'Hashes generated successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'hashes': hashes, 'statistics': {'hash_types': list(hashes.keys()), 'input_size': len(input_data), 'include_salt': include_salt, 'salt_used': salt if include_salt else None}}
    except Exception as e:
        return {'error': f'Hash generation failed: {str(e)}'}