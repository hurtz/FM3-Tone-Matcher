import numpy as np
import scipy.io.wavfile as wavfile
import os
import scipy.signal

def generate_tone(filename, duration, sample_rate, fundamentals, harms, crest_target, clip_type):
    """
    Generates a mathematically constructed audio file that forces 
    the DSP pipeline to recognize specific crest factors and frequency profiles.
    """
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    audio = np.zeros_like(t)
    
    # Add fundamental + harmonics
    for f, amp in zip(fundamentals, harms):
        audio += amp * np.sin(2 * np.pi * f * t)
        
    # Apply clipping to simulate tube distortion
    if clip_type == 'hard':
        audio = np.clip(audio * 3.0, -1.0, 1.0) # Drive it hard into the rails
    elif clip_type == 'soft':
        audio = np.tanh(audio * 2.0) # Softer tube overdrive curve
    elif clip_type == 'clean':
        audio = audio * 0.8 # Leave massive headroom
        
    # Inject shaped noise to simulate Cab frequency responses (PSD targets)
    noise = np.random.normal(0, 0.1, len(t))
    # Simple lowpass filter to remove extreme high-end fizz unless it's a modern metal tone
    if crest_target > 3.0: # If clean/crunch, roll off the top
        b, a = scipy.signal.butter(2, 4000 / (sample_rate / 2.0), btype='low')
        noise = scipy.signal.lfilter(b, a, noise)
        
    audio += noise * 0.3
    
    # Normalize
    audio = audio / np.max(np.abs(audio))
    
    # Tweak Crest Factor (rough approximation by envelope manipulation)
    # We apply a slight tremolo/envelope to artificially inflate the peak-to-rms if we need a high crest
    if crest_target > 5.0:
        envelope = 1.0 - 0.5 * np.sin(2 * np.pi * 2 * t) # Slow 2Hz swell
        audio = audio * envelope

    # Convert to 16-bit stereo PCM
    stereo_audio = np.column_stack((audio, audio))
    audio_int16 = np.int16(stereo_audio * 32767)
    
    full_path = os.path.join(os.path.dirname(__file__), "examples", "audio", filename)
    wavfile.write(full_path, sample_rate, audio_int16)
    return full_path

# 1. Fender Twin Reverb (High Crest, Clean, High Headroom)
generate_tone("01_Fender_Clean.wav", 5, 44100, [330, 660, 990], [1.0, 0.5, 0.2], 8.0, 'clean')

# 2. Marshall Plexi (Medium Crest, Soft clipping, Mid-focused)
generate_tone("02_Plexi_Crunch.wav", 5, 44100, [440, 880, 1320], [1.0, 0.8, 0.6], 4.5, 'soft')

# 3. Friedman HBE (Lower Crest, Harder clipping, Harmonics)
generate_tone("03_Friedman_Lead.wav", 5, 44100, [440, 880, 1320, 1760], [1.0, 0.9, 0.8, 0.6], 3.5, 'hard')

# 4. Mesa Boogie IIC+ (Very Low Crest, Hard clipping, SCOOPED mids)
generate_tone("04_Mesa_IIC_Scoop.wav", 5, 44100, [220, 440, 3000, 4000], [1.0, 0.8, 0.9, 0.7], 2.5, 'hard')

# 5. JTM45 (Warm, Bass heavy, edge of breakup)
generate_tone("05_JTM45_Warm.wav", 5, 44100, [220, 440, 660], [1.0, 0.4, 0.1], 5.5, 'soft')

print("Successfully generated 5 synthetic audio profile files in examples/audio/")
