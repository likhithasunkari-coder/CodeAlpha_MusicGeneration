from collections import defaultdict
import io
import random
import struct
from flask import Flask, jsonify, render_template, request, send_file

app = Flask(__name__)

SEED_CORPUS = {
    "classical": [
        [60, 64, 67, 72, 71, 67, 64, 62, 65, 69, 72, 71, 67, 62, 60],
        [60, 62, 64, 65, 67, 69, 67, 65, 64, 62, 60, 55, 60],
        [64, 67, 71, 76, 74, 72, 71, 69, 67, 64, 62, 64, 67],
        [57, 60, 64, 69, 67, 65, 64, 62, 60, 59, 57, 55, 57],
    ],
    "jazz": [
        [62, 65, 69, 72, 71, 67, 65, 64, 60, 64, 67, 71, 69, 65, 62],
        [60, 63, 67, 70, 69, 65, 63, 62, 58, 62, 65, 69, 67, 63, 60],
        [67, 70, 72, 74, 77, 74, 72, 70, 67, 65, 63, 60],
        [64, 67, 70, 74, 72, 69, 67, 65, 64, 62, 60, 58, 60],
    ],
    "ambient": [
        [60, 62, 64, 67, 69, 72, 69, 67, 64, 62, 60],
        [67, 69, 72, 74, 76, 74, 72, 69, 67, 64, 67],
        [57, 60, 62, 64, 67, 69, 67, 64, 62, 60, 57],
        [64, 67, 69, 72, 76, 72, 69, 67, 64, 62, 64],
    ],
    "lofi": [
        [57, 60, 64, 67, 65, 64, 62, 60, 59, 60, 64, 62, 57],
        [53, 57, 60, 64, 62, 60, 57, 55, 57, 60, 62, 59, 55],
        [60, 64, 67, 71, 69, 67, 64, 62, 60, 57, 60, 64],
        [55, 59, 62, 65, 64, 62, 60, 59, 57, 55, 57, 60],
    ],
    "blues": [
        [60, 63, 65, 66, 67, 70, 67, 66, 65, 63, 60, 58, 60],
        [58, 60, 63, 65, 66, 67, 65, 63, 60, 58, 55, 58, 60],
        [67, 70, 72, 70, 67, 66, 65, 63, 60, 63, 65, 67],
        [60, 63, 65, 67, 66, 65, 63, 60, 55, 58, 60],
    ],
    "cinematic": [
        [57, 60, 64, 69, 67, 64, 65, 69, 72, 71, 69, 64, 57],
        [50, 57, 62, 65, 64, 62, 60, 57, 53, 57, 60, 62],
        [52, 55, 59, 64, 67, 64, 62, 60, 59, 55, 52],
        [60, 67, 72, 74, 76, 74, 72, 67, 64, 62, 60],
    ],
    "synthwave": [
        [57, 57, 60, 64, 67, 64, 60, 57, 55, 55, 59, 62, 65, 62, 59, 55],
        [53, 53, 57, 60, 64, 60, 57, 53, 55, 55, 59, 62, 67, 62, 59, 55],
        [60, 64, 67, 72, 71, 67, 64, 60, 57, 60, 64, 69, 67, 64, 60],
        [64, 67, 71, 76, 71, 67, 64, 62, 65, 69, 74, 69, 65, 62],
    ],
    "raga": [
        # Yaman-inspired Lydian motifs (Sa Re Ga Ma# Pa Dha Ni Sa)
        [60, 62, 64, 66, 67, 69, 71, 72, 71, 69, 67, 66, 64, 62, 60],
        [64, 66, 67, 71, 69, 67, 66, 64, 62, 64, 66, 64, 62, 60],
        [67, 69, 71, 72, 74, 72, 71, 69, 67, 66, 64, 62, 60],
        [60, 64, 66, 69, 71, 69, 66, 64, 62, 59, 60],
    ],
}

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def midi_to_name(pitch):
  octave = (pitch // 12) - 1
  return f"{NOTE_NAMES[pitch % 12]}{octave}"


def build_markov_chain(sequences, order=2):
  transitions = defaultdict(list)
  for seq in sequences:
    if len(seq) <= order:
      continue
    for i in range(len(seq) - order):
      state = tuple(seq[i : i + order])
      next_note = seq[i + order]
      transitions[state].append(next_note)
  return transitions


def generate_sequence(style="classical", length=24, order=2, tempo=120):
  sequences = SEED_CORPUS.get(style, SEED_CORPUS["classical"])
  chain = build_markov_chain(sequences, order=order)

  start_seq = random.choice(sequences)
  state = tuple(start_seq[:order])
  result_pitches = list(state)

  for _ in range(length - order):
    candidates = chain.get(state)
    if not candidates:
      state = random.choice(list(chain.keys()))
      candidates = chain[state]
    next_pitch = random.choice(candidates)
    result_pitches.append(next_pitch)
    state = tuple(result_pitches[-order:])

  durations_by_style = {
      "ambient": [1.0, 1.5, 2.0],
      "cinematic": [1.0, 1.0, 1.5, 2.0],
      "synthwave": [0.5, 0.5, 0.5, 1.0],
      "lofi": [0.5, 1.0, 1.0, 1.5],
  }
  durations_pool = durations_by_style.get(style, [0.5, 0.5, 1.0, 1.0, 1.5])

  notes = [
      {
          "pitch": pitch,
          "name": midi_to_name(pitch),
          "duration": random.choice(durations_pool),
      }
      for pitch in result_pitches
  ]

  return {
      "style": style,
      "tempo": tempo,
      "length": len(notes),
      "notes": notes,
  }


def write_vlq(value):
  bytes_out = [value & 0x7F]
  value >>= 7
  while value > 0:
    bytes_out.insert(0, (value & 0x7F) | 0x80)
    value >>= 7
  return bytes(bytes_out)


def create_midi_bytes(notes, tempo=120):
  ticks_per_beat = 480
  microseconds_per_beat = int(60_000_000 / tempo)

  track_data = bytearray()
  track_data += b"\x00\xff\x51\x03" + microseconds_per_beat.to_bytes(3, "big")
  track_data += b"\x00\xc0\x00"

  for note in notes:
    pitch = max(0, min(127, int(note["pitch"])))
    duration_ticks = max(1, int(float(note["duration"]) * ticks_per_beat))
    track_data += write_vlq(0) + bytes([0x90, pitch, 90])
    track_data += write_vlq(duration_ticks) + bytes([0x80, pitch, 0])

  track_data += b"\x00\xff\x2f\x00"
  header = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ticks_per_beat)
  track_chunk = b"MTrk" + struct.pack(">I", len(track_data)) + bytes(track_data)
  return header + track_chunk


@app.route("/")
def index():
  return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
  data = request.get_json() or {}
  style = data.get("style", "classical").lower()
  length = max(8, min(64, int(data.get("length", 24))))
  tempo = max(60, min(180, int(data.get("tempo", 120))))
  return jsonify(generate_sequence(style=style, length=length, tempo=tempo))


@app.route("/download-midi", methods=["POST"])
def download_midi():
  data = request.get_json() or {}
  notes = data.get("notes", [])
  tempo = max(60, min(180, int(data.get("tempo", 120))))
  style = data.get("style", "melody")

  if not notes:
    return jsonify({"error": "No notes provided."}), 400

  midi_bytes = create_midi_bytes(notes, tempo=tempo)
  return send_file(
      io.BytesIO(midi_bytes),
      mimetype="audio/midi",
      as_attachment=True,
      download_name=f"CodeAlpha_{style}_composition.mid",
  )


if __name__ == "__main__":
  app.run(debug=True, port=5002)