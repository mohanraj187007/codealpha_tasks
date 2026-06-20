"""
app.py - Flask web application for the AI Music Generation project.

Run with:  python app.py
Visit:     http://127.0.0.1:5001

"""

import os
import threading
import traceback

from flask import Flask, render_template, jsonify, send_file, request

from utils import (
    BASE_DIR, GENERATED_MIDI, MODEL_PATH, DATASET_DIR,
    ensure_dirs, save_status, load_status,
    model_exists, dataset_exists, generated_midi_exists,
    preprocessed_exists
)

# ── App setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.urandom(24)

ensure_dirs()   # Make sure all folders exist on startup

# ── Thread lock to prevent concurrent pipeline runs (dataset / train / generate
#    all write to shared files, so only one may run at a time) ────────────────
_pipeline_lock = threading.Lock()


# ═══════════════════════════════════════════════════════════════════════════════
#  Page routes
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html",
                            model_exists=model_exists(),
                            dataset_exists=dataset_exists())


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/features")
def features():
    return render_template("features.html")


@app.route("/training")
def training():
    return render_template("training.html",
                            model_exists=model_exists(),
                            dataset_exists=dataset_exists())


@app.route("/generator")
def generator():
    return render_template("generator.html",
                            model_exists=model_exists(),
                            midi_exists=generated_midi_exists())


@app.route("/dataset")
def dataset():
    files = []
    if os.path.isdir(DATASET_DIR):
        files = sorted(f for f in os.listdir(DATASET_DIR) if f.endswith(".mid"))
    return render_template("dataset.html",
                            midi_files=files,
                            dataset_exists=dataset_exists())


@app.route("/result")
def result():
    return render_template("result.html",
                            midi_exists=generated_midi_exists(),
                            model_exists=model_exists())


@app.route("/contact")
def contact():
    return render_template("contact.html")


# ═══════════════════════════════════════════════════════════════════════════════
#  API endpoints
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/api/status")
def api_status():
    """Poll for current pipeline status (used by the frontend progress bars)."""
    return jsonify(load_status())


@app.route("/api/create_dataset", methods=["POST"])
def api_create_dataset():
    """Trigger dataset creation in a background thread."""
    if not _pipeline_lock.acquire(blocking=False):
        return jsonify({"success": False, "message": "A task is already running."})

    def _run():
        try:
            from create_dataset import create_dataset
            create_dataset()
        except Exception as e:
            save_status("dataset", f"Error: {e}", 0, error=True)
            traceback.print_exc()
        finally:
            _pipeline_lock.release()

    threading.Thread(target=_run, daemon=True).start()
    return jsonify({"success": True, "message": "Dataset creation started."})


@app.route("/api/train", methods=["POST"])
def api_train():
    """Trigger model training in a background thread."""
    if not dataset_exists():
        return jsonify({"success": False,
                         "message": "Dataset not found. Create the dataset first."})

    if not _pipeline_lock.acquire(blocking=False):
        return jsonify({"success": False, "message": "A task is already running."})

    # Optional: accept a custom epoch count / batch size from the request body.
    data = request.get_json(silent=True) or {}
    try:
        epochs = int(data.get("epochs", 50))
        batch_size = int(data.get("batch_size", 64))
    except (TypeError, ValueError):
        _pipeline_lock.release()
        return jsonify({"success": False, "message": "Invalid epochs/batch_size value."})

    epochs = max(1, min(epochs, 500))        # sane bounds
    batch_size = max(1, min(batch_size, 512))

    def _run():
        try:
            from train_model import train
            train(epochs=epochs, batch_size=batch_size)
        except Exception as e:
            save_status("training", f"Error: {e}", 0, error=True)
            traceback.print_exc()
        finally:
            _pipeline_lock.release()

    threading.Thread(target=_run, daemon=True).start()
    return jsonify({"success": True,
                     "message": f"Training started ({epochs} epochs)."})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    """Generate music using the trained model."""
    if not model_exists():
        return jsonify({"success": False,
                         "message": f"No trained model found at {MODEL_PATH}. "
                                    "Please train the model first."})

    if not preprocessed_exists():
        return jsonify({"success": False,
                         "message": "Preprocessing artefacts missing. "
                                    "Please retrain the model first."})

    if not _pipeline_lock.acquire(blocking=False):
        return jsonify({"success": False, "message": "A task is already running."})

    data = request.get_json(silent=True) or {}
    try:
        num_notes = int(data.get("num_notes", 200))
        temperature = float(data.get("temperature", 1.0))
    except (TypeError, ValueError):
        _pipeline_lock.release()
        return jsonify({"success": False, "message": "Invalid num_notes/temperature value."})

    num_notes = max(10, min(num_notes, 2000))   # sane bounds
    temperature = max(0.1, min(temperature, 2.0))

    def _run():
        try:
            from generate_music import generate
            generate(num_notes=num_notes, temperature=temperature)
        except Exception as e:
            save_status("generation", f"Error: {e}", 0, error=True)
            traceback.print_exc()
        finally:
            _pipeline_lock.release()

    threading.Thread(target=_run, daemon=True).start()
    return jsonify({"success": True, "message": "Music generation started."})


@app.route("/api/download")
def api_download():
    """Download the generated MIDI file."""
    if not generated_midi_exists():
        return jsonify({"success": False,
                         "message": "No generated MIDI file found."}), 404
    return send_file(
        GENERATED_MIDI,
        as_attachment=True,
        download_name="generated_music.mid",
        mimetype="audio/midi"
    )


@app.route("/api/reset", methods=["POST"])
def api_reset():
    """Reset status to idle (does not delete any files)."""
    save_status("idle", "Ready", 0, done=False, error=False)
    return jsonify({"success": True, "message": "Status reset."})


@app.route("/api/info")
def api_info():
    """Return overall project state for the dashboard."""
    import glob
    midi_count = (len(glob.glob(os.path.join(DATASET_DIR, "*.mid")))
                  if os.path.isdir(DATASET_DIR) else 0)
    return jsonify({
        "model_exists":   model_exists(),
        "dataset_exists": dataset_exists(),
        "midi_exists":    generated_midi_exists(),
        "midi_count":     midi_count,
        "model_path":     MODEL_PATH,
        "dataset_dir":    DATASET_DIR,
        "output_midi":    GENERATED_MIDI,
    })


# ── Error handlers ──────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "message": "Page not found."}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"success": False, "message": "Internal server error."}), 500


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  AI Music Generation Server")
    print(f"  Base dir  : {BASE_DIR}")
    print(f"  Model path: {MODEL_PATH}")
    print(f"  Dataset   : {DATASET_DIR}")
    print("  Open: http://127.0.0.1:5001")
    print("=" * 60)
    app.run(debug=True, use_reloader=False, port=5001)