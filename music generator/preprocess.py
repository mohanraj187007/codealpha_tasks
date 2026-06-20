"""
preprocess.py - Extract notes/chords from MIDI files and build
                 sequence-to-index mappings for LSTM training.
"""

import os
import glob
import numpy as np
from music21 import converter, instrument, note, chord

from utils import (
    DATASET_DIR, NOTES_PKL, MAPPINGS_PKL,
    ensure_dirs, logger, save_pickle, save_status
)

SEQUENCE_LENGTH = 50   # How many notes feed the model per training window


def extract_notes(midi_path: str) -> list:
    """Return a list of note/chord string tokens parsed from one MIDI file."""
    tokens = []
    try:
        midi = converter.parse(midi_path)
        parts = instrument.partitionByInstrument(midi)
        notes_to_parse = parts.parts[0].recurse() if parts else midi.flat.notes

        for element in notes_to_parse:
            if isinstance(element, note.Note):
                tokens.append(str(element.pitch))
            elif isinstance(element, chord.Chord):
                # Represent a chord as dot-separated, sorted pitch-class integers
                # (music21's "normal order"), e.g. "0.4.7".
                tokens.append(".".join(str(n) for n in sorted(element.normalOrder)))
    except Exception as e:
        logger.error("Error parsing %s: %s", midi_path, e)
    return tokens


def preprocess():
    """
    1. Walk dataset/ and extract every note/chord token.
    2. Build note→int and int→note vocabulary mappings.
    3. Build sliding-window input/output numpy arrays.
    4. Persist notes.pkl and mappings.pkl to disk.

    Returns (network_input, network_output, n_vocab, mappings_dict).
    Raises FileNotFoundError if no MIDI files are present, or ValueError
    if not enough notes were extracted to build a single training sequence.
    """
    ensure_dirs()
    save_status("preprocess", "Scanning MIDI files…", 5)

    midi_files = glob.glob(os.path.join(DATASET_DIR, "*.mid"))
    if not midi_files:
        msg = f"No MIDI files found in {DATASET_DIR}. Run create_dataset first."
        logger.error(msg)
        save_status("preprocess", msg, 0, error=True)
        raise FileNotFoundError(msg)

    all_notes = []
    for i, path in enumerate(midi_files, start=1):
        tokens = extract_notes(path)
        all_notes.extend(tokens)
        progress = int((i / len(midi_files)) * 40)
        save_status("preprocess", f"Parsed {os.path.basename(path)}", progress)
        logger.info("Extracted %d tokens from %s", len(tokens), path)

    if len(all_notes) <= SEQUENCE_LENGTH:
        msg = (f"Only {len(all_notes)} notes extracted, need more than "
               f"{SEQUENCE_LENGTH} to build training sequences. "
               "Add more/longer MIDI files to the dataset.")
        logger.error(msg)
        save_status("preprocess", msg, 0, error=True)
        raise ValueError(msg)

    save_status("preprocess", "Building vocabulary mappings…", 50)

    unique_notes = sorted(set(all_notes))
    n_vocab = len(unique_notes)
    note_to_int = {n: i for i, n in enumerate(unique_notes)}
    int_to_note = {i: n for i, n in enumerate(unique_notes)}

    logger.info("Vocabulary size: %d unique tokens, %d total tokens",
                n_vocab, len(all_notes))

    # ── Build sliding-window sequences ────────────────────────────────────────
    save_status("preprocess", "Building training sequences…", 65)

    network_input = []
    network_output = []

    for i in range(len(all_notes) - SEQUENCE_LENGTH):
        seq_in = all_notes[i: i + SEQUENCE_LENGTH]
        seq_out = all_notes[i + SEQUENCE_LENGTH]
        network_input.append([note_to_int[n] for n in seq_in])
        network_output.append(note_to_int[seq_out])

    n_patterns = len(network_input)
    logger.info("Generated %d training patterns.", n_patterns)

    # Reshape to (samples, time_steps, features) and normalise to [0, 1].
    network_input = np.reshape(network_input, (n_patterns, SEQUENCE_LENGTH, 1))
    network_input = network_input / float(n_vocab)

    # One-hot encode the output targets.
    from tensorflow.keras.utils import to_categorical
    network_output = to_categorical(network_output, num_classes=n_vocab)

    # ── Persist artefacts ────────────────────────────────────────────────────
    save_status("preprocess", "Saving preprocessing artefacts…", 85)

    save_pickle(all_notes, NOTES_PKL)
    mappings = {
        "note_to_int": note_to_int,
        "int_to_note": int_to_note,
        "n_vocab":     n_vocab,
        "seq_length":  SEQUENCE_LENGTH,
    }
    save_pickle(mappings, MAPPINGS_PKL)

    save_status("preprocess", "Preprocessing complete.", 100, done=True)
    logger.info("Preprocessing done. Input shape: %s, Output shape: %s",
                network_input.shape, network_output.shape)

    return network_input, network_output, n_vocab, mappings


if __name__ == "__main__":
    X, y, vocab, _ = preprocess()
    print(f"Input shape : {X.shape}")
    print(f"Output shape: {y.shape}")
    print(f"Vocab size  : {vocab}")