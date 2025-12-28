import pandas as pd
import json
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert CSV data to JSON format"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'conversion_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'converted_data': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'json_data': json_data}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        if not file.filename.lower().endswith('.csv'):
            return {'error': 'Please upload a CSV file'}
        delimiter = request.form.get('delimiter', ',')
        encoding = request.form.get('encoding', 'utf-8')
        json_format = request.form.get('json_format', 'records')
        orient = request.form.get('orient', 'records')
        try:
            df = pd.read_csv(file, delimiter=delimiter, encoding=encoding)
        except Exception as e:
            return {'error': f'Failed to read CSV file: {str(e)}'}
        if df.empty:
            return {'error': 'CSV file is empty'}
        try:
            if json_format == 'records':
                json_data = df.to_json(orient='records', indent=2)
            elif json_format == 'values':
                json_data = df.to_json(orient='values', indent=2)
            elif json_format == 'index':
                json_data = df.to_json(orient='index', indent=2)
            elif json_format == 'table':
                json_data = df.to_json(orient='table', indent=2)
            else:
                json_data = df.to_json(orient=orient, indent=2)
        except Exception as e:
            return {'error': f'Failed to convert to JSON: {str(e)}'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'converted_{timestamp}_{unique_id}.json'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(json_data)
        original_size = file.seek(0, 2) or file.tell()
        file.seek(0)
        new_size = os.path.getsize(output_path)
        return {'success': True, 'message': 'CSV successfully converted to JSON', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'json_data': json_data, 'statistics': {'rows': len(df), 'columns': len(df.columns), 'column_names': list(df.columns), 'original_size': original_size, 'new_size': new_size, 'delimiter': delimiter, 'encoding': encoding, 'json_format': json_format}}
    except Exception as e:
        return {'error': f'CSV to JSON conversion failed: {str(e)}'}