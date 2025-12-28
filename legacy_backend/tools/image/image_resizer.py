from PIL import Image
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Resize and compress images"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'file_size': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'original_size': original_size, 'batch_files': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'processing_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'new_file_size': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'quality': quality, 'format': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'original_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'new_size': new_size, 'original_file_size': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        width = request.form.get('width', type=int)
        height = request.form.get('height', type=int)
        quality = request.form.get('quality', 85, type=int)
        maintain_aspect = request.form.get('maintain_aspect', 'true').lower() == 'true'
        if not width or not height:
            return {'error': 'Width and height are required'}
        if quality < 1 or quality > 100:
            return {'error': 'Quality must be between 1 and 100'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        output_filename = f'{original_name}_resized_{timestamp}_{unique_id}.jpg'
        output_path = os.path.join('static', output_filename)
        file.seek(0)
        file_header = file.read(10)
        file.seek(0)
        if not any((file_header.startswith(sig) for sig in [b'\xff\xd8\xff', b'\x89PNG\r\n\x1a\n', b'GIF87a', b'GIF89a', b'BM'])):
            return {'error': f'Unsupported file format. Please upload a valid image file (JPEG, PNG, GIF, BMP). Received: {file.filename}'}
        with Image.open(file) as img:
            original_size = img.size
            original_format = img.format
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            if maintain_aspect:
                img.thumbnail((width, height), Image.Resampling.LANCZOS)
                new_size = img.size
            else:
                img = img.resize((width, height), Image.Resampling.LANCZOS)
                new_size = (width, height)
            img.save(output_path, 'JPEG', quality=quality, optimize=True)
            original_size_bytes = file.seek(0, 2) or file.tell()
            file.seek(0)
            new_size_bytes = os.path.getsize(output_path)
            compression_ratio = (1 - new_size_bytes / original_size_bytes) * 100
            return {'success': True, 'message': 'Image resized and compressed successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'original_size': original_size, 'new_size': new_size, 'original_format': original_format, 'compression_ratio': round(compression_ratio, 2), 'quality': quality, 'original_file_size': original_size_bytes, 'new_file_size': new_size_bytes}
    except Exception as e:
        return {'error': f'Image processing failed: {str(e)}'}