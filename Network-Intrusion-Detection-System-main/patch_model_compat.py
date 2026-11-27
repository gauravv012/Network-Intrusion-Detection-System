from __future__ import annotations

import json
import shutil
from pathlib import Path

import h5py

from config import MODEL_PATH

BACKUP_PATH = MODEL_PATH.with_name("autoencoder_old.h5")


def remove_legacy_lstm_options(value: object) -> int:
    removed = 0
    if isinstance(value, dict):
        if value.get("class_name") == "LSTM":
            config = value.get("config")
            if isinstance(config, dict) and "time_major" in config:
                del config["time_major"]
                removed += 1
        config = value.get("config")
        if isinstance(config, dict):
            config.pop("batch_input_shape", None)
            config.pop("input_shape", None)
        for child in value.values():
            removed += remove_legacy_lstm_options(child)
    elif isinstance(value, list):
        for child in value:
            removed += remove_legacy_lstm_options(child)
    return removed


def patch_model() -> int:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    source_path = BACKUP_PATH if BACKUP_PATH.exists() else MODEL_PATH
    if not BACKUP_PATH.exists():
        shutil.copy2(MODEL_PATH, BACKUP_PATH)
    temporary_path = MODEL_PATH.with_name("autoencoder_compat_tmp.h5")
    shutil.copy2(source_path, temporary_path)
    try:
        with h5py.File(temporary_path, "r+") as model_file:
            raw_config = model_file.attrs.get("model_config")
            if raw_config is None:
                raise ValueError("The H5 model does not contain a serialized model_config.")
            if isinstance(raw_config, bytes):
                raw_config = raw_config.decode("utf-8")
            model_config = json.loads(raw_config)
            removed = remove_legacy_lstm_options(model_config)
            model_file.attrs.modify(
                "model_config",
                json.dumps(model_config, separators=(",", ":")),
            )
        temporary_path.replace(MODEL_PATH)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        shutil.copy2(source_path, MODEL_PATH)
        raise
    return removed


if __name__ == "__main__":
    count = patch_model()
    print(f"Removed time_major from {count} LSTM layer configs.")
    print(f"Original model backed up at {BACKUP_PATH}")
