from PIL import Image
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert images between different formats"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'conversion_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'conversion': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'images': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'bulk_downloads': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        target_format = request.form.get('target_format', request.form.get('output_format', 'PNG')).upper()
        quality = request.form.get('quality', 95, type=int)
        supported_formats = ['PNG', 'JPEG', 'JPG', 'WEBP', 'BMP', 'TIFF']
        if target_format not in supported_formats:
            return {'error': f"Unsupported format. Choose from: {', '.join(supported_formats)}"}
        if target_format in ['JPEG', 'JPG', 'WEBP'] and (quality < 1 or quality > 100):
            return {'error': 'Quality must be between 1 and 100 for JPEG/WEBP'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        output_filename = f'{original_name}_converted_{timestamp}_{unique_id}.{target_format.lower()}'
        output_path = os.path.join('static', output_filename)
        with Image.open(file) as img:
            original_format = img.format
            original_mode = img.mode
            original_size = img.size
            if target_format in ['JPEG', 'JPG']:
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                img.save(output_path, 'JPEG', quality=quality, optimize=True)
            elif target_format == 'WEBP':
                if img.mode in ('RGBA', 'LA', 'P'):
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    pass
                else:
                    img = img.convert('RGB')
                img.save(output_path, 'WEBP', quality=quality, optimize=True)
            elif target_format == 'PNG':
                img.save(output_path, 'PNG', optimize=True)
            elif target_format == 'BMP':
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                img.save(output_path, 'BMP')
            elif target_format == 'TIFF':
                img.save(output_path, 'TIFF', compression='lzw')
            original_size_bytes = file.seek(0, 2) or file.tell()
            file.seek(0)
            new_size_bytes = os.path.getsize(output_path)
            compression_ratio = (1 - new_size_bytes / original_size_bytes) * 100 if original_size_bytes > 0 else 0
            return {'success': True, 'message': f'Image converted from {original_format} to {target_format}', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'conversion': {'from_format': original_format, 'to_format': target_format, 'original_mode': original_mode, 'new_mode': img.mode, 'quality': quality if target_format in ['JPEG', 'JPG', 'WEBP'] else None}, 'statistics': {'original_size': original_size, 'original_size_bytes': original_size_bytes, 'new_size_bytes': new_size_bytes, 'compression_ratio': round(compression_ratio, 2)}}
    except Exception as e:
        return {'error': f'Image conversion failed: {str(e)}'}