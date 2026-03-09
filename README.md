# FM3 Tone Matcher (A Weekend AI Hack)

## What is this?
I play in a cover band and I needed a fast way to figure out what settings to plug into my Fractal FM3 to make it sound like the specific songs we're covering. The FM3 doesn't have the automated "Tone Match" block that the $2,500 Axe-Fx III does, so I hacked together some Python scripts and AI tools to do the math for me on my Mac.

I drop a FLAC file of a song into the app, it figures out the math, and it spits out the exact Amp, Cabinet (DynaCab), and Parametric EQ numbers I need to type into my FM3 screen to match the album tone so I can gig with it. That's literally it.

---

## How it Actually Works
Instead of using massive, phase-smearing digital EQ plugins inside a DAW to force my FM3 to sound like an MP3 that has drums and bass all over it, I used some open-source math to do it properly:

1. **The AI Stem Isolation:** It uses Facebook's open-source `HTDemucs` AI running on my Mac's M4 chip to perfectly slice the electric guitar out of the commercial FLAC mix. I don't analyze the drums or the bass—just the pure isolated guitar track.
2. **The Math (DSP):** Once I have the isolated guitar, the script uses 60-year-old math (Welch's Method for Frequency Analysis and Savitzky-Golay for smoothing out the noisy spikes) to figure out the exact shape of the tone.
3. **The Output (Manual Entry):** Based on the shape of that wave, it tells me:
   * **Amp Model:** What archetype to use (e.g. Mesa vs Marshall) based on how compressed the audio is.
   * **DynaCab Settings:** It calculates the physical `Distance` and `Position` for Firmware 12.0 DynaCabs.
   * **PEQ Nodes:** It tells me the 5 exact frequencies and dB boosts/cuts I need to put in my FM3's Parametric EQ block to match the record perfectly.

It just spits out text numbers. You read them off your computer screen, you turn the physical knobs on your FM3 to match, and you go play a show with an album-accurate tone.

---

## Running It Yourself
*(Assuming you already have Python and PyQt6 installed)*

1. Clone this repo.
2. Run `python src/ui/app.py`.
3. Drop in a `WAV` or `FLAC` file. 
4. Wait 10 seconds for it to separate the track and do the math.
5. Copy the numbers from the `Manual Entry Parameters` box into FM3-Edit.

**Note:** This is a deterministic script. It uses explicit PyTorch math seeds. If you feed it the exact same FLAC file twice, it will spit out the exact same FM3 PEQ numbers both times. It's an exact mathematical translation, not a random guessing game.
