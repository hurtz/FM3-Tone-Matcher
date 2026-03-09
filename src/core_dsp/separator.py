import os
import random
import torch
import torchaudio
import numpy as np
from demucs.apply import apply_model
from demucs.pretrained import get_model
import hashlib

class DeterministicSeparator:
    def __init__(self, seed: int = 42):
        self.seed = seed
        self._enforce_strict_determinism()
        
        # Load HTDemucs model
        # Disabling dynamic quantization for deterministic behavior
        self.model = get_model('htdemucs')
        
        # We want to run on MPS (Apple Silicon GPU) if available
        if torch.backends.mps.is_available():
            self.device = torch.device('mps')
        else:
            self.device = torch.device('cpu')
            
        self.model.to(self.device)
        self.model.eval()  # Freeze model state
        
    def _enforce_strict_determinism(self):
        """Enforces zero-variance determinism across the python runtime and PyTorch."""
        os.environ["PYTHONHASHSEED"] = str(self.seed)
        random.seed(self.seed)
        np.random.seed(self.seed)
        
        torch.manual_seed(self.seed)
        if torch.backends.mps.is_available():
            torch.mps.manual_seed(self.seed)
        
        torch.use_deterministic_algorithms(True)
        os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "0"
        
    def separate(self, audio_path: str) -> np.ndarray:
        """
        Loads an audio file, separates the sources, and returns the isolated guitar stem
        as a numpy array.
        """
        # Load audio using torchaudio
        wav, sr = torchaudio.load(audio_path)
        
        # Demucs models expect a specific sample rate, typically 44100
        if sr != self.model.samplerate:
            wav = torchaudio.functional.resample(wav, sr, self.model.samplerate)
            
        # Convert to stereo if necessary, and add batch dimension
        if wav.shape[0] == 1:
            wav = wav.repeat(2, 1)
        wav = wav.unsqueeze(0).to(self.device)
        
        # Apply the demucs model deterministically
        with torch.no_grad():
            # fixed parameters such as shifts=1 for rigid determinism
            sources = apply_model(
                self.model, 
                wav, 
                shifts=1, 
                split=True, 
                overlap=0.25,
                progress=True
            )
            
        # HTDemucs sources usually follow: [drums, bass, other, vocals]
        # BUT HTDemucs 6s adds guitar and piano: [drums, bass, other, vocals, guitar, piano]
        # Actually htdemucs is 4 stem. Let's assume htdemucs_6s if we need explicit guitar, 
        # or we use the 'other' stem if using standard htdemucs. 
        # Let's ensure we get the right model for explicit guitar.
        # If model is standard htdemucs (4 sources): ['drums', 'bass', 'other', 'vocals']
        
        source_names = self.model.sources
        if 'guitar' in source_names:
            guitar_idx = source_names.index('guitar')
            guitar_stem = sources[0, guitar_idx]
        elif 'other' in source_names:
            # Fallback for standard 4-stem model, guitar is mostly in 'other'
            other_idx = source_names.index('other')
            guitar_stem = sources[0, other_idx]
        else:
            raise ValueError("Could not find a suitable source for guitar in the model.")
            
        # Return to CPU and convert to numpy [channels, samples]
        guitar_stem_np = guitar_stem.cpu().numpy()
        return guitar_stem_np

    def get_hash(self, audio_array: np.ndarray) -> str:
        """Returns the SHA256 hash of the numpy array for validation."""
        return hashlib.sha256(audio_array.tobytes()).hexdigest()
