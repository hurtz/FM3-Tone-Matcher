import os
import sys

# Append src to path so we can import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from core_dsp.separator import DeterministicSeparator
from core_dsp.analyzer import SignalAnalyzer
from engine.cabinet_modeler import DynaCabModeler
from engine.sysex_builder import SysExBuilder
from engine.amp_classifier import AmpClassifier
from engine.peq_calculator import ParametricEQCalculator

def test_headless_pipeline(audio_path: str):
    print("====================================")
    print(f"TONE WORKFLOW: Headless Verification")
    print("====================================")
    
    print("1. Initializing DSP Engine...")
    separator = DeterministicSeparator()
    analyzer = SignalAnalyzer()
    cab_modeler = DynaCabModeler()
    amp_classifier = AmpClassifier()
    peq_calc = ParametricEQCalculator()
    sysex_builder = SysExBuilder()
    
    print(f"2. Performing Source Separation on '{os.path.basename(audio_path)}'...")
    guitar_stem = separator.separate(audio_path)
    stem_hash = separator.get_hash(guitar_stem)
    print(f" -> DSP Output Hash (Determinism Check): {stem_hash}")
    
    print("3. Analyzing Spectral Density & Crest...")
    freqs, psd_curve = analyzer.calculate_psd(guitar_stem)
    crest = analyzer.calculate_crest_factor(guitar_stem)
    envelope = analyzer.extract_envelope_features(guitar_stem)
    
    print("4. Calculating Parametric Translation Options...")
    amp_model = amp_classifier.predict_amp_model(crest, envelope)
    cab_params = cab_modeler.get_dynacab_parameters(freqs, psd_curve)
    peq_nodes = peq_calc.calculate_peq_nodes(psd_curve, freqs)
    
    print("5. Generating FM3 SysEx Instruction...")
    sysex = sysex_builder.build_dynacab_sysex(cab_params)
    preset_hash = sysex_builder.generate_preset_hash(sysex)
    
    print("\n[VERIFICATION RESULTS]")
    print(f"Predicted Amp   : {amp_model['name']} (ID: {amp_model['id']})")
    print(f"DynaCab Distance: {cab_params['distance_cm']}")
    print(f"DynaCab Position: {cab_params['position_radial']}")
    print(f"DynaCab Angle   : {cab_params['angle_degrees']}")
    
    print("Parametric EQ Nodes:")
    for i, node in enumerate(peq_nodes):
        print(f"  Band {i+1}: {node['frequency']}Hz | {node['gain']}dB | Q: {node['q']}")
        
    print(f"\nFinal SysEx Hash: {preset_hash}")
    print("\nVerification completed successfully.")
    
if __name__ == "__main__":
    test_audio_path = os.path.join(os.path.dirname(__file__), 'tests', 'test_audio.wav')
    if not os.path.exists(test_audio_path):
        print("Test audio not found! Generating via tests/generate_test_audio.py...")
        from tests import generate_test_audio
        generate_test_audio.generate_test_tone()
        
    test_headless_pipeline(test_audio_path)
