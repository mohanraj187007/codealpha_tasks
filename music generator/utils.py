"""
utils.py - Shared utility functions and path management.

Centralises every filesystem path used across the project so that
all scripts (Flask app, preprocessing, training, generation) agree
on exactly where things live. All paths are ABSOLUTE, derived from
the location of this file, so the project works no matter what the
current working directory is when a script gets run.
"""

import os
import json
import pickle
import logging

# ─── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ─── Absolute base directory (the folder that contains this file) ────────────
# Using os.path.abspath + os.path.dirname guarantees this resolves correctly
# regardless of where the script is launched from (VS Code, terminal, etc.)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─── Well-known paths (all absolute) ─────────────────────────────────────────
DATASET_DIR    = os.path.join(BASE_DIR, "dataset")
STATIC_DIR     = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR  = os.path.join(BASE_DIR, "templates")
MODEL_PATH     = os.path.join(BASE_DIR, "model.h5")
GENERATED_MIDI = os.path.join(BASE_DIR, "generated_music.mid")
NOTES_PKL      = os.path.join(BASE_DIR, "notes.pkl")
MAPPINGS_PKL   = os.path.join(BASE_DIR, "mappings.pkl")
STATUS_JSON    = os.path.join(BASE_DIR, "status.json")


def ensure_dirs():
    """Create every required directory if it doesn't already exist."""
    for d in [
        DATASET_DIR,
        STATIC_DIR,
        os.path.join(STATIC_DIR, "css"),
        os.path.join(STATIC_DIR, "js"),
        os.path.join(STATIC_DIR, "images"),
        TEMPLATES_DIR,
    ]:
        os.makedirs(d, exist_ok=True)
    logger.info("Directory structure verified at %s", BASE_DIR)


def save_status(stage: str, message: str, progress: int = 0,
                 done: bool = False, error: bool = False):
    """Write the current pipeline status to a JSON file so the
    frontend can poll it via /api/status."""
    data = {
        "stage":    stage,
        "message":  message,
        "progress": max(0, min(100, progress)),
        "done":     done,
        "error":    error,
    }
    try:
        with open(STATUS_JSON, "w") as f:
            json.dump(data, f)
    except Exception as e:
        logger.error("Could not write status file: %s", e)


def load_status() -> dict:
    """Read the most-recent status, or return a default idle status
    if the file doesn't exist yet (e.g. first run)."""
    try:
        with open(STATUS_JSON, "r") as f:
            return json.load(f)
    except Exception:
        return {"stage": "idle", "message": "Ready", "progress": 0,
                 "done": False, "error": False}


def save_pickle(obj, path: str):
    """Persist any Python object to disk via pickle."""
    with open(path, "wb") as f:
        pickle.dump(obj, f)
    logger.info("Saved pickle: %s", path)


def load_pickle(path: str):
    """Load a pickled Python object from disk."""
    with open(path, "rb") as f:
        return pickle.load(f)


def model_exists() -> bool:
    """True if a trained model.h5 file exists at the expected absolute path."""
    return os.path.isfile(MODEL_PATH)


def dataset_exists() -> bool:
    """True if at least one .mid file exists inside dataset/."""
    if not os.path.isdir(DATASET_DIR):
        return False
    return any(f.endswith(".mid") for f in os.listdir(DATASET_DIR))


def generated_midi_exists() -> bool:
    """True if a generated_music.mid file currently exists."""
    return os.path.isfile(GENERATED_MIDI)


def preprocessed_exists() -> bool:
    """True if both preprocessing artefacts (notes.pkl and mappings.pkl) exist."""
    return os.path.isfile(NOTES_PKL) and os.path.isfile(MAPPINGS_PKL)