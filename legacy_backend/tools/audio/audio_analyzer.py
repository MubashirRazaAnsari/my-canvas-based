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
    """Audio analyzer - Analyze audio files and extract detailed information"""
    try:
        if 'file' in request.files:
            file = request.files['file']
        elif 'audio_file' in request.files:
            file = request.files['audio_file']
        else:
            return {'error': 'No audio file uploaded', 'analysis': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if file.filename == '':
            return {'error': 'No file selected'}
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        audio_data, sample_rate = librosa.load(file, sr=None)
        duration = len(audio_data) / sample_rate
        rms = np.sqrt(np.mean(audio_data ** 2))
        spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=sample_rate)[0]
        avg_spectral_centroid = np.mean(spectral_centroids)
        zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
        avg_zcr = np.mean(zcr)
        spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=sample_rate)[0]
        avg_spectral_rolloff = np.mean(spectral_rolloff)
        mfccs = librosa.feature.mfcc(y=audio_data, sr=sample_rate, n_mfcc=13)
        tempo, _ = librosa.beat.beat_track(y=audio_data, sr=sample_rate)
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio_data, sr=sample_rate)[0]
        avg_spectral_bandwidth = np.mean(spectral_bandwidth)
        plt.figure(figsize=(12, 4))
        plt.plot(np.linspace(0, duration, len(audio_data)), audio_data)
        plt.title('Audio Waveform')
        plt.xlabel('Time (seconds)')
        plt.ylabel('Amplitude')
        plt.grid(True, alpha=0.3)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        waveform_filename = f'audio_waveform_{timestamp}_{unique_id}.png'
        waveform_path = os.path.join('uploads', waveform_filename)
        plt.savefig(waveform_path, dpi=150, bbox_inches='tight')
        plt.close()
        plt.figure(figsize=(12, 6))
        D = librosa.amplitude_to_db(np.abs(librosa.stft(audio_data)), ref=np.max)
        librosa.display.specshow(D, y_axis='hz', x_axis='time', sr=sample_rate)
        plt.colorbar(format='%+2.0f dB')
        plt.title('Audio Spectrogram')
        plt.xlabel('Time (seconds)')
        plt.ylabel('Frequency (Hz)')
        spectrogram_filename = f'audio_spectrogram_{timestamp}_{unique_id}.png'
        spectrogram_path = os.path.join('uploads', spectrogram_filename)
        plt.savefig(spectrogram_path, dpi=150, bbox_inches='tight')
        plt.close()
        return {'success': True, 'message': 'Audio analysis completed successfully', 'analysis_results': {'basic_info': {'filename': file.filename, 'duration': f'{duration:.2f} seconds', 'sample_rate': f'{sample_rate} Hz', 'channels': 1 if len(audio_data.shape) == 1 else audio_data.shape[1], 'file_size': f'{file_size / 1024:.1f} KB'}, 'audio_properties': {'rms_amplitude': f'{rms:.4f}', 'spectral_centroid': f'{avg_spectral_centroid:.2f} Hz', 'zero_crossing_rate': f'{avg_zcr:.4f}', 'spectral_rolloff': f'{avg_spectral_rolloff:.2f} Hz', 'spectral_bandwidth': f'{avg_spectral_bandwidth:.2f} Hz', 'tempo_bpm': f'{tempo:.1f}'}, 'mfcc_features': {'mfcc_1': f'{np.mean(mfccs[0]):.4f}', 'mfcc_2': f'{np.mean(mfccs[1]):.4f}', 'mfcc_3': f'{np.mean(mfccs[2]):.4f}', 'mfcc_4': f'{np.mean(mfccs[3]):.4f}', 'mfcc_5': f'{np.mean(mfccs[4]):.4f}'}}, 'visualizations': {'waveform_url': f'/uploads/{waveform_filename}', 'spectrogram_url': f'/uploads/{spectrogram_filename}'}}
    except Exception as e:
        return {'error': f'Audio analysis failed: {str(e)}'}