import os
import uuid
from datetime import datetime
import json
import random
import math

def run_tool(request):
    """Gradient generator - Create CSS gradients with preview"""
    try:
        gradient_type = request.form.get('gradient_type', 'linear')
        direction = request.form.get('direction', 'to right')
        color_stops = request.form.get('color_stops', '[]')
        angle = request.form.get('angle', 90, type=int)
        if gradient_type not in ['linear', 'radial', 'conic']:
            return {'error': 'Invalid gradient type', 'gradient': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'usage_examples': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'variations': variations}
        if angle < 0 or angle > 360:
            return {'error': 'Angle must be between 0 and 360 degrees'}
        try:
            stops = json.loads(color_stops)
        except json.JSONDecodeError:
            return {'error': 'Invalid color stops format'}
        if not stops:
            stops = [{'color': '#ff6b6b', 'position': 0}, {'color': '#4ecdc4', 'position': 50}, {'color': '#45b7d1', 'position': 100}]
        for stop in stops:
            if 'color' not in stop or 'position' not in stop:
                return {'error': "Each color stop must have 'color' and 'position'"}
            if stop['position'] < 0 or stop['position'] > 100:
                return {'error': 'Color stop position must be between 0 and 100'}
        stops.sort(key=lambda x: x['position'])
        css_gradient = generate_css_gradient(gradient_type, direction, stops, angle)
        svg_preview = generate_svg_preview(gradient_type, direction, stops, angle)
        variations = generate_gradient_variations(stops)
        return {'success': True, 'message': f'Generated {gradient_type} gradient successfully', 'gradient': {'type': gradient_type, 'direction': direction, 'angle': angle, 'color_stops': stops, 'css': css_gradient, 'svg_preview': svg_preview}, 'variations': variations, 'usage_examples': {'css_background': f'background: {css_gradient};', 'css_background_image': f'background-image: {css_gradient};', 'tailwind': generate_tailwind_classes(stops), 'scss': generate_scss_mixin(css_gradient)}}
    except Exception as e:
        return {'error': f'Gradient generation failed: {str(e)}'}

def generate_css_gradient(gradient_type, direction, stops, angle):
    """Generate CSS gradient string"""
    if gradient_type == 'linear':
        if direction.startswith('to '):
            css_direction = direction
        else:
            css_direction = f'{angle}deg'
        color_stops = []
        for stop in stops:
            color_stops.append(f"{stop['color']} {stop['position']}%")
        return f"linear-gradient({css_direction}, {', '.join(color_stops)})"
    elif gradient_type == 'radial':
        color_stops = []
        for stop in stops:
            color_stops.append(f"{stop['color']} {stop['position']}%")
        return f"radial-gradient(circle, {', '.join(color_stops)})"
    elif gradient_type == 'conic':
        color_stops = []
        for stop in stops:
            color_stops.append(f"{stop['color']} {stop['position']}%")
        return f"conic-gradient(from {angle}deg, {', '.join(color_stops)})"

def generate_svg_preview(gradient_type, direction, stops, angle):
    """Generate SVG preview of the gradient"""
    svg_id = f'gradient-{uuid.uuid4().hex[:8]}'
    svg = f'<svg width="300" height="150" xmlns="http://www.w3.org/2000/svg">'
    svg += f'<defs>'
    if gradient_type == 'linear':
        if direction == 'to right':
            x1, y1, x2, y2 = (0, 0, 1, 0)
        elif direction == 'to left':
            x1, y1, x2, y2 = (1, 0, 0, 0)
        elif direction == 'to bottom':
            x1, y1, x2, y2 = (0, 0, 0, 1)
        elif direction == 'to top':
            x1, y1, x2, y2 = (0, 1, 0, 0)
        else:
            rad = math.radians(angle)
            x1, y1 = (0.5 - 0.5 * math.cos(rad), 0.5 - 0.5 * math.sin(rad))
            x2, y2 = (0.5 + 0.5 * math.cos(rad), 0.5 + 0.5 * math.sin(rad))
        svg += f'<linearGradient id="{svg_id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
        for stop in stops:
            svg += f'''<stop offset="{stop['position']}%" stop-color="{stop['color']}"/>'''
        svg += f'</linearGradient>'
    elif gradient_type == 'radial':
        svg += f'<radialGradient id="{svg_id}" cx="50%" cy="50%" r="50%">'
        for stop in stops:
            svg += f'''<stop offset="{stop['position']}%" stop-color="{stop['color']}"/>'''
        svg += f'</radialGradient>'
    svg += f'</defs>'
    svg += f'<rect width="300" height="150" fill="url(#{svg_id})"/>'
    svg += f'</svg>'
    return svg

def generate_gradient_variations(stops):
    """Generate variations of the gradient"""
    variations = []
    reversed_stops = stops[::-1]
    variations.append({'name': 'Reversed', 'stops': reversed_stops, 'css': generate_css_gradient('linear', 'to right', reversed_stops, 90)})
    lighter_stops = []
    for stop in stops:
        lighter_stops.append({'color': lighten_color(stop['color'], 0.3), 'position': stop['position']})
    variations.append({'name': 'Lighter', 'stops': lighter_stops, 'css': generate_css_gradient('linear', 'to right', lighter_stops, 90)})
    darker_stops = []
    for stop in stops:
        darker_stops.append({'color': darken_color(stop['color'], 0.3), 'position': stop['position']})
    variations.append({'name': 'Darker', 'stops': darker_stops, 'css': generate_css_gradient('linear', 'to right', darker_stops, 90)})
    return variations

def lighten_color(hex_color, amount):
    """Lighten a hex color by adding white"""
    hex_color = hex_color.lstrip('#')
    r, g, b = (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))
    r = int(r + (255 - r) * amount)
    g = int(g + (255 - g) * amount)
    b = int(b + (255 - b) * amount)
    return f'#{r:02x}{g:02x}{b:02x}'

def darken_color(hex_color, amount):
    """Darken a hex color by multiplying by amount"""
    hex_color = hex_color.lstrip('#')
    r, g, b = (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))
    r = int(r * (1 - amount))
    g = int(g * (1 - amount))
    b = int(b * (1 - amount))
    return f'#{r:02x}{g:02x}{b:02x}'

def generate_tailwind_classes(stops):
    """Generate Tailwind CSS classes"""
    return 'bg-gradient-to-r from-blue-500 to-purple-600'

def generate_scss_mixin(css_gradient):
    """Generate SCSS mixin"""
    return f'@mixin custom-gradient {{\n  background: {css_gradient};\n}}'