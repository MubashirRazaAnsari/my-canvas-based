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
    """Audio noise reducer - Remove background noise from audio files"""
    try:
        if 'audio_file' not in request.files:
            return {'error': 'No audio file uploaded', 'noise_reduction_graph': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'noise_reduction': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'graph_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'audio_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['audio_file']
        if file.filename == '':
            return {'error': 'No file selected'}
        noise_reduction_strength = request.form.get('noise_reduction_strength', 50, type=int)
        preserve_voice = request.form.get('preserve_voice', 'true') == 'true'
        if noise_reduction_strength < 10 or noise_reduction_strength > 90:
            return {'error': 'Noise reduction strength must be between 10 and 90'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'audio_denoised_{timestamp}_{unique_id}.wav'
        output_path = os.path.join('uploads', output_filename)
        audio_data, sample_rate = librosa.load(file, sr=None)
        stft = librosa.stft(audio_data)
        magnitude = np.abs(stft)
        phase = np.angle(stft)
        noise_floor = np.percentile(magnitude, 20)
        gate_threshold = noise_floor * (noise_reduction_strength / 100)
        mask = magnitude > gate_threshold
        smoothed_mask = signal.medfilt(mask.astype(float), kernel_size=3)
        cleaned_magnitude = magnitude * smoothed_mask
        cleaned_stft = cleaned_magnitude * np.exp(1j * phase)
        cleaned_audio = librosa.istft(cleaned_stft)
        cleaned_audio = librosa.util.normalize(cleaned_audio)
        sf.write(output_path, cleaned_audio, sample_rate)
        original_noise_level = np.std(audio_data)
        cleaned_noise_level = np.std(cleaned_audio)
        noise_reduction_db = 20 * np.log10(original_noise_level / cleaned_noise_level)
        return {'success': True, 'message': f'Noise reduction completed with {noise_reduction_db:.1f} dB improvement', 'download_url': f'/uploads/{output_filename}', 'filename': output_filename, 'noise_reduction_stats': {'original_noise_level': f'{original_noise_level:.4f}', 'cleaned_noise_level': f'{cleaned_noise_level:.4f}', 'noise_reduction_db': f'{noise_reduction_db:.1f} dB', 'reduction_strength': f'{noise_reduction_strength}%', 'preserve_voice': preserve_voice, 'sample_rate': f'{sample_rate} Hz'}}
    except Exception as e:
        return {'error': f'Noise reduction failed: {str(e)}'}