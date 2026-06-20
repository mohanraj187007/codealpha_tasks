"""
create_dataset.py - Generate 10 unique MIDI melody files using music21.
Each file uses a distinct key, tempo, and rhythmic pattern so the model
has varied training material.
"""

import os
from music21 import stream, note, chord, tempo, meter, key, interval

from utils import DATASET_DIR, ensure_dirs, logger, save_status

# ─── Ten distinct melodic configurations ─────────────────────────────────────
MELODIES = [
    {
        "name":    "melody_01_cmajor.mid",
        "key":     "C",
        "mode":    "major",
        "bpm":     120,
        "pitches": ["C4", "E4", "G4", "A4", "B4", "G4", "E4", "D4",
                    "C4", "E4", "F4", "G4", "A4", "G4", "F4", "E4"],
    },
    {
        "name":    "melody_02_aminor.mid",
        "key":     "A",
        "mode":    "minor",
        "bpm":     100,
        "pitches": ["A3", "C4", "E4", "G4", "A4", "G4", "E4", "C4",
                    "A3", "B3", "C4", "D4", "E4", "C4", "A3", "G3"],
    },
    {
        "name":    "melody_03_gmajor.mid",
        "key":     "G",
        "mode":    "major",
        "bpm":     140,
        "pitches": ["G4", "A4", "B4", "C5", "D5", "B4", "A4", "G4",
                    "G4", "F#4", "E4", "D4", "C4", "D4", "E4", "G4"],
    },
    {
        "name":    "melody_04_dminor.mid",
        "key":     "D",
        "mode":    "minor",
        "bpm":     90,
        "pitches": ["D4", "F4", "A4", "C5", "D5", "C5", "A4", "F4",
                    "D4", "E4", "F4", "G4", "A4", "G4", "F4", "D4"],
    },
    {
        "name":    "melody_05_fmajor.mid",
        "key":     "F",
        "mode":    "major",
        "bpm":     110,
        "pitches": ["F4", "G4", "A4", "Bb4", "C5", "A4", "G4", "F4",
                    "F4", "E4", "D4", "C4", "D4", "E4", "F4", "G4"],
    },
    {
        "name":    "melody_06_eminor.mid",
        "key":     "E",
        "mode":    "minor",
        "bpm":     130,
        "pitches": ["E4", "G4", "B4", "D5", "E5", "D5", "B4", "G4",
                    "E4", "F#4", "G4", "A4", "B4", "A4", "G4", "E4"],
    },
    {
        "name":    "melody_07_bbmajor.mid",
        "key":     "Bb",
        "mode":    "major",
        "bpm":     108,
        "pitches": ["Bb3", "C4", "D4", "Eb4", "F4", "D4", "C4", "Bb3",
                    "Bb3", "A3", "G3", "F3", "G3", "A3", "Bb3", "C4"],
    },
    {
        "name":    "melody_08_bminor.mid",
        "key":     "B",
        "mode":    "minor",
        "bpm":     95,
        "pitches": ["B3", "D4", "F#4", "A4", "B4", "A4", "F#4", "D4",
                    "B3", "C#4", "D4", "E4", "F#4", "E4", "D4", "B3"],
    },
    {
        "name":    "melody_09_dmajor.mid",
        "key":     "D",
        "mode":    "major",
        "bpm":     125,
        "pitches": ["D4", "E4", "F#4", "G4", "A4", "F#4", "E4", "D4",
                    "D4", "C#4", "B3", "A3", "B3", "C#4", "D4", "E4"],
    },
    {
        "name":    "melody_10_gminor.mid",
        "key":     "G",
        "mode":    "minor",
        "bpm":     115,
        "pitches": ["G3", "Bb3", "D4", "F4", "G4", "F4", "D4", "Bb3",
                    "G3", "A3", "Bb3", "C4", "D4", "C4", "Bb3", "G3"],
    },
]

# Note durations (in quarter-note lengths) used to add rhythmic variety.
DURATIONS = [0.5, 0.5, 1.0, 1.0, 0.5, 1.5, 0.5, 1.0,
             1.0, 0.5, 0.5, 1.0, 1.5, 0.5, 1.0, 1.0]


def build_midi(cfg: dict, output_path: str):
    """Build a single MIDI file from a melody config dict and write it to disk."""
    s = stream.Score()
    part = stream.Part()

    # Metadata: time signature, tempo, key signature.
    part.append(meter.TimeSignature("4/4"))
    part.append(tempo.MetronomeMark(number=cfg["bpm"]))
    part.append(key.Key(cfg["key"], cfg["mode"]))

    pitches = cfg["pitches"]
    durations = DURATIONS[:len(pitches)]

    for i, (p, d) in enumerate(zip(pitches, durations)):
        # Every 4th note becomes a two-note chord for harmonic variety.
        if i % 4 == 3:
            try:
                n1 = note.Note(p)
                n1.quarterLength = d
                # Add the note a minor third above for a simple chord.
                n2 = n1.transpose(interval.Interval(3))
                c = chord.Chord([n1.pitch, n2.pitch])
                c.quarterLength = d
                part.append(c)
            except Exception as e:
                logger.warning("Chord build failed for %s, using single note: %s", p, e)
                n = note.Note(p)
                n.quarterLength = d
                part.append(n)
        else:
            n = note.Note(p)
            n.quarterLength = d
            part.append(n)

    s.append(part)
    s.write("midi", fp=output_path)


def create_dataset():
    """Generate all 10 MIDI files and save them to dataset/. Returns a list
    of filenames that were successfully created."""
    ensure_dirs()
    save_status("dataset", "Creating MIDI dataset…", 5)

    created = []
    progress = 0
    for i, cfg in enumerate(MELODIES, start=1):
        out_path = os.path.join(DATASET_DIR, cfg["name"])
        try:
            build_midi(cfg, out_path)
            created.append(cfg["name"])
            progress = int((i / len(MELODIES)) * 90)
            save_status("dataset", f"Created {cfg['name']}", progress)
            logger.info("Created MIDI: %s", out_path)
        except Exception as e:
            logger.error("Failed to create %s: %s", cfg["name"], e)
            save_status("dataset", f"Error creating {cfg['name']}: {e}",
                         progress, error=True)

    if created:
        save_status("dataset", f"Dataset ready — {len(created)} files created.",
                     100, done=True)
    else:
        save_status("dataset", "Dataset creation failed — no files created.",
                     0, error=True)

    logger.info("Dataset creation complete: %d files.", len(created))
    return created


if __name__ == "__main__":
    files = create_dataset()
    print(f"Created {len(files)} MIDI files in '{DATASET_DIR}'.")