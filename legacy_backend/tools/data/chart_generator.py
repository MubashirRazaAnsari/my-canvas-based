import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import pandas as pd
import numpy as np

def run_tool(request):
    """Chart generator - Generate various types of charts and visualizations"""
    try:
        file_data = request.files.get('file')
        data_type = request.form.get('data_type', 'csv')
        chart_type = request.form.get('chart_type', 'bar')
        x_column = request.form.get('x_column', '')
        y_column = request.form.get('y_column', '')
        title = request.form.get('title', 'Chart')
        if not file_data:
            return {'error': 'Data file is required', 'chart_config': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'chart_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if data_type == 'csv':
            df = pd.read_csv(file_data)
        elif data_type == 'excel':
            df = pd.read_excel(file_data)
        elif data_type == 'json':
            data = json.load(file_data)
            df = pd.DataFrame(data)
        else:
            return {'error': 'Invalid data type'}
        chart_data = generate_chart(df, chart_type, x_column, y_column, title)
        return {'success': True, 'message': f'{chart_type.title()} chart generated successfully', 'chart_type': chart_type, 'chart_data': chart_data, 'data_info': {'rows': len(df), 'columns': len(df.columns), 'column_names': df.columns.tolist()}, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Chart generation failed: {str(e)}'}

def generate_chart(df, chart_type, x_column, y_column, title):
    """Generate chart data based on type"""
    chart_data = {'title': title, 'type': chart_type, 'data': [], 'labels': [], 'colors': generate_colors(10)}
    if chart_type == 'bar':
        if x_column and y_column and (x_column in df.columns) and (y_column in df.columns):
            chart_data['labels'] = df[x_column].tolist()
            chart_data['data'] = df[y_column].tolist()
        elif len(df.columns) >= 2:
            chart_data['labels'] = df.iloc[:, 0].tolist()
            chart_data['data'] = df.iloc[:, 1].tolist()
        else:
            chart_data['labels'] = df.index.tolist()
            chart_data['data'] = df.iloc[:, 0].tolist()
    elif chart_type == 'line':
        if x_column and y_column and (x_column in df.columns) and (y_column in df.columns):
            chart_data['labels'] = df[x_column].tolist()
            chart_data['data'] = df[y_column].tolist()
        elif len(df.columns) >= 2:
            chart_data['labels'] = df.iloc[:, 0].tolist()
            chart_data['data'] = df.iloc[:, 1].tolist()
        else:
            chart_data['labels'] = df.index.tolist()
            chart_data['data'] = df.iloc[:, 0].tolist()
    elif chart_type == 'pie':
        if y_column and y_column in df.columns:
            chart_data['labels'] = df[y_column].tolist()
            chart_data['data'] = [1] * len(df)
        else:
            chart_data['labels'] = df.iloc[:, 0].tolist()
            chart_data['data'] = [1] * len(df)
    elif chart_type == 'scatter':
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) >= 2:
            chart_data['labels'] = df[numeric_cols[0]].tolist()
            chart_data['data'] = df[numeric_cols[1]].tolist()
        else:
            chart_data['labels'] = df.index.tolist()
            chart_data['data'] = [random.randint(1, 100) for _ in range(len(df))]
    elif chart_type == 'histogram':
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            col = numeric_cols[0]
            hist_data = df[col].dropna()
            bins = np.histogram(hist_data, bins=10)
            chart_data['labels'] = [f'{bins[1][i]:.1f}-{bins[1][i + 1]:.1f}' for i in range(len(bins[0]))]
            chart_data['data'] = bins[0].tolist()
        else:
            chart_data['labels'] = ['Bin 1', 'Bin 2', 'Bin 3', 'Bin 4', 'Bin 5']
            chart_data['data'] = [random.randint(1, 20) for _ in range(5)]
    chart_data['config'] = {'responsive': True, 'maintainAspectRatio': False, 'plugins': {'legend': {'display': True, 'position': 'top'}}}
    return chart_data

def generate_colors(count):
    """Generate random colors for charts"""
    colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384']
    return colors[:count]