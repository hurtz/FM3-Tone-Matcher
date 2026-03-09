import numpy as np

class DynaCabModeler:
    """
    Translates DSP metrics into numerical DynaCab parameters (Firmware 12.0+).
    """
    def __init__(self):
        # Base representation of available DynaCabs for matching
        # In a full implementation, this would load a database of flattened PSD curves
        self.available_cabs = [
            {"id": 1, "name": "1x12 Black Magick", "bass_response": 0.4},
            {"id": 2, "name": "4x12 1960TV", "bass_response": 0.8},
            {"id": 3, "name": "4x12 Recto Traditional", "bass_response": 0.9},
            {"id": 4, "name": "2x12 Class A", "bass_response": 0.5}
        ]

    def calculate_distance(self, freqs: np.ndarray, psd: np.ndarray) -> float:
        """
        Calculates the explicit Distance parameter (0.00 to 10.00).
        If the target stem lacks low end, we increase Distance to roll off 
        the artificial proximity effect on the base IR.
        """
        # Simple heuristic for POC: Measure energy below ~200Hz
        low_end_idx = np.where(freqs < 200)[0]
        if len(low_end_idx) == 0:
            return 4.8 # Default safe distance
            
        low_end_energy = np.mean(psd[low_end_idx])
        
        # Inversely map low energy to distance. High energy in target = close mic (0.0).
        # Low energy in target = distant mic (e.g. 5.0).
        # Normalizing arbitrary PSD to a 0-10 scale for this POC.
        normalized_energy = min(max(low_end_energy * 100, 0), 1)
        distance = (1.0 - normalized_energy) * 10.0
        
        # Round to 1 decimal place as typical for Cygnus UI values (though sysEx has higher resolution)
        return float(round(distance, 1))

    def calculate_position(self, freqs: np.ndarray, psd: np.ndarray) -> float:
        """
        Calculates the explicit Position parameter (0.00 to 10.00).
        0.00 = Center of cone (Brightest, most high end).
        10.00 = Edge of cone (Warmest, least high end).
        """
        # Measure high end energy (e.g., above 3kHz)
        high_end_idx = np.where(freqs > 3000)[0]
        if len(high_end_idx) == 0:
            return 5.0 # Center of standard placement
            
        high_end_energy = np.mean(psd[high_end_idx])
        
        # High energy = 0 position. Low energy = 10 position.
        normalized_energy = min(max(high_end_energy * 100, 0), 1)
        position = (1.0 - normalized_energy) * 10.0
        
        return float(round(position, 1))

    def calculate_angle(self, freqs: np.ndarray, psd: np.ndarray) -> float:
        """
        Calculates the specific angle parameter (0-45+ degrees).
        Extremely harsh "fizz" above 6kHz warrants an off-axis angle.
        """
        fizz_area_idx = np.where(freqs > 6000)[0]
        if len(fizz_area_idx) == 0:
            return 0.0
            
        fizz_energy = np.mean(psd[fizz_area_idx])
        
        # If there's an unusually high spike in fizz, rotate 45 degrees.
        if fizz_energy > 0.5: # Arbitrary threshold for POC
            return 45.0
        return 0.0

    def get_dynacab_parameters(self, freqs: np.ndarray, psd: np.ndarray) -> dict:
        """
        Returns the calculated explicit numerical parameters for the FM3.
        """
        return {
            "distance_cm": self.calculate_distance(freqs, psd),
            "position_radial": self.calculate_position(freqs, psd),
            "angle_degrees": self.calculate_angle(freqs, psd)
        }
