import PyPDF2
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Extract or split specific pages from PDFs"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'extraction_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'file_size': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'zip_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'preview_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'files': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'zip_filename': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        pages_to_extract = request.form.get('pages', '1')
        extract_mode = request.form.get('extract_mode', 'specific')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        pdf_reader = PyPDF2.PdfReader(file)
        total_pages = len(pdf_reader.pages)
        if total_pages == 0:
            return {'error': 'PDF file is empty or corrupted'}
        pages_to_extract_list = parse_pages_input(pages_to_extract, total_pages, extract_mode)
        if not pages_to_extract_list:
            return {'error': 'No valid pages specified for extraction'}
        invalid_pages = [p for p in pages_to_extract_list if p < 1 or p > total_pages]
        if invalid_pages:
            return {'error': f'Invalid page numbers: {invalid_pages}. PDF has {total_pages} pages.'}
        pdf_writer = PyPDF2.PdfWriter()
        for page_num in pages_to_extract_list:
            page = pdf_reader.pages[page_num - 1]
            pdf_writer.add_page(page)
        if extract_mode == 'all':
            output_filename = f'{original_name}_all_pages_{timestamp}_{unique_id}.pdf'
        elif extract_mode == 'range':
            output_filename = f'{original_name}_pages_{pages_to_extract}_{timestamp}_{unique_id}.pdf'
        else:
            pages_str = '_'.join(map(str, pages_to_extract_list))
            output_filename = f'{original_name}_pages_{pages_str}_{timestamp}_{unique_id}.pdf'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'wb') as output_file:
            pdf_writer.write(output_file)
        original_size = file.seek(0, 2) or file.tell()
        file.seek(0)
        new_size = os.path.getsize(output_path)
        compression_ratio = (1 - new_size / original_size) * 100 if original_size > 0 else 0
        return {'success': True, 'message': f'Successfully extracted {len(pages_to_extract_list)} page(s) from PDF', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'extraction_details': {'original_pages': total_pages, 'extracted_pages': len(pages_to_extract_list), 'pages_extracted': pages_to_extract_list, 'extract_mode': extract_mode, 'pages_input': pages_to_extract}, 'statistics': {'original_size_bytes': original_size, 'new_size_bytes': new_size, 'size_reduction': round(compression_ratio, 2), 'pages_extracted': len(pages_to_extract_list), 'total_original_pages': total_pages}}
    except Exception as e:
        return {'error': f'PDF page extraction failed: {str(e)}'}

def parse_pages_input(pages_input, total_pages, extract_mode):
    """Parse pages input string into list of page numbers"""
    pages_list = []
    if extract_mode == 'all':
        return list(range(1, total_pages + 1))
    try:
        if ',' in pages_input:
            pages_list = [int(p.strip()) for p in pages_input.split(',')]
        elif '-' in pages_input:
            ranges = pages_input.split(',')
            for range_str in ranges:
                range_str = range_str.strip()
                if '-' in range_str:
                    start, end = map(int, range_str.split('-'))
                    pages_list.extend(range(start, end + 1))
                else:
                    pages_list.append(int(range_str))
        else:
            pages_list = [int(pages_input.strip())]
        pages_list = sorted(list(set(pages_list)))
        return pages_list
    except ValueError:
        return []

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