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
    """Audio compressor - Compress audio files to reduce size"""
    try:
        if 'file' in request.files:
            file = request.files['file']
        elif 'audio_file' in request.files:
            file = request.files['audio_file']
        else:
            return {'error': 'No audio file uploaded', 'compression_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'audio_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if file.filename == '':
            return {'error': 'No file selected'}
        compression_ratio = request.form.get('compression_ratio', 50, type=int)
        quality = request.form.get('quality', 'medium')
        output_format = request.form.get('output_format', 'mp3')
        if compression_ratio < 10 or compression_ratio > 90:
            return {'error': 'Compression ratio must be between 10 and 90'}
        if quality not in ['low', 'medium', 'high']:
            return {'error': 'Invalid quality setting'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'audio_compressed_{timestamp}_{unique_id}.{output_format}'
        output_path = os.path.join('uploads', output_filename)
        file.seek(0, 2)
        original_size = file.tell()
        file.seek(0)
        audio_data, sample_rate = librosa.load(file, sr=None)
        if quality == 'low':
            target_sr = 22050
            bitrate = '128k'
        elif quality == 'medium':
            target_sr = 44100
            bitrate = '192k'
        else:
            target_sr = 48000
            bitrate = '320k'
        if sample_rate != target_sr:
            audio_data = librosa.resample(audio_data, orig_sr=sample_rate, target_sr=target_sr)
        compressed_audio = np.tanh(audio_data * (compression_ratio / 100))
        sf.write(output_path, compressed_audio, target_sr)
        compressed_size = os.path.getsize(output_path)
        compression_percentage = (original_size - compressed_size) / original_size * 100
        return {'success': True, 'message': f'Audio compressed successfully with {compression_percentage:.1f}% size reduction', 'download_url': f'/uploads/{output_filename}', 'filename': output_filename, 'compression_stats': {'original_size': f'{original_size / 1024:.1f} KB', 'compressed_size': f'{compressed_size / 1024:.1f} KB', 'compression_ratio': f'{compression_percentage:.1f}%', 'quality': quality, 'sample_rate': target_sr, 'bitrate': bitrate}}
    except Exception as e:
        return {'error': f'Audio compression failed: {str(e)}'}