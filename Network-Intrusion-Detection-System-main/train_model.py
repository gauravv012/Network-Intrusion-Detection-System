"""Train the LSTM Autoencoder used by AegisNet.

Uses the supplied notebook's training approach:
HTTP-only KDD99 data -> normal records -> StandardScaler -> PCA ->
10-row windows -> stacked LSTM autoencoder.
"""

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.datasets import fetch_kddcup99
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.layers import Dense, LSTM, RepeatVector, TimeDistributed
from tensorflow.keras.models import Sequential

from config import (
    CANONICAL_COLUMNS, DROP_CATEGORICAL, DROP_CONSTANT, MODEL_DIR,
    STRIDE, THRESHOLD_FALLBACK, WINDOW_SIZE,
)


def decode_kdd(frame):
    frame = frame.copy()
    frame.columns = CANONICAL_COLUMNS
    for col in ['protocol_type', 'service', 'flag', 'result']:
        frame[col] = frame[col].map(lambda x: x.decode() if isinstance(x, bytes) else x).astype(str).str.strip()
    return frame


def make_windows(values):
    return np.asarray([
        values[i:i + WINDOW_SIZE]
        for i in range(0, len(values) - WINDOW_SIZE + 1, STRIDE)
    ], dtype=np.float32)


def main():
    ds = fetch_kddcup99(percent10=True, as_frame=True)
    df = decode_kdd(ds.frame)
    normal_http = df[(df.service == 'http') & (df.result == 'normal.')].copy()

    features = normal_http.drop(columns=DROP_CATEGORICAL + DROP_CONSTANT, errors='ignore')
    features = features.apply(pd.to_numeric, errors='coerce').replace([np.inf, -np.inf], np.nan).fillna(0.0)

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)

    pca = PCA(n_components=0.8)
    reduced = pca.fit_transform(scaled)
    windows = make_windows(reduced)

    print('Training windows:', windows.shape)
    print('PCA components:', pca.n_components_)

    tf.keras.backend.clear_session()
    feature_count = reduced.shape[1]

    encoder = Sequential([
        LSTM(80, return_sequences=True, activation='selu', input_shape=(WINDOW_SIZE, feature_count), dropout=0.2),
        LSTM(50, activation='selu', return_sequences=True),
        LSTM(20, activation='selu')
    ], name='encoder')

    decoder = Sequential([
        RepeatVector(WINDOW_SIZE),
        LSTM(50, activation='selu', return_sequences=True),
        LSTM(80, activation='selu', return_sequences=True),
        TimeDistributed(Dense(feature_count, activation='linear'))
    ], name='decoder')

    model = Sequential([encoder, decoder], name='autoencoder')
    model.compile(optimizer='adam', loss=tf.keras.losses.Huber(delta=100.0))

    indices = np.arange(len(windows))
    np.random.shuffle(indices)
    windows = windows[indices]

    checkpoint = tf.keras.callbacks.ModelCheckpoint(
        MODEL_DIR / 'autoencoder.h5', monitor='val_loss', save_best_only=True,
        mode='min', verbose=1
    )

    model.fit(
        windows,
        windows[:, :, ::-1],
        batch_size=64,
        validation_split=0.2,
        epochs=100,
        callbacks=[checkpoint],
    )

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(scaler, MODEL_DIR / 'scaler.pkl')
    joblib.dump(pca, MODEL_DIR / 'pca.pkl')
    joblib.dump(THRESHOLD_FALLBACK, MODEL_DIR / 'threshold.pkl')
    print('Saved model and preprocessing artifacts in models/.')


if __name__ == '__main__':
    main()
