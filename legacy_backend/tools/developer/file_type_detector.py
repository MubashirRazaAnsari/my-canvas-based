import os
import uuid
from datetime import datetime
import mimetypes
import magic

def run_tool(request):
    """Detect MIME type and extension of uploaded files"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'detection': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        file_content = file.read()
        file.seek(0)
        original_filename = file.filename
        file_size = len(file_content)
        try:
            mime_type = magic.from_buffer(file_content, mime=True)
            file_type_description = magic.from_buffer(file_content)
        except:
            mime_type, _ = mimetypes.guess_type(original_filename)
            file_type_description = 'Unknown file type'
        _, file_extension = os.path.splitext(original_filename)
        file_extension = file_extension.lower()
        file_category = categorize_file_type(mime_type, file_extension)
        file_info = get_file_info(file_content, mime_type)
        return {'success': True, 'message': f'File type detected successfully', 'file_info': {'filename': original_filename, 'size_bytes': file_size, 'size_formatted': format_file_size(file_size), 'extension': file_extension, 'mime_type': mime_type or 'Unknown', 'description': file_type_description, 'category': file_category, 'is_text': is_text_file(mime_type, file_content), 'is_image': is_image_file(mime_type), 'is_video': is_video_file(mime_type), 'is_audio': is_audio_file(mime_type), 'is_document': is_document_file(mime_type), 'is_archive': is_archive_file(mime_type), 'is_executable': is_executable_file(mime_type, file_extension)}, 'additional_info': file_info, 'statistics': {'file_size_bytes': file_size, 'file_size_formatted': format_file_size(file_size), 'detection_method': 'python-magic' if mime_type else 'mimetypes-fallback'}}
    except Exception as e:
        return {'error': f'File type detection failed: {str(e)}'}

def categorize_file_type(mime_type, extension):
    """Categorize file into broad categories"""
    if not mime_type:
        return 'Unknown'
    mime_lower = mime_type.lower()
    if mime_lower.startswith('image/'):
        return 'Image'
    elif mime_lower.startswith('video/'):
        return 'Video'
    elif mime_lower.startswith('audio/'):
        return 'Audio'
    elif mime_lower.startswith('text/'):
        return 'Text'
    elif mime_lower in ['application/pdf']:
        return 'Document'
    elif mime_lower in ['application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
        return 'Document'
    elif mime_lower in ['application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet']:
        return 'Spreadsheet'
    elif mime_lower in ['application/vnd.ms-powerpoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation']:
        return 'Presentation'
    elif mime_lower.startswith('application/zip') or extension in ['.zip', '.rar', '.7z', '.tar', '.gz']:
        return 'Archive'
    elif mime_lower.startswith('application/') and 'executable' in mime_lower:
        return 'Executable'
    else:
        return 'Other'

def is_text_file(mime_type, content):
    """Check if file is a text file"""
    if mime_type and mime_type.startswith('text/'):
        return True
    try:
        text_content = content.decode('utf-8')
        return all((ord(c) < 128 or c.isspace() for c in text_content[:1000]))
    except:
        return False

def is_image_file(mime_type):
    """Check if file is an image"""
    return mime_type and mime_type.startswith('image/')

def is_video_file(mime_type):
    """Check if file is a video"""
    return mime_type and mime_type.startswith('video/')

def is_audio_file(mime_type):
    """Check if file is audio"""
    return mime_type and mime_type.startswith('audio/')

def is_document_file(mime_type):
    """Check if file is a document"""
    if not mime_type:
        return False
    document_types = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-powerpoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation', 'text/plain', 'text/rtf']
    return mime_type in document_types

def is_archive_file(mime_type):
    """Check if file is an archive"""
    if not mime_type:
        return False
    archive_types = ['application/zip', 'application/x-rar-compressed', 'application/x-7z-compressed', 'application/x-tar', 'application/gzip']
    return mime_type in archive_types

def is_executable_file(mime_type, extension):
    """Check if file is executable"""
    if not mime_type:
        return False
    executable_extensions = ['.exe', '.msi', '.app', '.dmg', '.deb', '.rpm', '.bin']
    return mime_type and 'executable' in mime_type or extension in executable_extensions

def get_file_info(content, mime_type):
    """Get additional file information based on type"""
    info = {}
    if mime_type and mime_type.startswith('image/'):
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(content))
            info.update({'image_width': img.width, 'image_height': img.height, 'image_mode': img.mode, 'image_format': img.format})
        except:
            pass
    return info

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return '0 B'
    size_names = ['B', 'KB', 'MB', 'GB', 'TB']
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    return f'{size_bytes:.1f} {size_names[i]}'