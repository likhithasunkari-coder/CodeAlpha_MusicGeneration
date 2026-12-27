# CodeAlpha — AI Music Generator (Task 3)

An interactive **AI Music Generation Studio** built as **Task 3** of my **CodeAlpha Artificial Intelligence Internship**. The application uses a **Markov Chain sequence model** to learn note-to-note transitions across 8 musical style datasets, plays back melodies live in the browser via the Web Audio API, and exports valid **Standard MIDI (`.mid`)** files.

## Key Features
- **8 Musical Style Datasets:** Classical, Jazz, Ambient, Lo-Fi Chill, Blues, Cinematic, Synthwave, and Raga Yaman.
- **Markov Sequence Engine:** Order-2 N-gram transition matrix generating novel note sequences with style-aware rhythmic durations.
- **Real-Time Playback & Visualizer:** Animated piano-roll note visualizer synchronized with Web Audio API synthesis.
- **MIDI Export:** Generates and downloads valid `.mid` files in pure Python (`struct` + VLQ encoding).
- **Studio Console UI:** Warm espresso and brushed-amber hardware-inspired interface.

## Tech Stack
- **Backend:** Python, Flask, Pure-Python MIDI Generator
- **AI / Modeling:** Order-2 Markov Chain Sequence Model
- **Frontend:** HTML5, CSS3, JavaScript, Web Audio API

## Setup & Run Locally
```bash
git clone [https://github.com/likhithasunkari-coder/CodeAlpha_MusicGeneration.git](https://github.com/likhithasunkari-coder/CodeAlpha_MusicGeneration.git)
cd CodeAlpha_MusicGeneration
pip install flask
python app.py
