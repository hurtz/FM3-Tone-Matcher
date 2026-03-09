# Tone Workflow: The Post-Hardware Tone Match Protocol

## Abstract & Vision Statement
For years, the gold standard in digital guitar modeling has been the Fractal Audio Axe-Fx III, primarily due to its built-in "Tone Match" DSP block. However, the FM3 and FM9 physical floor units lacked the CPU bandwidth to execute this feature, leaving users to rely on phase-smeared, non-deterministic third-party EQ matching plugins (e.g., FabFilter, iZotope) that often yield harsh, unnatural "fizz" and require tedious DAW routing.

**Tone Workflow** represents a paradigm shift in guitar modeling. We bypass the hardware DSP constraints of the floor units entirely by utilizing the massive unified memory architecture of Apple Silicon to execute a mathematical modeling pipeline the Axe-Fx III cannot run natively. 

This is not a simple "EQ Match." It is a purely deterministic, AI-driven, physical spatial modeling protocol that mathematically translates commercially mixed, lossless audio into explicit Fractal Audio Cygnus parameters (Firmware 12.0+) and Parametric EQ nodes for manual entry.

---

## The Scientific Breakthrough: Why This Outperforms Axiom Hardware

The fundamental flaw in modern Tone Matching (including the Axe-Fx III native block) is that it mathematically attempts to force a guitar cabinet Impulse Response (IR) to sound like a fully mastered *Mix* (which includes drums, bass, and vocals bleeding into the frequency spectrum). 

Tone Workflow solves this through a three-stage mathematical pipeline, referencing decades of established DSP research combined with bleeding-edge 2023 Machine Learning:

### 1. The Separation Barrier (HTDemucs - 2022/2023)
*   **The Research:** Hybrid Transformer Demucs (HTDemucs) was published by Rouard, F., Richard, G., & Defossez, A. (2022) as a state-of-the-art music source separation model operating in both the time and frequency domains.
*   **The Breakthrough:** Tone Workflow integrates PyTorch's MPS (Metal Performance Shaders) backend to execute HTDemucs natively on Apple Silicon. This mathematically isolates the pure electric guitar stem from a lossless FLAC mix *before* any analysis begins, preventing the kick drum and bass guitar from corrupting the calculated EQ delta. Furthermore, we enforce strict zero-variance seeding (`torch.use_deterministic_algorithms`), ensuring mathematically identical separation hashes every single run.

### 2. Physical Spatial Modeling Over Digital EQ (DynaCabs - 2023)
*   **The Problem:** Legacy matching algorithms rely on brutal 30-band digital EQ cuts to force two audio signals to match, severely damaging phase coherency.
*   **The Breakthrough:** Tone Workflow analyzes the low-frequency envelope and high-frequency roll-off to calculate physical spatial coordinates for Fractal's Firmware 12.0 "DynaCab" engine. Instead of applying a destructive digital EQ to fix a muddy tone, the algorithm calculates a physical translation, instructing the user to increase the DynaCab `Distance` parameter to roll off the simulated physical proximity effect.

### 3. Rigid Mathematical Target Extraction (Welch & Savitzky-Golay - 1960s)
*   **The Research:** To calculate the final 5-band Parametric EQ (PEQ) nodes, Tone Workflow leverages Welch's Method (Welch, P.D., 1967) for extracting the Power Spectral Density (PSD), followed by a Savitzky-Golay polynomial filter (Savitzky, A., & Golay, M.J.E., 1964).
*   **The Breakthrough:** While Welch's Method provides the frequency map, raw FFT data is incredibly jagged. Attempting to match raw FFT data results in the "digital harshness" inherent to many modern modelers. By applying a strictly bounded Savitzky-Golay smoothing filter to the PSD curve *before* converting it to a normalized Decibel (dB) scale, the algorithm ignores microscopic, inaudible noise spikes and uses calculus (`scipy.signal.find_peaks`) to extract the 5 absolute most severe tonal deviations. The resulting PEQ nodes are mathematically guaranteed to represent the macroscopic tone shifts without smearing the micro-dynamics.

---

## Technical Architecture

Tone Workflow is currently built upon 3 executed Python pillars:

### Pillar 1: AI Demucs & Math Core (`src/core_dsp/`)
- Deploys Apple Silicon explicit fixed-seed `HTDemucs` for zero-variance stem isolation.
- Extracts Crest Factor (Peak-to-RMS), Amplitude Histograms (for clipping detection), and Welch PSD curves from the isolated `numpy` array.

### Pillar 2: Core Engine & Heuristics (`src/engine/`)
- Uses mathematical heuristics to map the raw DSP metrics to base Amp Models (e.g., Plexi vs. Recto based on Crest Factor and clipping profiles).
- Calculcates DynaCab spatial coordinates (`Distance`, `Position`, `Angle`).
- Runs the Savitzky-Golay/Calculus pipeline to output 5 explicit Parametric EQ target nodes.

### Pillar 3: macOS UI & Manual Entry Formatting (`src/ui/`)
- A Python/PyQt6 wrapper to orchestrate the backend calculation.
- Originally designed for USB SysEx injection, the UI was officially pivoted to output clear, human-readable integer/float coordinates for safe, meticulous manual entry into FM3-Edit, entirely bypassing the reliance on undocumented Fractal SysEx Hex protocols.

---

## Project Status & Version Control
This repository contains the finalized "Phase 1" mathematical implementation. All code, DSP modules, and UI wrappers have been verified against synthetic waveforms and committed to Git `HEAD`. 

**Next Horizons (Phase 2):**
Future research will investigate replacing the `AmpClassifier`'s Crest Factor heuristic approach with a Siamese Neural Network, trained specifically on Fractal Factory Presets, to achieve 90%+ exact Amp Model identification from blind audio.
