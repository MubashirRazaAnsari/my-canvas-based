import os
import uuid
from datetime import datetime
import json
import random
import colorsys

def run_tool(request):
    """Color palette generator - Generate harmonious color palettes"""
    try:
        palette_type = request.form.get('palette_type', 'complementary')
        base_color = request.form.get('base_color', '#3498db')
        color_count = request.form.get('color_count', 5, type=int)
        include_hex = request.form.get('include_hex', 'true') == 'true'
        include_rgb = request.form.get('include_rgb', 'true') == 'true'
        include_hsl = request.form.get('include_hsl', 'true') == 'true'
        if color_count < 2 or color_count > 10:
            return {'error': 'Color count must be between 2 and 10', 'palette': palette, 'colors': colors, 'download_urls': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if palette_type not in ['complementary', 'triadic', 'analogous', 'monochromatic', 'split_complementary', 'tetradic', 'random']:
            return {'error': 'Invalid palette type'}

        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple((int(hex_color[i:i + 2], 16) for i in (0, 2, 4)))

        def rgb_to_hsl(r, g, b):
            r, g, b = (r / 255.0, g / 255.0, b / 255.0)
            max_val = max(r, g, b)
            min_val = min(r, g, b)
            diff = max_val - min_val
            l = (max_val + min_val) / 2
            if diff == 0:
                h = s = 0
            else:
                s = diff / (2 - max_val - min_val) if l > 0.5 else diff / (max_val + min_val)
                if max_val == r:
                    h = (g - b) / diff + (6 if g < b else 0)
                elif max_val == g:
                    h = (b - r) / diff + 2
                else:
                    h = (r - g) / diff + 4
                h /= 6
            return (h * 360, s * 100, l * 100)

        def hsl_to_rgb(h, s, l):
            h, s, l = (h / 360.0, s / 100.0, l / 100.0)
            r, g, b = colorsys.hls_to_rgb(h, l, s)
            return (int(r * 255), int(g * 255), int(b * 255))

        def rgb_to_hex(r, g, b):
            return f'#{r:02x}{g:02x}{b:02x}'
        base_rgb = hex_to_rgb(base_color)
        base_hsl = rgb_to_hsl(*base_rgb)
        colors = []
        if palette_type == 'complementary':
            comp_h = (base_hsl[0] + 180) % 360
            colors = [base_hsl, (comp_h, base_hsl[1], base_hsl[2]), (base_hsl[0], base_hsl[1], min(100, base_hsl[2] + 20)), (comp_h, base_hsl[1], min(100, base_hsl[2] + 20)), (base_hsl[0], base_hsl[1], max(0, base_hsl[2] - 20))]
        elif palette_type == 'triadic':
            colors = [base_hsl, ((base_hsl[0] + 120) % 360, base_hsl[1], base_hsl[2]), ((base_hsl[0] + 240) % 360, base_hsl[1], base_hsl[2]), (base_hsl[0], base_hsl[1], min(100, base_hsl[2] + 15)), ((base_hsl[0] + 120) % 360, base_hsl[1], min(100, base_hsl[2] + 15))]
        elif palette_type == 'analogous':
            colors = [base_hsl, ((base_hsl[0] + 30) % 360, base_hsl[1], base_hsl[2]), ((base_hsl[0] - 30) % 360, base_hsl[1], base_hsl[2]), ((base_hsl[0] + 60) % 360, base_hsl[1], base_hsl[2]), ((base_hsl[0] - 60) % 360, base_hsl[1], base_hsl[2])]
        elif palette_type == 'monochromatic':
            colors = [base_hsl, (base_hsl[0], min(100, base_hsl[1] + 20), base_hsl[2]), (base_hsl[0], max(0, base_hsl[1] - 20), base_hsl[2]), (base_hsl[0], base_hsl[1], min(100, base_hsl[2] + 20)), (base_hsl[0], base_hsl[1], max(0, base_hsl[2] - 20))]
        elif palette_type == 'split_complementary':
            comp_h = (base_hsl[0] + 180) % 360
            colors = [base_hsl, ((comp_h + 30) % 360, base_hsl[1], base_hsl[2]), ((comp_h - 30) % 360, base_hsl[1], base_hsl[2]), (base_hsl[0], base_hsl[1], min(100, base_hsl[2] + 15)), (base_hsl[0], base_hsl[1], max(0, base_hsl[2] - 15))]
        elif palette_type == 'tetradic':
            colors = [base_hsl, ((base_hsl[0] + 90) % 360, base_hsl[1], base_hsl[2]), ((base_hsl[0] + 180) % 360, base_hsl[1], base_hsl[2]), ((base_hsl[0] + 270) % 360, base_hsl[1], base_hsl[2]), (base_hsl[0], base_hsl[1], min(100, base_hsl[2] + 10))]
        elif palette_type == 'random':
            colors = [base_hsl]
            for _ in range(color_count - 1):
                h = random.uniform(0, 360)
                s = random.uniform(30, 80)
                l = random.uniform(30, 70)
                colors.append((h, s, l))
        colors = colors[:color_count]
        palette = []
        for i, hsl in enumerate(colors):
            rgb = hsl_to_rgb(*hsl)
            hex_color = rgb_to_hex(*rgb)
            color_info = {'index': i + 1, 'hex': hex_color if include_hex else None, 'rgb': rgb if include_rgb else None, 'hsl': (round(hsl[0], 1), round(hsl[1], 1), round(hsl[2], 1)) if include_hsl else None}
            palette.append(color_info)
        return {'success': True, 'message': f'Generated {palette_type} color palette with {len(palette)} colors', 'palette': palette, 'palette_info': {'type': palette_type, 'base_color': base_color, 'color_count': len(palette), 'generated_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Color palette generation failed: {str(e)}'}