const lengthRange = document.getElementById("lengthRange");
const lengthVal = document.getElementById("lengthVal");
const tempoRange = document.getElementById("tempoRange");
const tempoVal = document.getElementById("tempoVal");
const styleSelect = document.getElementById("styleSelect");
const pianoRoll = document.getElementById("pianoRoll");
const vizStatus = document.getElementById("vizStatus");
const noteCount = document.getElementById("noteCount");
const playBtn = document.getElementById("playBtn");
const downloadBtn = document.getElementById("downloadBtn");

let currentSequence = null;
let audioCtx = null;
let isPlaying = false;
let stopRequested = false;

lengthRange.addEventListener("input", () => {
  lengthVal.textContent = lengthRange.value;
});

tempoRange.addEventListener("input", () => {
  tempoVal.textContent = tempoRange.value;
});

function midiToFreq(pitch) {
  return 440 * Math.pow(2, (pitch - 69) / 12);
}

function renderPianoRoll(notes) {
  pianoRoll.innerHTML = "";
  const minPitch = Math.min(...notes.map((n) => n.pitch)) - 2;
  const maxPitch = Math.max(...notes.map((n) => n.pitch)) + 2;
  const span = Math.max(1, maxPitch - minPitch);

  notes.forEach((note, idx) => {
    const bar = document.createElement("div");
    bar.className = "note-bar";
    bar.id = `note-${idx}`;
    const heightPct = 22 + ((note.pitch - minPitch) / span) * 76;
    bar.style.height = `${heightPct}%`;
    bar.textContent = note.name;
    bar.title = `${note.name} (${note.duration} beats)`;
    pianoRoll.appendChild(bar);
  });
}

async function generateMusic() {
  stopRequested = true;
  isPlaying = false;
  playBtn.textContent = "Play Preview";

  vizStatus.textContent = "Generating new sequence...";
  try {
    const res = await fetch("/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        style: styleSelect.value,
        length: Number(lengthRange.value),
        tempo: Number(tempoRange.value),
      }),
    });
    const data = await res.json();
    currentSequence = data;

    renderPianoRoll(data.notes);
    vizStatus.textContent = `Style: ${data.style.toUpperCase()} • ${data.tempo} BPM`;
    noteCount.textContent = `${data.length} notes`;
    playBtn.disabled = false;
    downloadBtn.disabled = false;
  } catch (err) {
    vizStatus.textContent = "Error generating music. Ensure Flask is running.";
  }
}

async function togglePlayback() {
  if (!currentSequence) return;

  if (isPlaying) {
    stopRequested = true;
    isPlaying = false;
    playBtn.textContent = "Play Preview";
    return;
  }

  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  }
  if (audioCtx.state === "suspended") {
    await audioCtx.resume();
  }

  isPlaying = true;
  stopRequested = false;
  playBtn.textContent = "Stop";

  const secondsPerBeat = 60 / currentSequence.tempo;

  for (let i = 0; i < currentSequence.notes.length; i++) {
    if (stopRequested) break;

    const note = currentSequence.notes[i];
    const bar = document.getElementById(`note-${i}`);
    if (bar) {
      bar.classList.add("active");
      bar.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
    }

    const durSec = note.duration * secondsPerBeat;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = currentSequence.style === "ambient" ? "sine" : "triangle";
    osc.frequency.value = midiToFreq(note.pitch);

    const now = audioCtx.currentTime;
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.exponentialRampToValueAtTime(0.22, now + 0.03);
    gain.gain.exponentialRampToValueAtTime(0.001, now + durSec);

    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(now);
    osc.stop(now + durSec + 0.02);

    await new Promise((r) => setTimeout(r, durSec * 1000));
    if (bar) bar.classList.remove("active");
  }

  isPlaying = false;
  playBtn.textContent = "Play Preview";
}

async function downloadMidi() {
  if (!currentSequence) return;
  const res = await fetch("/download-midi", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(currentSequence),
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `CodeAlpha_${currentSequence.style}_composition.mid`;
  a.click();
  URL.revokeObjectURL(url);
}