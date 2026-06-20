"""
train_model.py - Build and train the LSTM music generation model.
Saves the trained model to model.h5 (absolute path defined in utils.py).
"""

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, Callback

from utils import MODEL_PATH, logger, save_status, ensure_dirs
from preprocess import preprocess, SEQUENCE_LENGTH


# ─── Custom Keras callback to forward progress to our JSON status file ───────
class StatusCallback(Callback):
    """Pushes epoch-by-epoch progress into status.json so the frontend
    progress bar can update live while training runs in a background thread."""

    def __init__(self, total_epochs: int):
        super().__init__()
        self.total_epochs = max(1, total_epochs)

    def on_epoch_end(self, epoch, logs=None):
        logs = logs or {}
        progress = int(((epoch + 1) / self.total_epochs) * 90) + 5
        loss = logs.get("loss", 0)
        acc = logs.get("accuracy", logs.get("acc", 0))
        save_status(
            "training",
            f"Epoch {epoch + 1}/{self.total_epochs} — loss: {loss:.4f}, acc: {acc:.4f}",
            progress
        )


def build_model(n_vocab: int, seq_length: int) -> Sequential:
    """Three-layer LSTM with batch normalisation and dropout for regularisation."""
    model = Sequential(name="MusicLSTM")

    model.add(LSTM(512, input_shape=(seq_length, 1),
                    return_sequences=True, name="lstm_1"))
    model.add(BatchNormalization())
    model.add(Dropout(0.3))

    model.add(LSTM(512, return_sequences=True, name="lstm_2"))
    model.add(BatchNormalization())
    model.add(Dropout(0.3))

    model.add(LSTM(256, return_sequences=False, name="lstm_3"))
    model.add(BatchNormalization())
    model.add(Dropout(0.3))

    model.add(Dense(256, activation="relu", name="dense_1"))
    model.add(Dropout(0.3))
    model.add(Dense(n_vocab, activation="softmax", name="output"))

    model.compile(
        loss="categorical_crossentropy",
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        metrics=["accuracy"]
    )
    return model


def train(epochs: int = 50, batch_size: int = 64):
    """
    Full training pipeline:
      1. Preprocess the dataset (extract notes, build sequences).
      2. Build the LSTM model sized to the vocabulary.
      3. Train with checkpointing + early stopping.
      4. Save the final model to model.h5.

    Returns the Keras History object.
    """
    ensure_dirs()
    save_status("training", "Preprocessing dataset…", 2)
    logger.info("Starting preprocessing…")

    try:
        network_input, network_output, n_vocab, _ = preprocess()
    except (FileNotFoundError, ValueError) as e:
        save_status("training", str(e), 0, error=True)
        raise

    # Guard against absurdly small datasets producing 0 patterns.
    if network_input.shape[0] == 0:
        msg = "No training patterns were generated. Add more MIDI data."
        save_status("training", msg, 0, error=True)
        raise ValueError(msg)

    logger.info("Building model (n_vocab=%d)…", n_vocab)
    save_status("training", "Building LSTM model…", 5)
    model = build_model(n_vocab, SEQUENCE_LENGTH)
    model.summary(print_fn=logger.info)

    # ── Callbacks ─────────────────────────────────────────────────────────────
    checkpoint = ModelCheckpoint(
        filepath=MODEL_PATH,
        monitor="loss",
        save_best_only=True,
        verbose=0
    )
    early_stop = EarlyStopping(
        monitor="loss",
        patience=10,
        restore_best_weights=True,
        verbose=0
    )
    status_cb = StatusCallback(total_epochs=epochs)

    # ── Training ──────────────────────────────────────────────────────────────
    logger.info("Training on %d patterns for up to %d epochs…",
                network_input.shape[0], epochs)
    save_status("training", "Training started…", 6)

    # Batch size cannot exceed the number of available samples.
    effective_batch_size = min(batch_size, network_input.shape[0])

    history = model.fit(
        network_input,
        network_output,
        epochs=epochs,
        batch_size=effective_batch_size,
        callbacks=[checkpoint, early_stop, status_cb],
        verbose=0
    )

    # ── Save final model (covers the case where EarlyStopping restored
    #    weights from an epoch after the last checkpoint was written) ─────────
    model.save(MODEL_PATH)
    logger.info("Model saved to %s", MODEL_PATH)
    save_status("training", "Training complete. Model saved.", 100, done=True)

    return history


if __name__ == "__main__":
    train(epochs=50, batch_size=64)
    print(f"Trained model saved to: {MODEL_PATH}")