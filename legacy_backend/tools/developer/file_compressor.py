import zipfile
import os
import uuid
from datetime import datetime
import tempfile
import shutil

def run_tool(request):
    """Compress files into ZIP or extract ZIP files"""
    try:
        action = request.form.get('action', 'compress')
        if action == 'compress':
            return compress_files(request)
        elif action == 'extract':
            return extract_files(request)
        else:
            return {'error': "Invalid action. Choose 'compress' or 'extract'", 'compression_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
    except Exception as e:
        return {'error': f'File compression/extraction failed: {str(e)}'}

def compress_files(request):
    """Compress files into ZIP archive"""
    if 'files' not in request.files:
        return {'error': 'No files provided for compression'}
    files = request.files.getlist('files')
    if not files or all((f.filename == '' for f in files)):
        return {'error': 'No files selected'}
    compression_level = request.form.get('compression_level', 6, type=int)
    archive_name = request.form.get('archive_name', 'archive')
    if compression_level < 0 or compression_level > 9:
        compression_level = 6
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    output_filename = f'{archive_name}_{timestamp}_{unique_id}.zip'
    output_path = os.path.join('static', output_filename)
    total_size = 0
    file_count = 0
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zipf:
        for file in files:
            if file.filename:
                file_count += 1
                file_size = file.seek(0, 2) or file.tell()
                file.seek(0)
                total_size += file_size
                zipf.writestr(file.filename, file.read())
    compressed_size = os.path.getsize(output_path)
    compression_ratio = (1 - compressed_size / total_size) * 100 if total_size > 0 else 0
    return {'success': True, 'message': f'Successfully compressed {file_count} files', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'statistics': {'file_count': file_count, 'original_size': total_size, 'compressed_size': compressed_size, 'compression_ratio': round(compression_ratio, 2), 'compression_level': compression_level, 'archive_name': archive_name}}

def extract_files(request):
    """Extract files from ZIP archive"""
    if 'file' not in request.files:
        return {'error': 'No ZIP file provided for extraction'}
    file = request.files['file']
    if file.filename == '':
        return {'error': 'No file selected'}
    if not file.filename.lower().endswith('.zip'):
        return {'error': 'Please upload a ZIP file'}
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    extract_dir = f'extracted_{timestamp}_{unique_id}'
    extract_path = os.path.join('static', extract_dir)
    try:
        os.makedirs(extract_path, exist_ok=True)
        file_count = 0
        extracted_files = []
        with zipfile.ZipFile(file, 'r') as zipf:
            for member in zipf.infolist():
                if member.filename.startswith('/') or '..' in member.filename:
                    continue
                file_count += 1
                zipf.extract(member, extract_path)
                extracted_files.append(member.filename)
        output_filename = f'extracted_{timestamp}_{unique_id}.zip'
        output_path = os.path.join('static', output_filename)
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(extract_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, extract_path)
                    zipf.write(file_path, arcname)
        shutil.rmtree(extract_path)
        return {'success': True, 'message': f'Successfully extracted {file_count} files', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'statistics': {'extracted_files': file_count, 'file_list': extracted_files[:10], 'total_files': len(extracted_files)}}
    except zipfile.BadZipFile:
        return {'error': 'Invalid ZIP file'}
    except Exception as e:
        if os.path.exists(extract_path):
            shutil.rmtree(extract_path)
        raise e