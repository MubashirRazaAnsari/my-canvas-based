from reportlab.lib.pagesizes import letter, A4, A3, A5, legal
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert plain text to styled PDF"""
    try:
        text_content = request.form.get('text_content', '')
        if not text_content.strip():
            return {'error': 'No text content provided', 'pdf_data': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'page_count': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'file_size': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'preview_url': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        page_size = request.form.get('page_size', 'A4')
        font_size = request.form.get('font_size', 12, type=int)
        font_family = request.form.get('font_family', 'Helvetica')
        alignment = request.form.get('alignment', 'left')
        line_spacing = request.form.get('line_spacing', 1.2, type=float)
        margin_top = request.form.get('margin_top', 1, type=float)
        margin_bottom = request.form.get('margin_bottom', 1, type=float)
        margin_left = request.form.get('margin_left', 1, type=float)
        margin_right = request.form.get('margin_right', 1, type=float)
        title = request.form.get('title', '')
        if font_size < 8 or font_size > 72:
            return {'error': 'Font size must be between 8 and 72'}
        if line_spacing < 0.5 or line_spacing > 3.0:
            return {'error': 'Line spacing must be between 0.5 and 3.0'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'text_to_pdf_{timestamp}_{unique_id}.pdf'
        output_path = os.path.join('static', output_filename)
        page_sizes = {'A4': A4, 'A3': A3, 'A5': A5, 'Letter': letter, 'Legal': legal}
        selected_page_size = page_sizes.get(page_size, A4)
        alignments = {'left': TA_LEFT, 'center': TA_CENTER, 'right': TA_RIGHT, 'justify': TA_JUSTIFY}
        selected_alignment = alignments.get(alignment, TA_LEFT)
        doc = SimpleDocTemplate(output_path, pagesize=selected_page_size, topMargin=margin_top * inch, bottomMargin=margin_bottom * inch, leftMargin=margin_left * inch, rightMargin=margin_right * inch)
        styles = getSampleStyleSheet()
        custom_style = ParagraphStyle('CustomStyle', parent=styles['Normal'], fontName=font_family, fontSize=font_size, alignment=selected_alignment, spaceAfter=6, leading=font_size * line_spacing)
        title_style = ParagraphStyle('TitleStyle', parent=styles['Title'], fontName=font_family, fontSize=font_size + 4, alignment=TA_CENTER, spaceAfter=12)
        story = []
        if title.strip():
            story.append(Paragraph(title.strip(), title_style))
            story.append(Spacer(1, 12))
        paragraphs = text_content.split('\n\n')
        for paragraph in paragraphs:
            if paragraph.strip():
                formatted_paragraph = paragraph.replace('\n', '<br/>')
                story.append(Paragraph(formatted_paragraph, custom_style))
                story.append(Spacer(1, 6))
        doc.build(story)
        pdf_size = os.path.getsize(output_path)
        word_count = len(text_content.split())
        char_count = len(text_content)
        paragraph_count = len([p for p in paragraphs if p.strip()])
        return {'success': True, 'message': 'Text successfully converted to PDF', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'conversion_details': {'page_size': page_size, 'font_family': font_family, 'font_size': font_size, 'alignment': alignment, 'line_spacing': line_spacing, 'margins': {'top': margin_top, 'bottom': margin_bottom, 'left': margin_left, 'right': margin_right}, 'title': title if title.strip() else None}, 'statistics': {'pdf_size_bytes': pdf_size, 'pdf_size_formatted': format_file_size(pdf_size), 'word_count': word_count, 'character_count': char_count, 'paragraph_count': paragraph_count, 'text_length': char_count}}
    except Exception as e:
        return {'error': f'Text to PDF conversion failed: {str(e)}'}

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return '0 B'
    size_names = ['B', 'KB', 'MB', 'GB', 'TB']
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    return f'{size_bytes:.1f} {size_names[i]}'