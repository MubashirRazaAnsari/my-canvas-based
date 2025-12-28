import os
import uuid
from datetime import datetime
import qrcode
from PIL import Image
import io

def run_tool(request):
    """Generate QR codes from text or URLs"""
    try:
        qr_data = request.form.get('qr_data', '')
        if not qr_data.strip():
            return {'error': 'QR code data is required', 'size': size, 'content': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'qr_info': qr_info, 'error_correction': error_correction, 'format': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        size = request.form.get('size', 10, type=int)
        border = request.form.get('border', 4, type=int)
        error_correction = request.form.get('error_correction', 'M')
        format_type = request.form.get('format', 'PNG')
        if size < 1 or size > 20:
            size = 10
        if border < 1 or border > 10:
            border = 4
        if error_correction not in ['L', 'M', 'Q', 'H']:
            error_correction = 'M'
        qr_code = qrcode.QRCode(version=1, error_correction=getattr(qrcode.constants, f'ERROR_CORRECT_{error_correction}'), box_size=size, border=border)
        qr_code.add_data(qr_data)
        qr_code.make(fit=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'qr_code_{timestamp}_{unique_id}.{format_type.lower()}'
        output_path = os.path.join('static', output_filename)
        if format_type == 'PNG':
            img = qr_code.make_image(fill_color='black', back_color='white')
            img.save(output_path)
        elif format_type == 'SVG':
            import qrcode.image.svg as svg_module
            factory = svg_module.SvgPathImage
            img = qr_code.make_image(image_factory=factory)
            img.save(output_path)
        else:
            return {'error': f'Unsupported format: {format_type}'}
        if format_type == 'PNG':
            dimensions = f'{img.width}x{img.height}'
        elif format_type == 'SVG':
            qr_size = qr_code.modules_count
            total_size = (qr_size + 2 * border) * size
            dimensions = f'{total_size}x{total_size}'
        else:
            dimensions = 'Variable'
        qr_info = {'data': qr_data, 'size': size, 'border': border, 'error_correction': error_correction, 'format': format_type, 'dimensions': dimensions}
        return {'success': True, 'message': 'QR code generated successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'qr_info': qr_info, 'statistics': {'data_length': len(qr_data), 'size': size, 'border': border, 'error_correction': error_correction, 'format': format_type}}
    except Exception as e:
        return {'error': f'QR code generation failed: {str(e)}'}