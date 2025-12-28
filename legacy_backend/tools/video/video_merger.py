import os
import uuid
from datetime import datetime
import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip
import subprocess
import json

def run_tool(request):
    """Video merger - Combine multiple video files into one"""
    try:
        # 1. Match frontend input name 'files'
        files = request.files.getlist('files')
        
        if not files or len(files) < 2:
            return {
                'error': 'At least 2 video files are required',
                'video_info': {},
                'statistics': {},
                'source_videos': [],
                'merge_info': {}
            }
            
        # 2. Map frontend parameters to backend logic
        merge_mode = request.form.get('merge_type', 'sequential') # Frontend sends 'merge_type'
        
        # Frontend sends 'smooth_transition' (on/off), backend expects 'transition_type'
        smooth_transition = request.form.get('smooth_transition')
        transition_type = 'fade' if smooth_transition else 'none'
        
        transition_duration = request.form.get('transition_duration', 1.0, type=float)
        output_resolution = request.form.get('output_resolution', 'original')
        
        if merge_mode not in ['sequential', 'parallel', 'grid', 'side_by_side', 'picture_in_picture']:
            # Map frontend values to backend logic if needed
            if merge_mode == 'side_by_side': merge_mode = 'parallel'
            elif merge_mode == 'picture_in_picture': merge_mode = 'grid' # approximation
            else:
                 pass # keep parallel/grid/sequential if passed directly

        if transition_duration < 0 or transition_duration > 5:
            return {'error': 'Transition duration must be between 0 and 5 seconds'}
            
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'video_merged_{timestamp}_{unique_id}.mp4'
        output_path = os.path.join('uploads', output_filename) # Using uploads, usually static is better for serving
        
        # Ensure uploads dir exists
        if not os.path.exists('uploads'):
            os.makedirs('uploads')
            
        temp_files = []
        videos = []
        
        try:
            for i, file in enumerate(files):
                if file.filename == '':
                    continue
                temp_filename = f"temp_{timestamp}_{unique_id}_{i}.{file.filename.split('.')[-1]}"
                temp_path = os.path.join('uploads', temp_filename)
                file.save(temp_path)
                temp_files.append(temp_path)
                video = VideoFileClip(temp_path)
                videos.append(video)
                
            if len(videos) < 2:
                return {'error': 'At least 2 valid video files are required'}
                
            merged_duration = 0
            merged_size = (0,0)
            
            # ... (Rest of logic remains mostly same, just updating return) ...
            
            if merge_mode == 'sequential':
                if transition_type == 'fade':
                    clips_with_transitions = []
                    for i, video in enumerate(videos):
                        # Fade logic
                        if i == 0:
                            v = video.fadein(transition_duration)
                        elif i == len(videos) - 1:
                            v = video.fadeout(transition_duration)
                        else:
                            v = video.fadein(transition_duration).fadeout(transition_duration)
                        clips_with_transitions.append(v)
                    merged_video = CompositeVideoClip(clips_with_transitions)
                else:
                    from moviepy import concatenate_videoclips
                    merged_video = concatenate_videoclips(videos)

            elif merge_mode == 'parallel': # Side by side
                target_height = min((video.h for video in videos))
                resized_videos = []
                for video in videos:
                    resized_video = video.resized(height=target_height)
                    resized_videos.append(resized_video)
                total_width = sum((video.w for video in resized_videos))
                positioned_videos = []
                x_offset = 0
                for video in resized_videos:
                    positioned_video = video.set_position((x_offset, 0))
                    positioned_videos.append(positioned_video)
                    x_offset += video.w
                merged_video = CompositeVideoClip(positioned_videos, size=(total_width, target_height))
                
            elif merge_mode == 'grid':
                video_count = len(videos)
                grid_size = int(np.ceil(np.sqrt(video_count)))
                target_size = min((min(video.size) for video in videos))
                resized_videos = []
                for video in videos:
                    resized_video = video.resized((target_size, target_size))
                    resized_videos.append(resized_video)
                positioned_videos = []
                for i, video in enumerate(resized_videos):
                    row = i // grid_size
                    col = i % grid_size
                    x_pos = col * target_size
                    y_pos = row * target_size
                    positioned_video = video.set_position((x_pos, y_pos))
                    positioned_videos.append(positioned_video)
                total_size = grid_size * target_size
                merged_video = CompositeVideoClip(positioned_videos, size=(total_size, total_size))
            
            else:
                 # Default fallback if somehow merge_mode is invalid but passed validation
                 from moviepy import concatenate_videoclips
                 merged_video = concatenate_videoclips(videos)

            if output_resolution != 'original':
                # Parse resolution like '1080p'
                if output_resolution == '1080p':
                     h = 1080
                     w = int(h * (16/9))
                     merged_video = merged_video.resized(height=h)
                elif output_resolution == '720p':
                     h = 720
                     w = int(h * (16/9))
                     merged_video = merged_video.resized(height=h)
                elif output_resolution == '4k':
                     h = 2160
                     w = int(h * (16/9))
                     merged_video = merged_video.resized(height=h)
                elif 'x' in output_resolution:
                    width, height = map(int, output_resolution.split('x'))
                    merged_video = merged_video.resized((width, height))
            
            # Write file
            # Note: MoviePy can be slow.
            merged_video.write_videofile(output_path, codec='libx264', audio_codec='aac', logger=None)
            
            # Reload to get stats
            final_video = VideoFileClip(output_path)
            merged_duration = final_video.duration
            merged_size = final_video.size
            # Clean up
            for video in videos: video.close()
            merged_video.close()
            final_video.close()

        finally:
            for temp_file in temp_files:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                except:
                    pass

        file_size = os.path.getsize(output_path)
        
        return {
            'success': True, 
            'message': f'Successfully merged {len(videos)} video files', 
            'download_url': f'/uploads/{output_filename}', 
            'filename': output_filename, 
            'merge_info': {
                'video_count': len(videos),
                'total_duration': f"{merged_duration:.2f}s",
                'method': merge_mode,
                'transition': transition_type
            },
            'video_info': {
                'resolution': f"{merged_size[0]}x{merged_size[1]}",
                'codec': 'h264',
                'frame_rate': 24 # approximate
            },
            'source_videos': [{'filename': os.path.basename(f), 'duration': 'N/A'} for f in temp_files],
            'statistics': {
                'processing_time': 'N/A',
                'final_size': f"{file_size / (1024*1024):.2f} MB",
                'quality_score': 'High'
            }
        }
    except Exception as e:
        return {'error': f'Video merging failed: {str(e)}'}