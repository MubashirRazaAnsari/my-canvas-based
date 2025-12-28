import os
import uuid
from datetime import datetime
import cv2
import numpy as np
from PIL import Image
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_tool(request):
    """Extract dominant colors from images"""
    try:
        logger.info('Starting color palette generator')
        if 'file' not in request.files:
            return {'error': 'No file provided', 'settings': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'harmony_suggestions': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'colors': colors, 'download_urls': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        num_colors = int(request.form.get('num_colors', 5))
        color_format = request.form.get('color_format', 'hex')
        logger.info(f'Parameters: num_colors={num_colors}, color_format={color_format}')
        if num_colors < 1 or num_colors > 20:
            num_colors = 5
        try:
            image = Image.open(file)
            original_width, original_height = image.size
            original_format = image.format or 'Unknown'
            image = image.convert('RGB')
            image_array = np.array(image)
            logger.info(f'Image loaded: {file.filename}, size: {original_width}x{original_height}')
        except Exception as e:
            logger.error(f'Failed to read image: {str(e)}')
            return {'error': f'Failed to read image: {str(e)}'}
        image_array = cv2.resize(image_array, (150, 150))
        pixels = image_array.reshape(-1, 3)
        from sklearn.cluster import KMeans
        logger.info(f'Running K-means clustering with {num_colors} clusters')
        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        colors = kmeans.cluster_centers_.astype(int)
        labels = kmeans.labels_
        color_counts = np.bincount(labels)
        color_frequency = list(zip(colors, color_counts))
        color_frequency.sort(key=lambda x: x[1], reverse=True)
        formatted_colors = []
        for i, (color, count) in enumerate(color_frequency):
            r, g, b = (int(color[0]), int(color[1]), int(color[2]))
            percentage = round(count / len(pixels) * 100, 2)
            color_obj = {'hex': f'#{r:02x}{g:02x}{b:02x}', 'rgb': f'rgb({r}, {g}, {b})', 'r': r, 'g': g, 'b': b, 'percentage': percentage}
            r_norm, g_norm, b_norm = (r / 255.0, g / 255.0, b / 255.0)
            max_val = max(r_norm, g_norm, b_norm)
            min_val = min(r_norm, g_norm, b_norm)
            diff = max_val - min_val
            l = (max_val + min_val) / 2
            if diff == 0:
                s = 0
            else:
                s = diff / (1 - abs(2 * l - 1)) if l != 1 else 0
            if diff == 0:
                h = 0
            elif max_val == r_norm:
                h = (g_norm - b_norm) / diff % 6
            elif max_val == g_norm:
                h = (b_norm - r_norm) / diff + 2
            else:
                h = (r_norm - g_norm) / diff + 4
            h = h * 60
            if h < 0:
                h += 360
            color_obj['hsl'] = f'hsl({int(h)}, {int(s * 100)}%, {int(l * 100)}%)'
            color_obj['h'] = int(h)
            color_obj['s'] = int(s * 100)
            color_obj['l'] = int(l * 100)
            formatted_colors.append(color_obj)
        logger.info(f'Extracted {len(formatted_colors)} colors')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'color_palette_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        os.makedirs('static', exist_ok=True)
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f'Color Palette Extraction Results\n')
                f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f'Image: {file.filename}\n')
                f.write(f'Image Size: {original_width} × {original_height}\n')
                f.write(f'Number of colors: {num_colors}\n')
                f.write(f'Format: {color_format.upper()}\n')
                f.write('=' * 50 + '\n\n')
                f.write('Dominant Colors:\n')
                for i, color_info in enumerate(formatted_colors, 1):
                    f.write(f'\n{i}. Color #{i}\n')
                    f.write(f"   HEX: {color_info['hex']}\n")
                    f.write(f"   RGB: {color_info['rgb']}\n")
                    f.write(f"   HSL: {color_info['hsl']}\n")
                    f.write(f"   Percentage: {color_info['percentage']}%\n")
            logger.info(f'Saved results to {output_path}')
        except Exception as e:
            logger.error(f'Failed to save results: {str(e)}')
        result = {'success': True, 'message': f'Successfully extracted {len(formatted_colors)} dominant colors', 'colors': formatted_colors, 'image_info': {'filename': file.filename, 'width': original_width, 'height': original_height, 'format': original_format}, 'settings': {'num_colors': num_colors, 'color_format': color_format}, 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'timestamp': datetime.now().isoformat(), 'statistics': {'num_colors': len(formatted_colors), 'color_format': color_format, 'image_filename': file.filename, 'total_pixels': len(pixels)}}
        logger.info('Color palette generation completed successfully')
        return result
    except ImportError as e:
        logger.error(f'Missing required library: {str(e)}')
        return {'error': f'Missing required library: {str(e)}. Please install: pip install opencv-python scikit-learn pillow numpy'}
    except Exception as e:
        logger.error(f'Color extraction failed: {str(e)}')
        import traceback
        logger.error(f'Traceback: {traceback.format_exc()}')
        return {'error': f'Color extraction failed: {str(e)}'}