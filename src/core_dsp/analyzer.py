import numpy as np
import scipy.signal

class SignalAnalyzer:
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        
    def calculate_psd(self, audio_array: np.ndarray, nperseg: int = 8192) -> tuple:
        """
        Calculates the Power Spectral Density (PSD) using Welch's Method.
        Returns (frequencies, psd) average across channels.
        """
        # Average channels to mono for total frequency analysis
        if len(audio_array.shape) > 1 and audio_array.shape[0] > 1:
            mono_audio = np.mean(audio_array, axis=0)
        else:
            mono_audio = audio_array.flatten()
            
        freqs, psd = scipy.signal.welch(
            mono_audio, 
            fs=self.sample_rate, 
            nperseg=nperseg, 
            scaling='density',
            window='hann'
        )
        return freqs, psd
        
    def calculate_crest_factor(self, audio_array: np.ndarray) -> float:
        """
        Calculates the Peak-to-RMS ratio of the stem.
        """
        peak = np.max(np.abs(audio_array))
        rms = np.sqrt(np.mean(audio_array**2))
        if rms == 0:
            return 0.0
        return float(peak / rms)
        
    def generate_amplitude_histogram(self, audio_array: np.ndarray, bins: int = 100) -> tuple:
        """
        Generates a probability density function of sample amplitudes.
        Used for inferring hard clipping (fuzz) vs soft clipping.
        """
        hist, bin_edges = np.histogram(audio_array, bins=bins, range=(-1.0, 1.0), density=True)
        return hist, bin_edges
        
    def extract_envelope_features(self, audio_array: np.ndarray) -> dict:
        """
        Applies a Hilbert Transform to extract the amplitude envelope and 
        calculate attack/decay metrics.
        """
        if len(audio_array.shape) > 1 and audio_array.shape[0] > 1:
            mono_audio = np.mean(audio_array, axis=0)
        else:
            mono_audio = audio_array.flatten()
            
        analytic_signal = scipy.signal.hilbert(mono_audio)
        amplitude_envelope = np.abs(analytic_signal)
        
        # Simple metrics on the envelope for initial architecture:
        mean_env = np.mean(amplitude_envelope)
        max_env = np.max(amplitude_envelope)
        
        return {
            "mean_envelope": float(mean_env),
            "max_envelope": float(max_env)
        }
