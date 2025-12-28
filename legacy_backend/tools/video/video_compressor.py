import os
import uuid
from datetime import datetime
import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip
import subprocess
import json

def run_tool(request):
    """Video compressor - Compress video files to reduce size"""
    try:
        if 'video_file' not in request.files:
            return {'error': 'No video file uploaded', 'video_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'compression_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['video_file']
        if file.filename == '':
            return {'error': 'No file selected'}
        compression_level = request.form.get('compression_level', 50, type=int)
        target_size_mb = request.form.get('target_size_mb', 10, type=int)
        preserve_quality = request.form.get('preserve_quality', 'true') == 'true'
        if compression_level < 10 or compression_level > 90:
            return {'error': 'Compression level must be between 10 and 90'}
        if target_size_mb < 1 or target_size_mb > 1000:
            return {'error': 'Target size must be between 1 and 1000 MB'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'video_compressed_{timestamp}_{unique_id}.mp4'
        output_path = os.path.join('uploads', output_filename)
        temp_filename = f"temp_{timestamp}_{unique_id}.{file.filename.split('.')[-1]}"
        temp_path = os.path.join('uploads', temp_filename)
        file.save(temp_path)
        try:
            video = VideoFileClip(temp_path)
            duration = video.duration
            target_bitrate = int(target_size_mb * 8 * 1024 / duration)
            if compression_level < 30:
                crf = 23
                preset = 'medium'
            elif compression_level < 60:
                crf = 28
                preset = 'fast'
            else:
                crf = 32
                preset = 'ultrafast'
            if compression_level > 70:
                width, height = video.size
                if width > 1280:
                    video = video.resized(height=720)
                elif width > 854:
                    video = video.resized(height=480)
            video.write_videofile(output_path, bitrate=f'{target_bitrate}k', audio_codec='aac', audio_bitrate='128k', logger=None)
            compressed_video = VideoFileClip(output_path)
            compressed_duration = compressed_video.duration
            compressed_size = compressed_video.size
            video.close()
            compressed_video.close()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        original_size = len(file.read())
        file.seek(0)
        compressed_size_bytes = os.path.getsize(output_path)
        compression_percentage = (original_size - compressed_size_bytes) / original_size * 100
        return {'success': True, 'message': f'Video compressed successfully with {compression_percentage:.1f}% size reduction', 'download_url': f'/uploads/{output_filename}', 'filename': output_filename, 'compression_stats': {'original_size': f'{original_size / (1024 * 1024):.1f} MB', 'compressed_size': f'{compressed_size_bytes / (1024 * 1024):.1f} MB', 'compression_ratio': f'{compression_percentage:.1f}%', 'compression_level': f'{compression_level}%', 'target_size': f'{target_size_mb} MB', 'resolution': f'{compressed_size[0]}x{compressed_size[1]}', 'duration': f'{compressed_duration:.2f} seconds', 'target_bitrate': f'{target_bitrate}k'}}
    except Exception as e:
        return {'error': f'Video compression failed: {str(e)}'}