import os
import uuid
from datetime import datetime
import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip
import subprocess
import json

def run_tool(request):
    """Video trimmer - Trim video files to specific time ranges"""
    try:
        if 'video_file' not in request.files:
            return {'error': 'No video file uploaded', 'video_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'trim_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['video_file']
        if file.filename == '':
            return {'error': 'No file selected'}
        start_time = request.form.get('start_time', 0, type=float)
        end_time = request.form.get('end_time', 0, type=float)
        trim_mode = request.form.get('trim_mode', 'time_range')
        if start_time < 0:
            return {'error': 'Start time cannot be negative'}
        if trim_mode == 'time_range' and end_time <= start_time:
            return {'error': 'End time must be greater than start time'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'video_trimmed_{timestamp}_{unique_id}.mp4'
        output_path = os.path.join('uploads', output_filename)
        temp_filename = f"temp_{timestamp}_{unique_id}.{file.filename.split('.')[-1]}"
        temp_path = os.path.join('uploads', temp_filename)
        file.save(temp_path)
        try:
            video = VideoFileClip(temp_path)
            total_duration = video.duration
            if start_time >= total_duration:
                return {'error': f'Start time ({start_time}s) exceeds video duration ({total_duration:.2f}s)'}
            if trim_mode == 'duration':
                duration = request.form.get('duration', 10, type=float)
                if duration <= 0:
                    return {'error': 'Duration must be positive'}
                end_time = start_time + duration
                if end_time > total_duration:
                    end_time = total_duration
            elif end_time > total_duration:
                end_time = total_duration
            trimmed_video = video.subclip(start_time, end_time)
            trimmed_video.write_videofile(output_path, audio_codec='aac', verbose=False, logger=None)
            final_video = VideoFileClip(output_path)
            trimmed_duration = final_video.duration
            trimmed_size = final_video.size
            video.close()
            trimmed_video.close()
            final_video.close()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        file_size = os.path.getsize(output_path)
        return {'success': True, 'message': f'Video trimmed successfully from {start_time}s to {end_time}s', 'download_url': f'/uploads/{output_filename}', 'filename': output_filename, 'trim_stats': {'original_duration': f'{total_duration:.2f} seconds', 'trimmed_duration': f'{trimmed_duration:.2f} seconds', 'start_time': f'{start_time:.2f}s', 'end_time': f'{end_time:.2f}s', 'trim_mode': trim_mode, 'resolution': f'{trimmed_size[0]}x{trimmed_size[1]}', 'file_size': f'{file_size / (1024 * 1024):.1f} MB', 'time_saved': f'{total_duration - trimmed_duration:.2f} seconds'}}
    except Exception as e:
        return {'error': f'Video trimming failed: {str(e)}'}