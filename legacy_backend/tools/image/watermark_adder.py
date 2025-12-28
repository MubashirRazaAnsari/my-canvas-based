from PIL import Image, ImageDraw, ImageFont
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Add logos or text watermarks to images"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'zip_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'images': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'zip_filename': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'original_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'watermark_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        watermark_type = request.form.get('watermark_type', 'text')
        watermark_text = request.form.get('watermark_text', 'WATERMARK')
        watermark_position = request.form.get('position', 'bottom-right')
        opacity = request.form.get('opacity', 50, type=int)
        font_size = request.form.get('font_size', 24, type=int)
        watermark_file = request.files.get('watermark_file')
        if opacity < 1 or opacity > 100:
            return {'error': 'Opacity must be between 1 and 100'}
        if font_size < 8 or font_size > 200:
            return {'error': 'Font size must be between 8 and 200'}
        if watermark_type == 'text' and (not watermark_text.strip()):
            return {'error': 'Watermark text is required'}
        if watermark_type == 'image' and (not watermark_file):
            return {'error': 'Watermark image file is required'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        output_filename = f'{original_name}_watermarked_{timestamp}_{unique_id}.png'
        output_path = os.path.join('static', output_filename)
        with Image.open(file) as img:
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            watermarked_img = img.copy()
            if watermark_type == 'text':
                watermarked_img = add_text_watermark(watermarked_img, watermark_text, watermark_position, opacity, font_size)
            else:
                watermarked_img = add_image_watermark(watermarked_img, watermark_file, watermark_position, opacity)
            watermarked_img.save(output_path, 'PNG')
        original_size = file.seek(0, 2) or file.tell()
        file.seek(0)
        new_size = os.path.getsize(output_path)
        return {'success': True, 'message': f'Watermark added successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'watermark_details': {'type': watermark_type, 'text': watermark_text if watermark_type == 'text' else None, 'position': watermark_position, 'opacity': opacity, 'font_size': font_size if watermark_type == 'text' else None}, 'statistics': {'original_size_bytes': original_size, 'new_size_bytes': new_size, 'size_change': new_size - original_size, 'image_format': 'PNG (with transparency support)'}}
    except Exception as e:
        return {'error': f'Watermark addition failed: {str(e)}'}

def add_text_watermark(img, text, position, opacity, font_size):
    """Add text watermark to image"""
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    try:
        font = ImageFont.truetype('arial.ttf', font_size)
    except:
        try:
            font = ImageFont.load_default()
        except:
            font = None
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    else:
        text_width = len(text) * font_size * 0.6
        text_height = font_size
    x, y = calculate_position(img.size, (text_width, text_height), position)
    alpha = int(255 * opacity / 100)
    draw.text((x, y), text, fill=(255, 255, 255, alpha), font=font)
    return Image.alpha_composite(img, overlay)

def add_image_watermark(img, watermark_file, position, opacity):
    """Add image watermark to image"""
    with Image.open(watermark_file) as watermark:
        if watermark.mode != 'RGBA':
            watermark = watermark.convert('RGBA')
        max_size = min(img.size) // 4
        watermark.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        alpha = int(255 * opacity / 100)
        watermark.putalpha(alpha)
        x, y = calculate_position(img.size, watermark.size, position)
        img.paste(watermark, (x, y), watermark)
        return img

def calculate_position(img_size, watermark_size, position):
    """Calculate watermark position"""
    img_width, img_height = img_size
    wm_width, wm_height = watermark_size
    positions = {'top-left': (10, 10), 'top-center': ((img_width - wm_width) // 2, 10), 'top-right': (img_width - wm_width - 10, 10), 'center-left': (10, (img_height - wm_height) // 2), 'center': ((img_width - wm_width) // 2, (img_height - wm_height) // 2), 'center-right': (img_width - wm_width - 10, (img_height - wm_height) // 2), 'bottom-left': (10, img_height - wm_height - 10), 'bottom-center': ((img_width - wm_width) // 2, img_height - wm_height - 10), 'bottom-right': (img_width - wm_width - 10, img_height - wm_height - 10)}
    return positions.get(position, positions['bottom-right'])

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