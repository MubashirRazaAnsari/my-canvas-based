import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import uuid
from datetime import datetime
import json

def run_tool(request):
    """Create charts and graphs from data"""
    try:
        data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            if file.filename.lower().endswith('.csv'):
                data = pd.read_csv(file)
            elif file.filename.lower().endswith(('.xlsx', '.xls')):
                data = pd.read_excel(file)
            else:
                return {'error': 'Please upload CSV or Excel files', 'chart_type': chart_type, 'chart_config': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'data_points': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'chart_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        elif 'json_data' in request.form:
            try:
                json_data = json.loads(request.form['json_data'])
                data = pd.DataFrame(json_data)
            except:
                return {'error': 'Invalid JSON data'}
        else:
            return {'error': 'No data provided'}
        if data.empty:
            return {'error': 'Data is empty'}
        chart_type = request.form.get('chart_type', 'line')
        x_column = request.form.get('x_column', '')
        y_column = request.form.get('y_column', '')
        title = request.form.get('title', 'Data Visualization')
        if not x_column or x_column not in data.columns:
            x_column = data.columns[0] if len(data.columns) > 0 else None
        if not y_column or y_column not in data.columns:
            y_column = data.columns[1] if len(data.columns) > 1 else None
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'chart_{timestamp}_{unique_id}.png'
        output_path = os.path.join('static', output_filename)
        os.makedirs('static', exist_ok=True)
        import matplotlib
        matplotlib.use('Agg')
        plt.style.use('default')
        fig, ax = plt.subplots(figsize=(12, 8))
        try:
            if chart_type == 'line':
                if y_column:
                    ax.plot(data[x_column], data[y_column], marker='o', linewidth=2, markersize=6)
                else:
                    ax.plot(data[x_column], linewidth=2)
                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column or 'Value')
            elif chart_type == 'bar':
                if y_column:
                    ax.bar(data[x_column], data[y_column], alpha=0.7)
                else:
                    ax.bar(range(len(data)), data[x_column], alpha=0.7)
                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column or 'Value')
            elif chart_type == 'scatter':
                if y_column:
                    ax.scatter(data[x_column], data[y_column], alpha=0.7, s=50)
                else:
                    return {'error': 'Scatter plot requires both X and Y columns'}
                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column)
            elif chart_type == 'histogram':
                ax.hist(data[x_column], bins=20, alpha=0.7, edgecolor='black')
                ax.set_xlabel(x_column)
                ax.set_ylabel('Frequency')
            elif chart_type == 'pie':
                if y_column:
                    ax.pie(data[y_column], labels=data[x_column], autopct='%1.1f%%', startangle=90)
                else:
                    return {'error': 'Pie chart requires both X and Y columns'}
            else:
                return {'error': f'Unsupported chart type: {chart_type}'}
            ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
            ax.grid(True, alpha=0.3)
            if chart_type in ['bar', 'line']:
                plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
        except Exception as e:
            plt.close()
            return {'error': f'Failed to create chart: {str(e)}'}
        stats = {'rows': len(data), 'columns': len(data.columns), 'column_names': list(data.columns), 'data_types': {col: str(data[col].dtype) for col in data.columns}}
        numeric_columns = data.select_dtypes(include=['number']).columns
        if len(numeric_columns) > 0:
            stats['numeric_stats'] = data[numeric_columns].describe().to_dict()
        return {'success': True, 'message': f'Chart created successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'chart_info': {'type': chart_type, 'title': title, 'x_column': x_column, 'y_column': y_column, 'data_points': len(data)}, 'statistics': stats}
    except Exception as e:
        return {'error': f'Data visualization failed: {str(e)}'}