import pytest
import numpy as np
import os
import sys

# Append src to path so we can import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from core_dsp.separator import DeterministicSeparator
from engine.sysex_builder import SysExBuilder

def test_sysex_determinism():
    """
    Validates that the specific combination of DynaCab parameters
    will always result in the exact same SHA-256 hash.
    """
    builder = SysExBuilder()
    
    mock_dynacab_params = {
        "distance_cm": 4.8,
        "position_radial": 2.1,
        "angle_degrees": 0.0
    }
    
    # Run 1
    sysex_1 = builder.build_dynacab_sysex(mock_dynacab_params)
    hash_1 = builder.generate_preset_hash(sysex_1)
    
    # Run 2
    sysex_2 = builder.build_dynacab_sysex(mock_dynacab_params)
    hash_2 = builder.generate_preset_hash(sysex_2)
    
    assert hash_1 == hash_2, "SysEx generation is non-deterministic!"
    
# We skip the heavy ML separation test here from running fully on CI due to time,
# but we document its structure for local engineering validation.
@pytest.mark.skip(reason="Requires full audio file and heavy ML compute.")
def test_separation_determinism():
    """
    Validates the PyTorch/MPS pipeline yields the exact same numpy hash
    across multiple runs.
    """
    separator = DeterministicSeparator(seed=42)
    test_audio_path = "/path/to/test.wav"
    
    stem_1 = separator.separate(test_audio_path)
    hash_1 = separator.get_hash(stem_1)
    
    stem_2 = separator.separate(test_audio_path)
    hash_2 = separator.get_hash(stem_2)
    
    assert hash_1 == hash_2, "PyTorch Demucs pipeline leaked non-determinism!"
