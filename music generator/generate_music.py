"""
generate_music.py - Load the trained LSTM model and generate new notes,
                     then write them out to generated_music.mid.
"""

import os
import random
import numpy as np
from music21 import instrument, note, chord, stream

from utils import (
    MODEL_PATH, GENERATED_MIDI, NOTES_PKL, MAPPINGS_PKL,
    logger, save_status, load_pickle, model_exists, ensure_dirs
)

NUM_NOTES   = 200   # Default number of notes to generate
TEMPERATURE = 1.0   # Default sampling temperature (higher = more random)


def sample_with_temperature(predictions: np.ndarray, temperature: float = 1.0) -> int:
    """Sample an index from a probability distribution with temperature scaling.
    Lower temperature => more confident / repetitive; higher => more random."""
    temperature = max(1e-3, float(temperature))  # avoid divide-by-zero
    predictions = np.asarray(predictions).astype("float64")
    predictions = np.log(predictions + 1e-8) / temperature
    exp_preds = np.exp(predictions)
    predictions = exp_preds / np.sum(exp_preds)
    # np.random.choice requires probabilities to sum to (very close to) 1.
    predictions = predictions / predictions.sum()
    return int(np.random.choice(len(predictions), p=predictions))


def generate(num_notes: int = NUM_NOTES, temperature: float = TEMPERATURE) -> str:
    """
    Generate music using the saved model.

    Returns the absolute path to the generated MIDI file.
    Raises FileNotFoundError if the model or preprocessing artefacts are missing.
    """
    ensure_dirs()

    # ── Guard: model must exist ───────────────────────────────────────────────
    if not model_exists():
        msg = f"No trained model found at {MODEL_PATH}. Please train first."
        logger.error(msg)
        save_status("generation", msg, 0, error=True)
        raise FileNotFoundError(msg)

    save_status("generation", "Loading model and vocabulary…", 5)

    # ── Load model ────────────────────────────────────────────────────────────
    import tensorflow as tf
    model = tf.keras.models.load_model(MODEL_PATH)
    logger.info("Model loaded from %s", MODEL_PATH)

    # ── Load preprocessing artefacts ─────────────────────────────────────────
    if not os.path.isfile(NOTES_PKL) or not os.path.isfile(MAPPINGS_PKL):
        msg = ("Preprocessing artefacts (notes.pkl / mappings.pkl) missing. "
               "Run training first so they get regenerated.")
        logger.error(msg)
        save_status("generation", msg, 0, error=True)
        raise FileNotFoundError(msg)

    all_notes = load_pickle(NOTES_PKL)
    mappings = load_pickle(MAPPINGS_PKL)

    note_to_int = mappings["note_to_int"]
    int_to_note = mappings["int_to_note"]
    n_vocab = mappings["n_vocab"]
    seq_length = mappings["seq_length"]

    if len(all_notes) <= seq_length:
        msg = "Not enough historical notes to seed generation. Retrain on a larger dataset."
        save_status("generation", msg, 0, error=True)
        raise ValueError(msg)

    # Guard against a stale model/vocabulary mismatch (e.g. notes.pkl or
    # mappings.pkl regenerated after the model was trained on a different
    # vocabulary size). The model's output layer width must equal n_vocab.
    model_output_dim = model.output_shape[-1]
    if model_output_dim != n_vocab:
        msg = (f"Model output size ({model_output_dim}) does not match the "
               f"current vocabulary size ({n_vocab}). The model and "
               "preprocessing artefacts are out of sync — please retrain.")
        logger.error(msg)
        save_status("generation", msg, 0, error=True)
        raise ValueError(msg)

    save_status("generation", "Generating notes…", 10)

    # ── Pick a random seed sequence from the training data ──────────────────
    start_idx = random.randint(0, len(all_notes) - seq_length - 1)
    seed_notes = all_notes[start_idx: start_idx + seq_length]
    pattern = [note_to_int[n] for n in seed_notes]

    generated_tokens = []

    for i in range(num_notes):
        # Prepare model input: shape (1, seq_length, 1), normalised to [0, 1].
        input_arr = np.reshape(pattern, (1, len(pattern), 1)) / float(n_vocab)
        preds = model.predict(input_arr, verbose=0)[0]
        idx = sample_with_temperature(preds, temperature)
        # Defensive clamp: idx should always be < n_vocab given preds has
        # exactly n_vocab entries, but guard against any edge-case mismatch
        # rather than letting a single bad sample kill the whole run.
        idx = max(0, min(idx, n_vocab - 1))
        generated_tokens.append(int_to_note[idx])

        # Slide the window forward by one step.
        pattern.append(idx)
        pattern = pattern[1:]

        if (i + 1) % 20 == 0 or (i + 1) == num_notes:
            progress = 10 + int(((i + 1) / num_notes) * 75)
            save_status("generation", f"Generated {i + 1}/{num_notes} notes…", progress)

    # ── Convert generated tokens → a music21 stream ──────────────────────────
    save_status("generation", "Converting to MIDI…", 88)
    output_notes = []
    offset = 0.0

    for token in generated_tokens:
        if "." in token or token.isdigit():
            # It's a chord, encoded as dot-separated pitch-class integers.
            notes_in_chord = token.split(".")
            chord_notes = []
            for n_int in notes_in_chord:
                try:
                    new_note = note.Note(int(n_int))
                    new_note.storedInstrument = instrument.Piano()
                    chord_notes.append(new_note)
                except Exception:
                    pass  # Skip any malformed pitch-class value silently.
            if chord_notes:
                new_chord = chord.Chord(chord_notes)
                new_chord.offset = offset
                new_chord.quarterLength = 0.5
                output_notes.append(new_chord)
        else:
            # Regular pitched note, e.g. "C4".
            try:
                new_note = note.Note(token)
                new_note.offset = offset
                new_note.quarterLength = 0.5
                new_note.storedInstrument = instrument.Piano()
                output_notes.append(new_note)
            except Exception:
                pass  # Skip any unrecognised token silently.

        offset += 0.5  # Uniform 8th-note grid.

    if not output_notes:
        msg = "No valid notes were generated; output stream would be empty."
        save_status("generation", msg, 0, error=True)
        raise ValueError(msg)

    midi_stream = stream.Stream(output_notes)

    # ── Write MIDI to disk ────────────────────────────────────────────────────
    midi_stream.write("midi", fp=GENERATED_MIDI)
    logger.info("Generated MIDI written to %s", GENERATED_MIDI)
    save_status("generation",
                 f"Music generated! {len(generated_tokens)} notes saved.",
                 100, done=True)

    return GENERATED_MIDI


if __name__ == "__main__":
    path = generate()
    print(f"Generated MIDI saved to: {path}")