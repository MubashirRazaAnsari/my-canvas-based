import os
import uuid
from datetime import datetime
import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip
import subprocess
import json

def run_tool(request):
    """Video thumbnail generator - Extract thumbnails from video files"""
    try:
        if 'video_file' not in request.files:
            return {'error': 'No video file uploaded', 'thumbnail_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'thumbnail_count': thumbnail_count, 'video_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'thumbnails': thumbnails, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['video_file']
        if file.filename == '':
            return {'error': 'No file selected'}
        thumbnail_count = request.form.get('thumbnail_count', 5, type=int)
        thumbnail_mode = request.form.get('thumbnail_mode', 'evenly_spaced')
        custom_times = request.form.get('custom_times', '')
        thumbnail_size = request.form.get('thumbnail_size', 'original')
        if thumbnail_count < 1 or thumbnail_count > 20:
            return {'error': 'Thumbnail count must be between 1 and 20'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        temp_filename = f"temp_{timestamp}_{unique_id}.{file.filename.split('.')[-1]}"
        temp_path = os.path.join('uploads', temp_filename)
        file.save(temp_path)
        thumbnails = []
        try:
            video = VideoFileClip(temp_path)
            total_duration = video.duration
            if thumbnail_mode == 'time_points' and custom_times:
                times = [float(t.strip()) for t in custom_times.split(',')]
                times = [t for t in times if 0 <= t <= total_duration]
                if not times:
                    return {'error': 'No valid custom times provided'}
            elif thumbnail_count == 1:
                times = [total_duration / 2]
            else:
                times = [i * total_duration / (thumbnail_count - 1) for i in range(thumbnail_count)]
            if thumbnail_size == 'original':
                size = None
            else:
                width, height = map(int, thumbnail_size.split('x'))
                size = (width, height)
            for i, time in enumerate(times):
                frame = video.get_frame(time)
                if size:
                    frame = cv2.resize(frame, size)
                thumbnail_filename = f'thumbnail_{timestamp}_{unique_id}_{i + 1}.jpg'
                thumbnail_path = os.path.join('uploads', thumbnail_filename)
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                cv2.imwrite(thumbnail_path, frame_rgb)
                thumbnails.append({'filename': thumbnail_filename, 'url': f'/uploads/{thumbnail_filename}', 'time': f'{time:.2f}s', 'size': f'{frame.shape[1]}x{frame.shape[0]}' if size is None else thumbnail_size})
            video.close()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        return {'success': True, 'message': f'Generated {len(thumbnails)} thumbnails successfully', 'thumbnails': thumbnails, 'video_info': {'filename': file.filename, 'duration': f'{total_duration:.2f} seconds', 'thumbnail_count': len(thumbnails), 'thumbnail_mode': thumbnail_mode, 'thumbnail_size': thumbnail_size}}
    except Exception as e:
        return {'error': f'Thumbnail generation failed: {str(e)}'}