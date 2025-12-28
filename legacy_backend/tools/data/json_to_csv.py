import pandas as pd
import json
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert JSON data to CSV format"""
    try:
        json_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            if not file.filename.lower().endswith('.json'):
                return {'error': 'Please upload a JSON file', 'conversion_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'converted_data': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'csv_data': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
            json_data = file.read().decode('utf-8')
        elif 'json_text' in request.form:
            json_data = request.form['json_text']
        else:
            return {'error': 'No JSON data provided'}
        if not json_data.strip():
            return {'error': 'Empty JSON data'}
        try:
            data = json.loads(json_data)
        except json.JSONDecodeError as e:
            return {'error': f'Invalid JSON format: {str(e)}'}
        delimiter = request.form.get('delimiter', ',')
        encoding = request.form.get('encoding', 'utf-8')
        flatten_nested = request.form.get('flatten_nested', 'false').lower() == 'true'
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            if flatten_nested:
                df = pd.json_normalize(data)
            else:
                df = pd.DataFrame([data])
        else:
            return {'error': 'JSON must be an object or array'}
        if df.empty:
            return {'error': 'No data to convert'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'converted_{timestamp}_{unique_id}.csv'
        output_path = os.path.join('static', output_filename)
        df.to_csv(output_path, index=False, sep=delimiter, encoding=encoding)
        original_size = len(json_data)
        new_size = os.path.getsize(output_path)
        return {'success': True, 'message': 'JSON successfully converted to CSV', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'statistics': {'rows': len(df), 'columns': len(df.columns), 'column_names': list(df.columns), 'original_size': original_size, 'new_size': new_size, 'delimiter': delimiter, 'encoding': encoding, 'flatten_nested': flatten_nested}}
    except Exception as e:
        return {'error': f'JSON to CSV conversion failed: {str(e)}'}