import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import pandas as pd
import numpy as np

def run_tool(request):
    """Data merger - Merge multiple datasets"""
    try:
        files = request.files.getlist('files')
        merge_type = request.form.get('merge_type', 'inner')
        merge_keys = request.form.get('merge_keys', '')
        data_type = request.form.get('data_type', 'csv')
        if len(files) < 2:
            return {'error': 'At least 2 files are required for merging', 'preview_data': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'total_rows': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'execution_time': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'stats': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'warnings': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'merge_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        dataframes = []
        for i, file in enumerate(files):
            try:
                if data_type == 'csv':
                    df = pd.read_csv(file)
                elif data_type == 'excel':
                    df = pd.read_excel(file)
                elif data_type == 'json':
                    data = json.load(file)
                    df = pd.DataFrame(data)
                else:
                    return {'error': 'Invalid data type'}
                df.name = f'dataset_{i + 1}'
                dataframes.append(df)
            except Exception as e:
                return {'error': f'Failed to read file {i + 1}: {str(e)}'}
        if merge_keys:
            key_columns = [key.strip() for key in merge_keys.split(',')]
        else:
            all_columns = set(dataframes[0].columns)
            for df in dataframes[1:]:
                all_columns = all_columns.intersection(set(df.columns))
            key_columns = list(all_columns)[:1]
        merged_result = merge_dataframes(dataframes, merge_type, key_columns)
        return {'success': True, 'message': f'Successfully merged {len(files)} datasets', 'merge_type': merge_type, 'merge_keys': key_columns, 'input_datasets': [{'name': df.name, 'rows': len(df), 'columns': len(df.columns), 'column_names': df.columns.tolist()} for df in dataframes], 'merged_dataset': {'rows': len(merged_result['merged_df']), 'columns': len(merged_result['merged_df'].columns), 'column_names': merged_result['merged_df'].columns.tolist()}, 'merge_summary': merged_result['summary'], 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Data merging failed: {str(e)}'}

def merge_dataframes(dataframes, merge_type, key_columns):
    """Merge multiple dataframes"""
    if len(dataframes) < 2:
        raise ValueError('Need at least 2 dataframes to merge')
    merged_df = dataframes[0].copy()
    summary = {'initial_rows': len(merged_df), 'merge_operations': []}
    for i, df in enumerate(dataframes[1:], 1):
        initial_rows = len(merged_df)
        try:
            if key_columns:
                merged_df = pd.merge(merged_df, df, on=key_columns, how=merge_type, suffixes=('', f'_df{i}'))
            else:
                merged_df = pd.concat([merged_df, df], ignore_index=True)
            final_rows = len(merged_df)
            summary['merge_operations'].append({'operation': f'Merge with dataset_{i + 1}', 'rows_before': initial_rows, 'rows_after': final_rows, 'rows_added': final_rows - initial_rows, 'merge_keys': key_columns})
        except Exception as e:
            summary['merge_operations'].append({'operation': f'Merge with dataset_{i + 1}', 'error': str(e), 'rows_before': initial_rows, 'rows_after': len(merged_df)})
    summary['final_rows'] = len(merged_df)
    summary['total_operations'] = len(summary['merge_operations'])
    return {'merged_df': merged_df, 'summary': summary}