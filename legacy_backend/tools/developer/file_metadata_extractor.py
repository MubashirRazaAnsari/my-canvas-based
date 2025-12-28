import os
import uuid
from datetime import datetime
import json
import hashlib
import mimetypes
try:
    import magic
    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False
    print('Warning: python-magic not available. MIME type detection will be limited.')
from PIL import Image
from PIL.ExifTags import TAGS
import PyPDF2
import pandas as pd
import numpy as np

def run_tool(request):
    """Extract metadata from various file types"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'metadata': metadata}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'metadata_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        filename = file.filename
        file_extension = os.path.splitext(filename)[1].lower()
        if MAGIC_AVAILABLE:
            try:
                mime_type = magic.from_buffer(file.read(1024), mime=True)
                file.seek(0)
            except:
                mime_type = 'Unknown'
        else:
            mime_types = {'.pdf': 'application/pdf', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.gif': 'image/gif', '.bmp': 'image/bmp', '.tiff': 'image/tiff', '.webp': 'image/webp', '.csv': 'text/csv', '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', '.xls': 'application/vnd.ms-excel', '.txt': 'text/plain', '.md': 'text/markdown', '.py': 'text/x-python', '.js': 'application/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.xml': 'application/xml'}
            mime_type = mime_types.get(file_extension, 'application/octet-stream')
        metadata = {'basic_info': {'filename': filename, 'file_size': file_size, 'file_size_mb': round(file_size / (1024 * 1024), 2), 'file_extension': file_extension, 'mime_type': mime_type, 'upload_time': datetime.now().isoformat()}}
        if file_extension in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']:
            try:
                with Image.open(file) as img:
                    metadata['image_info'] = {'format': img.format, 'mode': img.mode, 'size': img.size, 'width': img.width, 'height': img.height, 'aspect_ratio': round(img.width / img.height, 2), 'total_pixels': img.width * img.height, 'has_transparency': img.mode in ('RGBA', 'LA', 'P'), 'color_channels': len(img.getbands()), 'bands': img.getbands()}
                    exif_data = {}
                    if hasattr(img, '_getexif') and img._getexif():
                        for tag_id, value in img._getexif().items():
                            tag = TAGS.get(tag_id, tag_id)
                            exif_data[tag] = str(value)
                    if hasattr(img, 'getexif'):
                        exif = img.getexif()
                        if exif:
                            for tag_id, value in exif.items():
                                tag = TAGS.get(tag_id, tag_id)
                                exif_data[tag] = str(value)
                    gps_data = {}
                    if 'GPS' in exif_data:
                        gps_info = exif_data['GPS']
                        gps_data['gps_info'] = gps_info
                    camera_info = {}
                    camera_fields = ['Make', 'Model', 'Software', 'DateTime', 'DateTimeOriginal', 'DateTimeDigitized']
                    for field in camera_fields:
                        if field in exif_data:
                            camera_info[field] = exif_data[field]
                    settings_info = {}
                    settings_fields = ['FNumber', 'ExposureTime', 'ISO', 'FocalLength', 'Flash', 'WhiteBalance']
                    for field in settings_fields:
                        if field in exif_data:
                            settings_info[field] = exif_data[field]
                    metadata['exif_data'] = exif_data
                    metadata['camera_info'] = camera_info
                    metadata['image_settings'] = settings_info
                    metadata['gps_data'] = gps_data
                    try:
                        if img.mode != 'RGB':
                            rgb_img = img.convert('RGB')
                        else:
                            rgb_img = img
                        colors = rgb_img.getcolors(maxcolors=256 * 256 * 256)
                        if colors:
                            colors.sort(key=lambda x: x[0], reverse=True)
                            dominant_colors = []
                            for count, color in colors[:5]:
                                dominant_colors.append({'color': color, 'hex': f'#{color[0]:02x}{color[1]:02x}{color[2]:02x}', 'count': count, 'percentage': round(count / (img.width * img.height) * 100, 2)})
                            metadata['dominant_colors'] = dominant_colors
                    except Exception as e:
                        metadata['color_analysis_error'] = str(e)
            except Exception as e:
                metadata['image_error'] = str(e)
        elif file_extension == '.pdf':
            try:
                pdf_reader = PyPDF2.PdfReader(file)
                pdf_info = {'pages': len(pdf_reader.pages), 'encrypted': pdf_reader.is_encrypted, 'title': pdf_reader.metadata.get('/Title', '') if pdf_reader.metadata else '', 'author': pdf_reader.metadata.get('/Author', '') if pdf_reader.metadata else '', 'creator': pdf_reader.metadata.get('/Creator', '') if pdf_reader.metadata else '', 'producer': pdf_reader.metadata.get('/Producer', '') if pdf_reader.metadata else '', 'creation_date': str(pdf_reader.metadata.get('/CreationDate', '')) if pdf_reader.metadata else '', 'modification_date': str(pdf_reader.metadata.get('/ModDate', '')) if pdf_reader.metadata else '', 'subject': pdf_reader.metadata.get('/Subject', '') if pdf_reader.metadata else '', 'keywords': pdf_reader.metadata.get('/Keywords', '') if pdf_reader.metadata else '', 'pdf_version': pdf_reader.pdf_header}
                page_info = []
                total_text_length = 0
                for i, page in enumerate(pdf_reader.pages[:5]):
                    try:
                        text = page.extract_text()
                        page_data = {'page_number': i + 1, 'text_length': len(text), 'has_text': len(text.strip()) > 0, 'text_preview': text[:200] + '...' if len(text) > 200 else text}
                        page_info.append(page_data)
                        total_text_length += len(text)
                    except Exception as e:
                        page_info.append({'page_number': i + 1, 'error': str(e)})
                structure_info = {'total_text_length': total_text_length, 'average_text_per_page': round(total_text_length / len(pdf_reader.pages), 2) if pdf_reader.pages else 0, 'has_images': False, 'has_forms': False, 'has_annotations': False}
                try:
                    for page in pdf_reader.pages[:3]:
                        if '/XObject' in page.get('/Resources', {}):
                            structure_info['has_images'] = True
                        if '/AcroForm' in page:
                            structure_info['has_forms'] = True
                        if '/Annots' in page:
                            structure_info['has_annotations'] = True
                except:
                    pass
                metadata['pdf_info'] = pdf_info
                metadata['page_analysis'] = page_info
                metadata['document_structure'] = structure_info
            except Exception as e:
                metadata['pdf_error'] = str(e)
        elif file_extension in ['.csv', '.xlsx', '.xls']:
            try:
                if file_extension == '.csv':
                    df = pd.read_csv(file)
                else:
                    df = pd.read_excel(file)
                spreadsheet_info = {'rows': len(df), 'columns': len(df.columns), 'column_names': list(df.columns), 'data_types': {col: str(df[col].dtype) for col in df.columns}, 'has_nulls': df.isnull().sum().to_dict(), 'memory_usage': df.memory_usage(deep=True).sum(), 'total_cells': len(df) * len(df.columns)}
                quality_info = {'duplicate_rows': df.duplicated().sum(), 'empty_rows': df.isnull().all(axis=1).sum(), 'completely_empty_rows': (df == '').all(axis=1).sum(), 'columns_with_all_nulls': df.isnull().all().sum()}
                numeric_columns = df.select_dtypes(include=[np.number]).columns
                statistics = {}
                for col in numeric_columns:
                    try:
                        stats = df[col].describe()
                        statistics[col] = {'count': int(stats['count']), 'mean': round(stats['mean'], 2), 'std': round(stats['std'], 2), 'min': round(stats['min'], 2), 'max': round(stats['max'], 2), 'median': round(df[col].median(), 2), 'unique_values': df[col].nunique()}
                    except Exception as e:
                        statistics[col] = {'error': str(e)}
                text_columns = df.select_dtypes(include=['object']).columns
                text_analysis = {}
                for col in text_columns:
                    try:
                        text_analysis[col] = {'unique_values': df[col].nunique(), 'most_common': df[col].value_counts().head(5).to_dict(), 'average_length': round(df[col].astype(str).str.len().mean(), 2), 'max_length': df[col].astype(str).str.len().max(), 'min_length': df[col].astype(str).str.len().min()}
                    except Exception as e:
                        text_analysis[col] = {'error': str(e)}
                sample_data = df.head(5).to_dict('records')
                metadata['spreadsheet_info'] = spreadsheet_info
                metadata['data_quality'] = quality_info
                metadata['numeric_statistics'] = statistics
                metadata['text_analysis'] = text_analysis
                metadata['sample_data'] = sample_data
            except Exception as e:
                metadata['spreadsheet_error'] = str(e)
        elif file_extension in ['.txt', '.md', '.py', '.js', '.html', '.css', '.json', '.xml']:
            try:
                content = file.read().decode('utf-8')
                lines = content.split('\n')
                words = content.split()
                text_info = {'lines': len(lines), 'words': len(words), 'characters': len(content), 'characters_no_spaces': len(content.replace(' ', '')), 'characters_no_spaces_no_newlines': len(content.replace(' ', '').replace('\n', '')), 'encoding': 'utf-8', 'average_words_per_line': round(len(words) / len(lines), 2) if lines else 0, 'average_chars_per_line': round(len(content) / len(lines), 2) if lines else 0}
                language_info = {'unique_words': len(set((word.lower() for word in words))), 'longest_word': max(words, key=len) if words else '', 'shortest_word': min(words, key=len) if words else '', 'average_word_length': round(sum((len(word) for word in words)) / len(words), 2) if words else 0}
                special_chars = {'digits': sum((1 for c in content if c.isdigit())), 'uppercase': sum((1 for c in content if c.isupper())), 'lowercase': sum((1 for c in content if c.islower())), 'punctuation': sum((1 for c in content if c in '.,!?;:()[]{}')), 'whitespace': sum((1 for c in content if c.isspace())), 'tabs': content.count('\t'), 'newlines': content.count('\n')}
                file_specific = {}
                if file_extension == '.json':
                    try:
                        json_data = json.loads(content)
                        file_specific = {'json_valid': True, 'json_type': type(json_data).__name__, 'json_keys': list(json_data.keys()) if isinstance(json_data, dict) else 'Not a dictionary'}
                    except:
                        file_specific = {'json_valid': False}
                elif file_extension == '.py':
                    file_specific = {'imports': [line.strip() for line in lines if line.strip().startswith('import ') or line.strip().startswith('from ')], 'functions': [line.strip() for line in lines if line.strip().startswith('def ')], 'classes': [line.strip() for line in lines if line.strip().startswith('class ')], 'comments': [line.strip() for line in lines if line.strip().startswith('#')]}
                elif file_extension in ['.html', '.xml']:
                    file_specific = {'tags': len([line for line in lines if '<' in line and '>' in line]), 'has_doctype': any(('<!DOCTYPE' in line for line in lines)), 'has_html_tag': any(('<html' in line.lower() for line in lines))}
                preview_lines = lines[:10]
                metadata['text_info'] = text_info
                metadata['language_analysis'] = language_info
                metadata['special_characters'] = special_chars
                metadata['file_specific_analysis'] = file_specific
                metadata['preview'] = preview_lines
            except Exception as e:
                metadata['text_error'] = str(e)
        try:
            file.seek(0)
            file_content = file.read()
            hash_info = {'md5': hashlib.md5(file_content).hexdigest(), 'sha1': hashlib.sha1(file_content).hexdigest(), 'sha256': hashlib.sha256(file_content).hexdigest(), 'sha512': hashlib.sha512(file_content).hexdigest()[:32] + '...'}
            metadata['file_hashes'] = hash_info
        except Exception as e:
            metadata['hash_error'] = str(e)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'📄 DETAILED FILE METADATA EXTRACTION RESULTS\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write('=' * 60 + '\n\n')
            f.write('📋 BASIC FILE INFORMATION:\n')
            f.write('-' * 30 + '\n')
            for key, value in metadata['basic_info'].items():
                f.write(f"  {key.replace('_', ' ').title()}: {value}\n")
            f.write('\n' + '=' * 60 + '\n')
            section_titles = {'image_info': '🖼️ IMAGE INFORMATION', 'exif_data': '📸 EXIF DATA', 'camera_info': '📷 CAMERA INFORMATION', 'image_settings': '⚙️ IMAGE SETTINGS', 'gps_data': '📍 GPS DATA', 'dominant_colors': '🎨 DOMINANT COLORS', 'pdf_info': '📄 PDF INFORMATION', 'page_analysis': '📖 PAGE ANALYSIS', 'document_structure': '🏗️ DOCUMENT STRUCTURE', 'spreadsheet_info': '📊 SPREADSHEET INFORMATION', 'data_quality': '✅ DATA QUALITY ANALYSIS', 'numeric_statistics': '📈 NUMERIC STATISTICS', 'text_analysis': '📝 TEXT ANALYSIS', 'text_info': '📄 TEXT FILE INFORMATION', 'language_analysis': '🔤 LANGUAGE ANALYSIS', 'special_characters': '🔣 SPECIAL CHARACTERS', 'file_specific_analysis': '🔍 FILE-SPECIFIC ANALYSIS', 'file_hashes': '🔐 FILE HASHES', 'sample_data': '📋 SAMPLE DATA', 'preview': '👀 FILE PREVIEW'}
            for section, data in metadata.items():
                if section != 'basic_info':
                    title = section_titles.get(section, f"{section.replace('_', ' ').upper()}")
                    f.write(f'\n{title}:\n')
                    f.write('-' * len(title) + '\n')
                    if isinstance(data, dict):
                        for key, value in data.items():
                            if isinstance(value, (list, dict)) and len(str(value)) > 100:
                                f.write(f"  {key.replace('_', ' ').title()}: [Complex data - see JSON output]\n")
                            else:
                                f.write(f"  {key.replace('_', ' ').title()}: {value}\n")
                    elif isinstance(data, list):
                        for i, item in enumerate(data[:10]):
                            f.write(f'  [{i + 1}] {item}\n')
                        if len(data) > 10:
                            f.write(f'  ... and {len(data) - 10} more items\n')
                    else:
                        f.write(f'  {data}\n')
        return {'success': True, 'message': 'Metadata extracted successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'metadata': metadata}
    except Exception as e:
        return {'error': f'Metadata extraction failed: {str(e)}'}