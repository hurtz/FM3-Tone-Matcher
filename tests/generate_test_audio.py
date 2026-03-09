import numpy as np
import scipy.io.wavfile as wavfile
import os

def generate_test_tone(filename="test_audio.wav", duration=5, sample_rate=44100):
    """
    Generates a 5-second 440Hz sine wave mimicking a simple guitar stem.
    Provides a clean signal to test the separation, PSD, and Sysex pipeline.
    """
    print(f"Generating synthetic audio file: {filename}...")
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    
    # 440 Hz dominant tone + a 880 Hz harmonic to simulate a simple instrument
    audio = 0.5 * np.sin(2 * np.pi * 440 * t) + 0.25 * np.sin(2 * np.pi * 880 * t)
    
    # Make stereo
    stereo_audio = np.column_stack((audio, audio))
    
    # Convert to 16-bit PCM scale
    audio_int16 = np.int16(stereo_audio * 32767)
    
    full_path = os.path.join(os.path.dirname(__file__), filename)
    wavfile.write(full_path, sample_rate, audio_int16)
    print(f"Success. Saved to {full_path}")
    return full_path

if __name__ == "__main__":
    generate_test_tone()
