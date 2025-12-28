import os
import uuid
from datetime import datetime
import librosa
import soundfile as sf
import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
import io
import base64

def run_tool(request):
    """Audio merger - Combine multiple audio files into one"""
    try:
        files = request.files.getlist('files')
        if not files:
            files = request.files.getlist('audio_files')
        valid_files = [f for f in files if f and hasattr(f, 'filename') and f.filename and (f.filename.strip() != '')]
        if len(valid_files) < 2:
            return {'error': f'At least 2 audio files are required. Received {len(valid_files)} valid file(s).', 'audio_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'merge_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        files = valid_files
        merge_type = request.form.get('merge_type', '')
        if merge_type == 'overlay' or merge_type == 'mix':
            merge_mode = 'parallel'
        elif merge_type == 'sequential':
            merge_mode = 'sequential'
        else:
            merge_mode = request.form.get('merge_mode', 'sequential')
        fade_in = request.form.get('fade_in', 0, type=float)
        fade_out = request.form.get('fade_out', 0, type=float)
        crossfade_duration = request.form.get('crossfade_duration', max(fade_in, fade_out) / 1000.0 if fade_in or fade_out else 1.0, type=float)
        output_format = request.form.get('output_format', 'wav')
        if merge_mode not in ['sequential', 'parallel', 'crossfade']:
            return {'error': 'Invalid merge mode'}
        if crossfade_duration < 0 or crossfade_duration > 5:
            return {'error': 'Crossfade duration must be between 0 and 5 seconds'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'audio_merged_{timestamp}_{unique_id}.{output_format}'
        output_path = os.path.join('uploads', output_filename)
        audio_files = []
        sample_rates = []
        for file in files:
            try:
                audio_data, sr = librosa.load(file, sr=None)
                audio_files.append(audio_data)
                sample_rates.append(sr)
            except Exception as e:
                return {'error': f"Failed to load audio file '{file.filename}': {str(e)}"}
        if len(audio_files) < 2:
            return {'error': 'At least 2 valid audio files are required'}
        target_sr = max(sample_rates)
        resampled_files = []
        for audio_data, sr in zip(audio_files, sample_rates):
            if sr != target_sr:
                resampled_audio = librosa.resample(audio_data, orig_sr=sr, target_sr=target_sr)
            else:
                resampled_audio = audio_data
            resampled_files.append(resampled_audio)
        if merge_mode == 'sequential':
            merged_audio = np.concatenate(resampled_files)
        elif merge_mode == 'parallel':
            max_length = max((len(audio) for audio in resampled_files))
            padded_files = []
            for audio in resampled_files:
                if len(audio) < max_length:
                    padded_audio = np.pad(audio, (0, max_length - len(audio)), 'constant')
                else:
                    padded_audio = audio
                padded_files.append(padded_audio)
            merged_audio = np.sum(padded_files, axis=0)
            merged_audio = merged_audio / len(padded_files)
        elif merge_mode == 'crossfade':
            merged_audio = resampled_files[0]
            for i in range(1, len(resampled_files)):
                current_audio = resampled_files[i]
                crossfade_samples = int(crossfade_duration * target_sr)
                if len(merged_audio) >= crossfade_samples:
                    fade_out = np.linspace(1, 0, crossfade_samples)
                    fade_in = np.linspace(0, 1, crossfade_samples)
                    merged_audio[-crossfade_samples:] *= fade_out
                    current_audio[:crossfade_samples] *= fade_in
                    merged_audio = np.concatenate([merged_audio[:-crossfade_samples], merged_audio[-crossfade_samples:] + current_audio[:crossfade_samples], current_audio[crossfade_samples:]])
                else:
                    merged_audio = np.concatenate([merged_audio, current_audio])
        merged_audio = librosa.util.normalize(merged_audio)
        sf.write(output_path, merged_audio, target_sr)
        total_duration = len(merged_audio) / target_sr
        file_size = os.path.getsize(output_path)
        return {'success': True, 'message': f'Successfully merged {len(audio_files)} audio files', 'download_url': f'/uploads/{output_filename}', 'filename': output_filename, 'merge_stats': {'files_merged': len(audio_files), 'merge_mode': merge_mode, 'total_duration': f'{total_duration:.2f} seconds', 'sample_rate': f'{target_sr} Hz', 'file_size': f'{file_size / 1024:.1f} KB', 'crossfade_duration': f'{crossfade_duration}s' if merge_mode == 'crossfade' else 'N/A'}}
    except Exception as e:
        return {'error': f'Audio merging failed: {str(e)}'}