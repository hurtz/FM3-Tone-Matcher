import numpy as np
import scipy.signal

class ParametricEQCalculator:
    """
    Calculates the 5 Parametric EQ (PEQ) target nodes required to match 
    a calculated delta curve on the Fractal FM3.
    """
    
    def __init__(self):
        # FM3 PEQ defaults
        self.max_bands = 5
        self.freq_range = (20.0, 20000.0)
        self.gain_range_db = (-12.0, 12.0)
        self.q_range = (0.1, 10.0)

    def calculate_peq_nodes(self, target_psd: np.ndarray, freqs: np.ndarray) -> list:
        """
        Takes the raw Power Spectral Density curve of the target stem and finds
        the 5 most dominant frequency bands that require adjustment.
        
        Currently assumes a flat baseline. In 'Phase 2', this will accept a 
        'baseline_psd' from the predicted Amp Model to calculate a true Delta.
        """
        # 1. Ensure strictly positive values before smoothing to avoid mathematical domain errors in log10
        safe_psd = np.clip(target_psd, a_min=1e-12, a_max=None)
        
        # 2. Smooth the raw PSD to prevent finding microscopic noise spikes
        smoothed_psd = scipy.signal.savgol_filter(safe_psd, window_length=51, polyorder=3)
        # Ensure smoothing didn't dip below zero again
        smoothed_psd = np.clip(smoothed_psd, a_min=1e-12, a_max=None)
        
        # 3. Convert raw Power to Decibels (dB) for human-readable gain matching
        psd_db = 10 * np.log10(smoothed_psd) 
        
        # Normalize dB curve so the average energy sits around 0dB (Flat)
        normalized_db = psd_db - np.mean(psd_db)

        # 4. Find the most extreme peaks and valleys (the spots that need EQ most)
        # Find local maxima (peaks)
        peaks, _ = scipy.signal.find_peaks(normalized_db, distance=20, prominence=1.0)
        # Find local minima (valleys) by searching for peaks in the inverted signal
        valleys, _ = scipy.signal.find_peaks(-normalized_db, distance=20, prominence=1.0)
        
        # Combine all points of interest
        all_extrema_indices = np.concatenate([peaks, valleys])
        
        if len(all_extrema_indices) == 0:
            return self._get_flat_eq()

        # 5. Score them by absolute severity (how far they deviate from 0dB)
        severities = np.abs(normalized_db[all_extrema_indices])
        
        # Sort indices by severity (descending)
        sorted_extrema = all_extrema_indices[np.argsort(severities)[::-1]]
        
        # 6. Extract the top 5 most severe EQ points
        top_5_indices = sorted_extrema[:self.max_bands]
        
        # Create the FM3 node representations
        peq_nodes = []
        for idx in np.sort(top_5_indices): # Sort by frequency low to high
            freq = float(freqs[idx])
            
            # Constrain frequency to FM3 bounds
            freq = max(self.freq_range[0], min(self.freq_range[1], freq))
            
            # Constrain gain to FM3 limits (-12 to +12 dB)
            raw_gain = normalized_db[idx]
            gain = max(self.gain_range_db[0], min(self.gain_range_db[1], float(raw_gain)))
            
            # Calculate an approximate Q (width). 
            # In a full release, we'd do a curve_fit via scipy.optimize.
            # For iteration 1, we assign a narrower Q to higher frequencies and wider to low.
            q_val = 1.0 + (freq / 5000)
            q_val = max(self.q_range[0], min(self.q_range[1], q_val))
            
            peq_nodes.append({
                "frequency": round(freq, 1),
                "gain": round(gain, 2),
                "q": round(q_val, 2)
            })
            
        # If we found less than 5 peaks, fill the rest with flat points
        while len(peq_nodes) < self.max_bands:
            peq_nodes.append({"frequency": 1000.0, "gain": 0.0, "q": 1.0})
            
        return peq_nodes

    def _get_flat_eq(self) -> list:
        return [
            {"frequency": 100.0, "gain": 0.0, "q": 1.0},
            {"frequency": 250.0, "gain": 0.0, "q": 1.0},
            {"frequency": 750.0, "gain": 0.0, "q": 1.0},
            {"frequency": 2500.0, "gain": 0.0, "q": 1.0},
            {"frequency": 8000.0, "gain": 0.0, "q": 1.0}
        ]
