import os
import uuid
from datetime import datetime
import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip
import subprocess
import json

def run_tool(request):
    """Video converter - Convert between different video formats"""
    try:
        if 'video_file' not in request.files:
            return {'error': 'No video file uploaded', 'conversion_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'video_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['video_file']
        if file.filename == '':
            return {'error': 'No file selected'}
        output_format = request.form.get('output_format', 'mp4')
        quality = request.form.get('quality', 'medium')
        resolution = request.form.get('resolution', 'original')
        if output_format not in ['mp4', 'avi', 'mov', 'mkv', 'webm']:
            return {'error': 'Invalid output format'}
        if quality not in ['low', 'medium', 'high']:
            return {'error': 'Invalid quality setting'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'video_converted_{timestamp}_{unique_id}.{output_format}'
        output_path = os.path.join('uploads', output_filename)
        temp_filename = f"temp_{timestamp}_{unique_id}.{file.filename.split('.')[-1]}"
        temp_path = os.path.join('uploads', temp_filename)
        file.save(temp_path)
        try:
            video = VideoFileClip(temp_path)
            if quality == 'low':
                bitrate = '500k'
                fps = 15
            elif quality == 'medium':
                bitrate = '1000k'
                fps = 24
            else:
                bitrate = '2000k'
                fps = 30
            if resolution != 'original':
                width, height = map(int, resolution.split('x'))
                video = video.resized((width, height))
            video = video.set_fps(fps)
            video.write_videofile(output_path, bitrate=bitrate, audio_codec='aac' if output_format == 'mp4' else None, logger=None)
            converted_video = VideoFileClip(output_path)
            duration = converted_video.duration
            fps_actual = converted_video.fps
            size = converted_video.size
            video.close()
            converted_video.close()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        file_size = os.path.getsize(output_path)
        return {'success': True, 'message': f'Video converted successfully to {output_format.upper()}', 'download_url': f'/uploads/{output_filename}', 'filename': output_filename, 'conversion_info': {'original_format': file.filename.split('.')[-1].lower(), 'output_format': output_format, 'quality': quality, 'resolution': f'{size[0]}x{size[1]}', 'duration': f'{duration:.2f} seconds', 'fps': f'{fps_actual:.1f}', 'bitrate': bitrate, 'file_size': f'{file_size / (1024 * 1024):.1f} MB'}}
    except Exception as e:
        return {'error': f'Video conversion failed: {str(e)}'}