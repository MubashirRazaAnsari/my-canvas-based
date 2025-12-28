import PyPDF2
import os
import uuid
from datetime import datetime
from io import BytesIO

def run_tool(request):
    """Merge multiple PDF files into one"""
    try:
        pdf_files = []
        
        # Check for multiple files under 'file' key (standard HTML5 multiple upload)
        if 'file' in request.files:
            pdf_files.extend(request.files.getlist('file'))
            
        # Also check for individual indexed keys (legacy support)
        for i in range(1, 6):
            file_key = f'file{i}'
            if file_key in request.files:
                file = request.files[file_key]
                if file.filename and file.filename.lower().endswith('.pdf'):
                    pdf_files.append(file)
                    
        # Filter out empty filenames just in case
        pdf_files = [f for f in pdf_files if f.filename]
        
        if not pdf_files:
            # Use specific placeholders if needed, or better yet, proper empty values
            return {
                'error': 'No PDF files provided', 
                'file_size': 0, 
                'preview_url': None, 
                'processing_time': 0, 
                'merge_info': {}
            }
            
        if len(pdf_files) < 2:
            return {'error': 'At least 2 PDF files are required for merging'}
            
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        first_file_name = os.path.splitext(pdf_files[0].filename)[0]
        output_filename = f'{first_file_name}_merged_{timestamp}_{unique_id}.pdf'
        output_path = os.path.join('static', output_filename)
        
        merger = PyPDF2.PdfMerger()
        
        start_time = datetime.now()
        
        try:
            for i, pdf_file in enumerate(pdf_files):
                pdf_file.seek(0)
                merger.append(pdf_file)
            
            with open(output_path, 'wb') as output_file:
                merger.write(output_file)
            merger.close()
        except Exception as e:
            merger.close()
            return {'error': f'Failed to merge PDFs: {str(e)}'}
            
        processing_time = (datetime.now() - start_time).total_seconds()
        
        total_pages = 0
        file_info = []
        for pdf_file in pdf_files:
            pdf_file.seek(0)
            try:
                reader = PyPDF2.PdfReader(pdf_file)
                pages = len(reader.pages)
                total_pages += pages
                file_info.append({'name': pdf_file.filename, 'pages': pages, 'size': f"{pdf_file.tell() / 1024:.1f} KB"})
            except:
                file_info.append({'name': pdf_file.filename, 'pages': 'Unknown', 'size': 'Unknown'})
                
        output_size = os.path.getsize(output_path)
        
        return {
            'success': True, 
            'message': f'Successfully merged {len(pdf_files)} PDF files', 
            'download_url': f'/api/download/{output_filename}', 
            'filename': output_filename, 
            'preview_url': f'/api/download/{output_filename}',
            'processing_time': f"{processing_time:.2f}s",
            'merge_info': {
                'files_merged': len(pdf_files), 
                'total_pages': total_pages, 
                'output_size': output_size, 
                'merged_files': file_info,
                'compression_savings': '0%', # Placeholder for now
                'compression_savings_details': 'No compression applied'
            }
        }
    except Exception as e:
        return {'error': f'PDF merging failed: {str(e)}'}