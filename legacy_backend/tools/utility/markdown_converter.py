import os
import markdown
from datetime import datetime

def convert_markdown_to_html(markdown_content):
    """Convert markdown content to HTML"""
    try:
        html_content = markdown.markdown(markdown_content, extensions=['extra', 'codehilite', 'toc'])
        return html_content
    except Exception as e:
        raise Exception(f'Markdown conversion failed: {str(e)}')

def run_tool(request):
    """Main function to run the markdown converter tool"""
    try:
        markdown_content = request.form.get('markdown_content', '')
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            if file.filename.lower().endswith('.md'):
                markdown_content = file.read().decode('utf-8')
        if not markdown_content.strip():
            return {'status': 'error', 'message': 'No markdown content provided. Please paste markdown text or upload a .md file.', 'converted_length': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'original_length': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'html_content': html_content}
        html_content = convert_markdown_to_html(markdown_content)
        output_filename = f"converted_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        return {'status': 'success', 'result': {'html_content': html_content, 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'original_length': len(markdown_content), 'converted_length': len(html_content), 'timestamp': datetime.now().isoformat()}}
    except Exception as e:
        return {'status': 'error', 'message': f'Markdown conversion failed: {str(e)}'}