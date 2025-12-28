import pandas as pd
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert CSV files to Excel format"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'conversion_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'preview_url': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        if not file.filename.lower().endswith('.csv'):
            return {'error': 'Please upload a CSV file'}
        delimiter = request.form.get('delimiter', ',')
        encoding = request.form.get('encoding', 'utf-8')
        sheet_name = request.form.get('sheet_name', 'Sheet1')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        output_filename = f'{original_name}_{timestamp}_{unique_id}.xlsx'
        output_path = os.path.join('static', output_filename)
        try:
            df = pd.read_csv(file, delimiter=delimiter, encoding=encoding)
        except Exception as e:
            return {'error': f'Failed to read CSV file: {str(e)}'}
        if df.empty:
            return {'error': 'CSV file is empty'}
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                workbook = writer.book
                worksheet = writer.sheets[sheet_name]
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
        except Exception as e:
            return {'error': f'Failed to create Excel file: {str(e)}'}
        original_size = file.seek(0, 2) or file.tell()
        file.seek(0)
        new_size = os.path.getsize(output_path)
        return {'success': True, 'message': 'CSV successfully converted to Excel', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'statistics': {'rows': len(df), 'columns': len(df.columns), 'column_names': list(df.columns), 'original_size': original_size, 'new_size': new_size, 'delimiter': delimiter, 'encoding': encoding, 'sheet_name': sheet_name}}
    except Exception as e:
        return {'error': f'CSV to Excel conversion failed: {str(e)}'}