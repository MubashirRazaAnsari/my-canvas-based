import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import pandas as pd
import numpy as np

def run_tool(request):
    """Statistical analyzer - Analyze data and generate statistical insights"""
    try:
        file_data = request.files.get('file')
        data_type = request.form.get('data_type', 'csv')
        analysis_type = request.form.get('analysis_type', 'descriptive')
        if not file_data:
            return {'error': 'Data file is required', 'execution_time': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'analysis': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if data_type == 'csv':
            try:
                df = pd.read_csv(file_data)
            except Exception as e:
                return {'error': f'Failed to read CSV file: {str(e)}'}
        elif data_type == 'excel':
            try:
                df = pd.read_excel(file_data)
            except Exception as e:
                return {'error': f'Failed to read Excel file: {str(e)}'}
        elif data_type == 'json':
            try:
                data = json.load(file_data)
                df = pd.DataFrame(data)
            except Exception as e:
                return {'error': f'Failed to read JSON file: {str(e)}'}
        else:
            return {'error': 'Invalid data type'}
        analysis_results = perform_statistical_analysis(df, analysis_type)
        return {'success': True, 'message': f'Statistical analysis completed ({analysis_type})', 'data_info': {'rows': len(df), 'columns': len(df.columns), 'column_names': df.columns.tolist(), 'data_types': df.dtypes.to_dict()}, 'analysis_results': analysis_results, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Statistical analysis failed: {str(e)}'}

def perform_statistical_analysis(df, analysis_type):
    """Perform statistical analysis on dataframe"""
    results = {}
    if analysis_type == 'descriptive':
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        results['descriptive_stats'] = {}
        if len(numeric_cols) > 0:
            desc_stats = df[numeric_cols].describe()
            results['descriptive_stats']['numeric'] = desc_stats.to_dict()
        if len(categorical_cols) > 0:
            cat_stats = {}
            for col in categorical_cols:
                cat_stats[col] = {'count': df[col].count(), 'unique': df[col].nunique(), 'top': df[col].mode().iloc[0] if not df[col].mode().empty else None, 'freq': df[col].value_counts().iloc[0] if not df[col].empty else 0}
            results['descriptive_stats']['categorical'] = cat_stats
        results['data_quality'] = {'missing_values': df.isnull().sum().to_dict(), 'duplicate_rows': df.duplicated().sum(), 'memory_usage': df.memory_usage(deep=True).sum()}
    elif analysis_type == 'correlation':
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) > 1:
            correlation_matrix = numeric_df.corr()
            results['correlation_matrix'] = correlation_matrix.to_dict()
            strong_correlations = []
            for i in range(len(correlation_matrix.columns)):
                for j in range(i + 1, len(correlation_matrix.columns)):
                    corr_value = correlation_matrix.iloc[i, j]
                    if abs(corr_value) > 0.7:
                        strong_correlations.append({'variable1': correlation_matrix.columns[i], 'variable2': correlation_matrix.columns[j], 'correlation': round(corr_value, 3)})
            results['strong_correlations'] = strong_correlations
        else:
            results['error'] = 'Need at least 2 numeric columns for correlation analysis'
    elif analysis_type == 'regression':
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) >= 2:
            target_col = numeric_df.columns[0]
            feature_cols = numeric_df.columns[1:]
            if len(feature_cols) > 0:
                feature_col = feature_cols[0]
                clean_df = numeric_df[[target_col, feature_col]].dropna()
                if len(clean_df) > 1:
                    x = clean_df[feature_col].values
                    y = clean_df[target_col].values
                    n = len(x)
                    sum_x = np.sum(x)
                    sum_y = np.sum(y)
                    sum_xy = np.sum(x * y)
                    sum_x2 = np.sum(x * x)
                    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
                    intercept = (sum_y - slope * sum_x) / n
                    y_pred = slope * x + intercept
                    ss_res = np.sum((y - y_pred) ** 2)
                    ss_tot = np.sum((y - np.mean(y)) ** 2)
                    r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else 0
                    results['regression_analysis'] = {'target_variable': target_col, 'feature_variable': feature_col, 'slope': round(slope, 4), 'intercept': round(intercept, 4), 'r_squared': round(r_squared, 4), 'sample_size': len(clean_df)}
                else:
                    results['error'] = 'Insufficient data for regression analysis'
            else:
                results['error'] = 'Need at least 2 numeric columns for regression analysis'
        else:
            results['error'] = 'Need at least 2 numeric columns for regression analysis'
    return results