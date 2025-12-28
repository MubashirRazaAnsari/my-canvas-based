import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import pandas as pd
import numpy as np

def run_tool(request):
    """Data cleaner - Clean and preprocess datasets"""
    try:
        file_data = request.files.get('file')
        data_type = request.form.get('data_type', 'csv')
        cleaning_options = request.form.get('cleaning_options', '{}')
        if not file_data:
            return {'error': 'Data file is required', 'cleaning_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'warnings': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        try:
            options = json.loads(cleaning_options) if cleaning_options else {}
        except:
            options = {}
        if data_type == 'csv':
            df = pd.read_csv(file_data)
        elif data_type == 'excel':
            df = pd.read_excel(file_data)
        elif data_type == 'json':
            data = json.load(file_data)
            df = pd.DataFrame(data)
        else:
            return {'error': 'Invalid data type'}
        cleaning_results = clean_dataset(df, options)
        return {'success': True, 'message': 'Data cleaning completed successfully', 'original_data_info': {'rows': len(df), 'columns': len(df.columns), 'missing_values': df.isnull().sum().sum(), 'duplicate_rows': df.duplicated().sum()}, 'cleaned_data_info': {'rows': len(cleaning_results['cleaned_df']), 'columns': len(cleaning_results['cleaned_df'].columns), 'missing_values': cleaning_results['cleaned_df'].isnull().sum().sum(), 'duplicate_rows': cleaning_results['cleaned_df'].duplicated().sum()}, 'cleaning_operations': cleaning_results['operations'], 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Data cleaning failed: {str(e)}'}

def clean_dataset(df, options):
    """Clean dataset based on provided options"""
    cleaned_df = df.copy()
    operations = []
    if options.get('remove_duplicates', True):
        original_rows = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates()
        removed_duplicates = original_rows - len(cleaned_df)
        if removed_duplicates > 0:
            operations.append(f'Removed {removed_duplicates} duplicate rows')
    missing_strategy = options.get('missing_strategy', 'drop')
    if missing_strategy == 'drop':
        original_rows = len(cleaned_df)
        cleaned_df = cleaned_df.dropna()
        removed_rows = original_rows - len(cleaned_df)
        if removed_rows > 0:
            operations.append(f'Removed {removed_rows} rows with missing values')
    elif missing_strategy == 'fill':
        fill_method = options.get('fill_method', 'mean')
        for col in cleaned_df.select_dtypes(include=[np.number]).columns:
            if cleaned_df[col].isnull().sum() > 0:
                if fill_method == 'mean':
                    cleaned_df[col].fillna(cleaned_df[col].mean(), inplace=True)
                elif fill_method == 'median':
                    cleaned_df[col].fillna(cleaned_df[col].median(), inplace=True)
                elif fill_method == 'mode':
                    mode_value = cleaned_df[col].mode()
                    if not mode_value.empty:
                        cleaned_df[col].fillna(mode_value[0], inplace=True)
                operations.append(f'Filled missing values in {col} using {fill_method}')
    if options.get('remove_outliers', False):
        outlier_method = options.get('outlier_method', 'iqr')
        numeric_cols = cleaned_df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if outlier_method == 'iqr':
                Q1 = cleaned_df[col].quantile(0.25)
                Q3 = cleaned_df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                original_rows = len(cleaned_df)
                cleaned_df = cleaned_df[(cleaned_df[col] >= lower_bound) & (cleaned_df[col] <= upper_bound)]
                removed_outliers = original_rows - len(cleaned_df)
                if removed_outliers > 0:
                    operations.append(f'Removed {removed_outliers} outliers from {col}')
    if options.get('standardize_names', False):
        cleaned_df.columns = cleaned_df.columns.str.lower().str.replace(' ', '_').str.replace('[^a-zA-Z0-9_]', '')
        operations.append('Standardized column names')
    if options.get('convert_types', False):
        for col in cleaned_df.columns:
            if cleaned_df[col].dtype == 'object':
                try:
                    cleaned_df[col] = pd.to_numeric(cleaned_df[col], errors='ignore')
                    if cleaned_df[col].dtype != 'object':
                        operations.append(f'Converted {col} to numeric')
                except:
                    pass
    missing_threshold = options.get('missing_threshold', 0.5)
    if missing_threshold < 1.0:
        threshold_rows = len(cleaned_df) * missing_threshold
        cols_to_remove = []
        for col in cleaned_df.columns:
            if cleaned_df[col].isnull().sum() > threshold_rows:
                cols_to_remove.append(col)
        if cols_to_remove:
            cleaned_df = cleaned_df.drop(columns=cols_to_remove)
            operations.append(f"Removed columns with >{missing_threshold * 100}% missing values: {', '.join(cols_to_remove)}")
    return {'cleaned_df': cleaned_df, 'operations': operations}