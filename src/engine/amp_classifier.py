import numpy as np

class AmpClassifier:
    """
    Classifies the core Amp Model required based on DSP metrics (Crest factor & clipping profile).
    """
    
    def __init__(self):
        # Database of FM3 Amp Models and their abstract characteristics
        # In Cygnus, different models have fundamentally different sag, clipping, and EQ bases.
        self.amp_database = [
            {"name": "Plexi 100W High", "ideal_crest": 4.5, "clipping": "asymmetrical", "id": 14},
            {"name": "Brit JM45", "ideal_crest": 5.2, "clipping": "soft", "id": 16},
            {"name": "USA IIC+ Lead", "ideal_crest": 2.8, "clipping": "hard", "id": 48},
            {"name": "Friedman HBE", "ideal_crest": 3.1, "clipping": "hard", "id": 75},
            {"name": "Fender Twin Reverb", "ideal_crest": 8.5, "clipping": "clean", "id": 3},
            {"name": "Recto2 Orange Modern", "ideal_crest": 2.5, "clipping": "hard", "id": 56}
        ]
        
    def predict_amp_model(self, crest_factor: float, envelope_metrics: dict) -> dict:
        """
        Takes the calculated Crest Factor (dynamic range measure) and predicts
        which base amp model mathematically aligns best before EQ matching.
        """
        # If the crest factor is extremely high, it's a completely clean, uncompressed signal
        if crest_factor > 7.0:
            return self._find_model_by_name("Fender Twin Reverb")
        
        # If the crest factor is extremely low, it's heavily compressed high gain
        if crest_factor < 3.0:
            # Differentiate between modern tight (IIC+) and loose (Rectifier) using envelope
            # In a full model, we'd use 'max_envelope' attack speed. For POC, default to IIC+
            return self._find_model_by_name("USA IIC+ Lead")
            
        # Medium compression (Classic Rock/Crunch)
        if 4.0 <= crest_factor <= 6.0:
            return self._find_model_by_name("Plexi 100W High")
            
        # Hard Rock (Modded Marshall)
        if 3.0 <= crest_factor < 4.0:
            return self._find_model_by_name("Friedman HBE")
            
        # Fallback
        return self._find_model_by_name("Brit JM45")
        
    def _find_model_by_name(self, name: str) -> dict:
        for amp in self.amp_database:
            if amp["name"] == name:
                return amp
        return self.amp_database[0]
