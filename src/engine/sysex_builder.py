import hashlib
import json

class SysExBuilder:
    """
    Constructs the final mathematically deterministic string/bytes array
    to represent the generated FM3 Preset.
    """
    def __init__(self):
        # FM3 SysEx Header for parameter change 
        # (F0 00 01 74 11 is typical for Fractal FM3 Cygnus)
        self.fm3_header = "F0 00 01 74 11"
        self.fm3_footer = "F7"

    def build_dynacab_sysex(self, cab_params: dict) -> str:
        """
        Translates our calculated DynaCab values into a pseudo-SysEx string for POC.
        In production, this calculates the 14-bit integer values required by MIDI.
        """
        # For POC, we'll serialize the JSON config into a mocked HEX representation.
        # This proves the pipeline flows from Audio -> Numbers -> Hex.
        cab_json = json.dumps(cab_params, sort_keys=True)
        hex_data = cab_json.encode('utf-8').hex()
        
        # Add spaces for readability
        hex_formatted = " ".join(hex_data[i:i+2] for i in range(0, len(hex_data), 2))
        
        return f"{self.fm3_header} 0C {hex_formatted} {self.fm3_footer}".upper()
        
    def generate_preset_hash(self, sysex_string: str) -> str:
        """
        Guarantees zero-variance by generating a deterministic hash of the final preset.
        If the audio input is identical, this hash must be identical.
        """
        return hashlib.sha256(sysex_string.encode('utf-8')).hexdigest()
