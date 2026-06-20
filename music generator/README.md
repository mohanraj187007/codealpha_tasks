# NeuralNote — AI Music Generation

An end-to-end example of sequence modeling applied to music: a Flask website that generates a MIDI dataset, preprocesses it, trains a 3-layer LSTM with TensorFlow/Keras, and uses the trained model to generate new music with music21.

## Project structure

```
music_generation/
├── app.py                 # Flask application (routes + JSON API)
├── create_dataset.py      # Stage 1: generate 10 MIDI melodies
├── preprocess.py           # Stage 2: extract notes/chords, build sequences
├── train_model.py          # Stage 3: build + train the LSTM
├── generate_music.py       # Stage 4: sample new notes, write MIDI
├── utils.py                 # Shared absolute paths, status, helpers
├── requirements.txt
├── README.md
├── dataset/                 # Generated MIDI training files (created at runtime)
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── images/
└── templates/
    ├── base.html
    ├── index.html
    ├── about.html
    ├── features.html
    ├── training.html
    ├── generator.html
    ├── dataset.html
    ├── result.html
    └── contact.html
```

Artefacts such as `model.h5`, `generated_music.mid`, `notes.pkl`, `mappings.pkl`, and `status.json` are created automatically the first time you run each pipeline stage — they are not included in the repo.

## Requirements

- Python 3.9–3.11 (TensorFlow 2.13 does not support 3.12+)
- pip

## Installation

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt
```

## Running the app

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Using the website

Run the four stages in order the first time through:

1. **Dataset** page → click **Create Dataset**. This writes 10 `.mid` files into `dataset/`.
2. **Training** page → set epochs/batch size, click **Start Training**. This preprocesses the dataset and trains the LSTM, saving `model.h5`.
3. **Generator** page → set note count/temperature, click **Generate Music**. This loads `model.h5` and writes `generated_music.mid`.
4. **Result** page → download the generated MIDI file.

Each long-running stage runs on a background thread and reports live progress via `/api/status`, polled automatically by the page you're on.

## API reference

| Method | Endpoint              | Description                                  |
|--------|------------------------|-----------------------------------------------|
| GET    | `/api/status`          | Current pipeline status (stage, %, message)   |
| POST   | `/api/create_dataset`  | Start dataset generation                       |
| POST   | `/api/train`           | Start training (`{epochs, batch_size}`)       |
| POST   | `/api/generate`        | Start generation (`{num_notes, temperature}`) |
| GET    | `/api/download`        | Download `generated_music.mid`                 |
| POST   | `/api/reset`           | Reset status to idle                            |
| GET    | `/api/info`            | Overall project state (paths, file counts)     |

## Notes on paths

Every path used across the project (`MODEL_PATH`, `DATASET_DIR`, `GENERATED_MIDI`, etc.) is defined once in `utils.py`, derived from `os.path.dirname(os.path.abspath(__file__))`. This means the app behaves identically regardless of the working directory you launch it from — running `python app.py` from VS Code's "Run" button, a terminal in a different folder, or a different machine entirely will all resolve to the same project-relative locations.

## Troubleshooting

**"No trained model found" on the Generator page**
You haven't completed a training run yet (or `model.h5` was deleted). Go to **Training**, run at least a few epochs, and wait for it to finish.

**Training is slow**
This project trains on CPU by default. With the small bundled dataset, 50 epochs typically takes a few minutes; if you install a GPU-enabled TensorFlow build, training will be substantially faster.

**`ModuleNotFoundError` on startup**
Make sure your virtual environment is activated and `pip install -r requirements.txt` completed without errors. TensorFlow 2.13 requires Python 3.9–3.11.

**Port already in use**
Another process is using port 5000. Either stop it, or change `app.run(..., port=5000)` in `app.py` to a free port.

## License

This project is provided as-is for educational use.