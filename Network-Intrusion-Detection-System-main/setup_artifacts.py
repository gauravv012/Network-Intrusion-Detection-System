"""Prepare scaler.pkl and pca.pkl to match the project notebook pipeline.

Run this once on a machine with internet access:
    python setup_artifacts.py

It uses scikit-learn's KDD Cup 99 downloader, then reproduces the notebook's
HTTP-only, normal-only preprocessing and PCA(80% variance) step.
"""

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.datasets import fetch_kddcup99
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from config import (
    CANONICAL_COLUMNS, DROP_CATEGORICAL, DROP_CONSTANT, MODEL_DIR, MODEL_PATH,
    PCA_PATH, SCALER_PATH, THRESHOLD_FALLBACK, WINDOW_SIZE, STRIDE,
)


def decode_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    if frame.shape[1] != len(CANONICAL_COLUMNS):
        raise ValueError(f'Unexpected KDD99 shape: {frame.shape}')
    frame.columns = CANONICAL_COLUMNS
    for col in ['protocol_type', 'service', 'flag', 'result']:
        frame[col] = (
            frame[col].map(lambda x: x.decode() if isinstance(x, bytes) else x)
            .astype(str)
            .str.strip()
        )
    return frame


def main():
    print('Downloading the KDD Cup 99 data...')
    ds = fetch_kddcup99(percent10=True, as_frame=True)
    df = decode_columns(ds.frame)

    http = df[df['service'] == 'http'].copy()
    normal = http[http['result'] == 'normal.'].copy()
    features = normal.drop(columns=DROP_CATEGORICAL + DROP_CONSTANT, errors='ignore')
    features = features.apply(pd.to_numeric, errors='coerce').replace([np.inf, -np.inf], np.nan).fillna(0.0)

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)

    pca = PCA(n_components=0.8)
    pca.fit(scaled)

    model = tf.keras.models.load_model(
        MODEL_PATH,
        compile=False,
        custom_objects={
            name: getattr(tf.keras.layers, name)
            for name in ['LSTM', 'Dense', 'RepeatVector', 'TimeDistributed']
        },
    )
    reduced = pca.transform(scaled)
    windows = np.asarray([
        reduced[i:i + WINDOW_SIZE]
        for i in range(0, len(reduced) - WINDOW_SIZE + 1, STRIDE)
    ], dtype=np.float32)
    expected_width = model.input_shape[-1]
    if windows.shape[-1] < expected_width:
        windows = np.pad(windows, ((0, 0), (0, 0), (0, expected_width - windows.shape[-1])))
    predictions = model.predict(windows, verbose=0)
    errors = np.mean(np.linalg.norm(windows - predictions, axis=2), axis=1)
    if not len(errors):
        raise ValueError('No complete reference windows were available for score calibration.')

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(scaler, MODEL_DIR / 'scaler.pkl')
    joblib.dump(pca, MODEL_DIR / 'pca.pkl')
    joblib.dump(THRESHOLD_FALLBACK, MODEL_DIR / 'threshold.pkl')
    joblib.dump({
        'raw_min': float(np.min(errors)),
        'raw_max': float(np.max(errors)),
        'method': 'reference_minmax',
        'source': 'normal_http_training_windows',
    }, MODEL_DIR / 'score_calibration.pkl')

    print(f'Normal HTTP training rows: {len(normal)}')
    print(f'PCA components: {pca.n_components_}')
    print('Saved scaler.pkl, pca.pkl, threshold.pkl and score_calibration.pkl')


if __name__ == '__main__':
    main()
