import os
import sys

# Append src to path so we can import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from core_dsp.separator import DeterministicSeparator
from core_dsp.analyzer import SignalAnalyzer
from engine.cabinet_modeler import DynaCabModeler
from engine.sysex_builder import SysExBuilder
from engine.amp_classifier import AmpClassifier

def run_batch_presets():
    print("====================================")
    print("TONE WORKFLOW: Batch Preset Generator")
    print("====================================")
    
    separator = DeterministicSeparator()
    analyzer = SignalAnalyzer()
    cab_modeler = DynaCabModeler()
    amp_classifier = AmpClassifier()
    sysex_builder = SysExBuilder()
    
    audio_dir = os.path.join(os.path.dirname(__file__), 'examples', 'audio')
    preset_dir = os.path.join(os.path.dirname(__file__), 'examples', 'presets')
    
    for filename in sorted(os.listdir(audio_dir)):
        if not filename.endswith('.wav'):
            continue
            
        print(f"\nProcessing: {filename}")
        audio_path = os.path.join(audio_dir, filename)
        
        # 1. Separate
        guitar_stem = separator.separate(audio_path)
        
        # 2. Analyze
        freqs, psd_curve = analyzer.calculate_psd(guitar_stem)
        crest = analyzer.calculate_crest_factor(guitar_stem)
        envelope = analyzer.extract_envelope_features(guitar_stem)
        
        # 3. Translate
        amp_model = amp_classifier.predict_amp_model(crest, envelope)
        cab_params = cab_modeler.get_dynacab_parameters(psd_curve)
        
        # 4. Build SysEx
        sysex = sysex_builder.build_dynacab_sysex(cab_params)
        preset_hash = sysex_builder.generate_preset_hash(sysex)
        
        # 5. Write to .syx file (using explicit binary mapping for POC)
        # Note: A real .syx file is raw bytes. We are writing the hex string to a text
        # file here just so the user can see the exact F0...F7 structure, and a mock
        # .syx binary file to prove out the pipeline.
        preset_name = filename.replace('.wav', '')
        
        text_out = os.path.join(preset_dir, f"{preset_name}_data.txt")
        with open(text_out, 'w') as f:
            f.write(f"Target: {preset_name}\n")
            f.write(f"Predicted Amp: {amp_model['name']} (ID: {amp_model['id']})\n")
            f.write(f"DynaCab Distance: {cab_params['distance_cm']}\n")
            f.write(f"DynaCab Position: {cab_params['position_radial']}\n")
            f.write(f"DynaCab Angle: {cab_params['angle_degrees']}\n")
            f.write(f"SysEx Hash: {preset_hash}\n\n")
            f.write(f"Raw SysEx String:\n{sysex}")
            
        # Write mock binary .syx
        bin_out = os.path.join(preset_dir, f"{preset_name}.syx")
        clean_hex = sysex.replace('F0', '').replace('F7', '').strip()
        byte_list = [int(b, 16) for b in clean_hex.split()]
        with open(bin_out, 'wb') as f:
            # Re-add F0 and F7 natively
            f.write(bytes([0xF0] + byte_list + [0xF7]))
            
        print(f" -> Success: {amp_model['name']} mapped. Preset saved.")

if __name__ == "__main__":
    run_batch_presets()
