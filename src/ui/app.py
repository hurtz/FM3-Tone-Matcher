import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout, 
                             QWidget, QLabel, QFileDialog, QTextEdit)
from PyQt6.QtCore import Qt

# Import the Headless Engine components
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core_dsp.separator import DeterministicSeparator
from core_dsp.analyzer import SignalAnalyzer
from engine.cabinet_modeler import DynaCabModeler
from engine.sysex_builder import SysExBuilder
from engine.amp_classifier import AmpClassifier
from engine.peq_calculator import ParametricEQCalculator

class ToneWorkflowApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tone Workflow (M4 Pro Optimized)")
        self.setMinimumSize(600, 400)
        
        # UI Elements
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        self.title_label = QLabel("Tone Workflow: Cygnus Parameter Generator")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        self.layout.addWidget(self.title_label)
        
        self.load_btn = QPushButton("Load Target Audio (FLAC/WAV)")
        self.load_btn.clicked.connect(self.load_audio)
        self.layout.addWidget(self.load_btn)
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.layout.addWidget(self.log_output)
        
        # Engine Initialization (Lazy loading Demucs to save RAM until needed)
        self.separator = None
        self.analyzer = SignalAnalyzer()
        self.cab_modeler = DynaCabModeler()
        self.amp_classifier = AmpClassifier()
        self.peq_calc = ParametricEQCalculator()
        self.sysex_builder = SysExBuilder()

    def log(self, text: str):
        self.log_output.append(text)
        # Force update GUI
        QApplication.processEvents()

    def load_audio(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Target Audio", "", "Audio Files (*.flac *.wav)")
            
        if file_path:
            self.log(f"Loading '{os.path.basename(file_path)}'...")
            self.run_pipeline(file_path)

    def run_pipeline(self, audio_path: str):
        try:
            # 1. Separation
            if self.separator is None:
                self.log("Initializing AI Separation Model (Apple MPS)...")
                self.separator = DeterministicSeparator()
                
            self.log("Running Source Separation to isolate guitar stem...")
            guitar_stem = self.separator.separate(audio_path)
            
            # Hash check on raw isolated stem
            stem_hash = self.separator.get_hash(guitar_stem)
            self.log(f"-> Stem Hash: {stem_hash[:8]}... (Determinism Check)")
            
            # 2. Analysis
            self.log("Extracting PSD and Crest statistics...")
            freqs, psd_curve = self.analyzer.calculate_psd(guitar_stem)
            crest = self.analyzer.calculate_crest_factor(guitar_stem)
            
            # 3. Translation
            self.log("Calculating predicted Amp Model and Firmware 12.0+ DynaCab parameters...")
            amp_model = self.amp_classifier.predict_amp_model(crest, self.analyzer.extract_envelope_features(guitar_stem))
            cab_params = self.cab_modeler.get_dynacab_parameters(psd_curve)
            peq_nodes = self.peq_calc.calculate_peq_nodes(psd_curve, freqs)
            
            # 4. GUI Output Formatting (Manual Entry Pivot)
            self.log("\n=============================================")
            self.log("TONE WORKFLOW: MANUAL ENTRY PARAMETERS")
            self.log("=============================================\n")
            
            self.log("▶ AMP BLOCK (Amp 1)")
            self.log(f"  • Amp Type ID: {amp_model['id']} ({amp_model['name']})")
            # In a full release we'd calculate explicit drive/master values here too
            self.log(f"  • Target Crest Factor: {crest:.2f}\n")
            
            self.log("▶ CABINET BLOCK (Cab 1 - DynaCab Mode)")
            self.log(f"  • Distance: {cab_params['distance_cm']:.2f}")
            self.log(f"  • Position: {cab_params['position_radial']:.2f}")
            self.log(f"  • Angle:    {cab_params['angle_degrees']:.2f}\n")
            
            self.log("▶ PARAMETRIC EQ (PEQ 1)")
            for i, node in enumerate(peq_nodes):
                self.log(f"  • Band {i+1}: {node['frequency']} Hz | {node['gain']:+.2f} dB | Q: {node['q']:.2f}")
            self.log("")
            
            self.log("=============================================\n")
            self.log("STATUS: Please enter the above values manually into FM3-Edit.")

        except Exception as e:
            self.log(f"Error during pipeline execution: {str(e)}")

def main():
    app = QApplication(sys.argv)
    window = ToneWorkflowApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
