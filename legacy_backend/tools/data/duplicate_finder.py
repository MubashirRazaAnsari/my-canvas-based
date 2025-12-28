import os
import hashlib
from datetime import datetime

def find_duplicates(file_paths):
    """Find duplicate files based on content hash"""
    file_hashes = {}
    duplicates = []
    processed_files = []
    for file_path in file_paths:
        try:
            if not os.path.exists(file_path) or not os.path.isfile(file_path):
                continue
            with open(file_path, 'rb') as f:
                content = f.read()
            if len(content) == 0:
                continue
            file_hash = hashlib.md5(content).hexdigest()
            file_info = {'path': file_path, 'filename': os.path.basename(file_path), 'size': len(content), 'hash': file_hash}
            if file_hash in file_hashes:
                duplicates.append({'file': file_path, 'filename': os.path.basename(file_path), 'duplicate_of': file_hashes[file_hash]['path'], 'duplicate_of_filename': file_hashes[file_hash]['filename'], 'size': len(content), 'hash': file_hash})
            else:
                file_hashes[file_hash] = file_info
            processed_files.append(file_info)
        except Exception as e:
            print(f'Error processing file {file_path}: {str(e)}')
            continue
    return {'total_files': len(file_paths), 'processed_files': len(processed_files), 'unique_files': len(file_hashes), 'duplicates_found': len(duplicates), 'duplicates': duplicates, 'file_hashes': file_hashes}

def run_tool(request):
    """Main function to run the duplicate finder tool"""
    try:
        files = request.files.getlist('files')
        if not files or not files[0].filename:
            return {'status': 'error', 'message': 'No files provided. Please upload files to check for duplicates.', 'duplicate_rows': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'cleaned_csv_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'cleaned_csv_filename': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'unique_files': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'total_rows': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'unique_rows': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'duplicates': duplicates, 'duplicates_csv_filename': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'report_filename': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'report_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'duplicates_csv_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'duplicates_found': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'duplicate_groups': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'total_files': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        temp_files = []
        file_info = []
        for i, file in enumerate(files):
            if file.filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                filename = f'temp_{timestamp}_{i}_{file.filename}'
                file_path = os.path.join('uploads', filename)
                try:
                    file.save(file_path)
                    temp_files.append(file_path)
                    file_size = os.path.getsize(file_path)
                    file_info.append({'original_name': file.filename, 'temp_path': file_path, 'size': file_size})
                except Exception as e:
                    print(f'Error saving file {file.filename}: {str(e)}')
                    continue
        if not temp_files:
            return {'status': 'error', 'message': 'No files could be processed. Please check your file uploads.'}
        result = find_duplicates(temp_files)
        result['upload_info'] = file_info
        result['timestamp'] = datetime.now().isoformat()
        for file_path in temp_files:
            try:
                os.remove(file_path)
            except Exception as e:
                print(f'Error cleaning up file {file_path}: {str(e)}')
        return {'status': 'success', 'result': result}
    except Exception as e:
        return {'status': 'error', 'message': f'Duplicate finder failed: {str(e)}'}