import json
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Format and validate JSON data"""
    try:
        json_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            json_data = file.read().decode('utf-8')
        elif 'json_text' in request.form:
            json_data = request.form['json_text']
        else:
            return {'error': 'No JSON data provided', 'validation': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'formatted_json': formatted_json, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not json_data.strip():
            return {'error': 'Empty JSON data'}
        try:
            parsed_json = json.loads(json_data)
        except json.JSONDecodeError as e:
            return {'error': 'Invalid JSON format', 'details': str(e), 'line': getattr(e, 'lineno', 'Unknown'), 'column': getattr(e, 'colno', 'Unknown')}
        indent = request.form.get('indent', 2, type=int)
        sort_keys = request.form.get('sort_keys', 'false').lower() == 'true'
        formatted_json = json.dumps(parsed_json, indent=indent, sort_keys=sort_keys, ensure_ascii=False)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'formatted_json_{timestamp}_{unique_id}.json'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(formatted_json)

        def analyze_structure(obj, path=''):
            analysis = {'type': type(obj).__name__, 'size': len(obj) if hasattr(obj, '__len__') else 1, 'path': path}
            if isinstance(obj, dict):
                analysis['keys'] = list(obj.keys())
                analysis['nested'] = [analyze_structure(v, f'{path}.{k}' if path else k) for k, v in obj.items()]
            elif isinstance(obj, list):
                analysis['nested'] = [analyze_structure(item, f'{path}[{i}]') for i, item in enumerate(obj[:5])]
            return analysis
        structure_analysis = analyze_structure(parsed_json)
        return {'success': True, 'message': 'JSON formatted and validated successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'formatted_json': formatted_json, 'validation': {'valid': True, 'size': len(formatted_json), 'structure': structure_analysis}, 'options': {'indent': indent, 'sort_keys': sort_keys}}
    except Exception as e:
        return {'error': f'JSON processing failed: {str(e)}'}