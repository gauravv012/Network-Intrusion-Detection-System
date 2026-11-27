from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score

from config import (
    CANONICAL_COLUMNS,
    DROP_CATEGORICAL,
    DROP_CONSTANT,
    HTTP_SERVICE,
    MODEL_PATH,
    PCA_PATH,
    SCALER_PATH,
    SCORE_CALIBRATION_PATH,
    STRIDE,
    THRESHOLD_FALLBACK,
    THRESHOLD_PATH,
    VALIDATED_METRICS_PATH,
    WINDOW_SIZE,
)


@dataclass
class AnalysisResult:
    total_rows: int
    http_rows: int
    windows: int
    normal_windows: int
    intrusion_windows: int
    highest_score: float
    average_score: float
    threshold: float
    anomaly_rate: float
    pca_components: int
    scores: list[float]
    raw_errors: list[float]
    statuses: list[str]
    metrics: Optional[dict]
    validated_metrics: Optional[dict]


def _decode_bytes(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='ignore')
    return value


def normalize_kdd_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Accept KDD99 data with or without a header and normalize it."""
    df = df.copy()

    # Headered file created by sklearn/pandas.
    if set(CANONICAL_COLUMNS).issubset(df.columns):
        df = df.loc[:, CANONICAL_COLUMNS]
    else:
        if df.shape[1] == len(CANONICAL_COLUMNS) - 1:
            df.columns = CANONICAL_COLUMNS[:-1]
            df['result'] = ''
        elif df.shape[1] == len(CANONICAL_COLUMNS):
            df.columns = CANONICAL_COLUMNS
        else:
            raise ValueError(
                f'Expected {len(CANONICAL_COLUMNS)} columns, found {df.shape[1]}. '
                'Please upload a KDD99-format CSV.'
            )

    for col in ['protocol_type', 'service', 'flag', 'result']:
        if col in df.columns:
            df[col] = df[col].map(_decode_bytes)
            df[col] = (
                df[col].astype(str)
                .str.replace("b'", '', regex=False)
                .str.replace("'", '', regex=False)
                .str.strip()
            )

    # Remove accidental header row created when the original notebook exported a CSV.
    if 'duration' in df.columns:
        df = df[df['duration'].astype(str).str.strip() != 'duration']
    if 'service' in df.columns:
        df = df[df['service'].astype(str).str.strip() != 'service']

    return df.reset_index(drop=True)


def _make_windows(values: np.ndarray) -> np.ndarray:
    windows = [
        values[i:i + WINDOW_SIZE]
        for i in range(0, len(values) - WINDOW_SIZE + 1, STRIDE)
    ]
    if not windows:
        return np.empty((0, WINDOW_SIZE, values.shape[1]), dtype=np.float32)
    return np.asarray(windows, dtype=np.float32)


def _align_model_features(values: np.ndarray, model) -> np.ndarray:
    """Bridge legacy model/PCA artifacts with different serialized widths."""
    expected_width = model.input_shape[-1]
    actual_width = values.shape[-1]
    if actual_width > expected_width:
        raise ValueError(
            f'PCA produced {actual_width} components, but the model accepts '
            f'{expected_width}. The saved preprocessing and model artifacts are incompatible.'
        )
    if actual_width == expected_width:
        return values
    return np.pad(
        values,
        ((0, 0), (0, 0), (0, expected_width - actual_width)),
        mode='constant',
    )


def load_resources():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f'Model not found: {MODEL_PATH}')
    if not SCALER_PATH.exists() or not PCA_PATH.exists():
        raise FileNotFoundError(
            'Preprocessing artifacts are missing. Run setup_artifacts.py first.'
        )
    if not SCORE_CALIBRATION_PATH.exists():
        raise FileNotFoundError(
            'Score calibration artifact is missing. Run setup_artifacts.py first.'
        )

    legacy_layers = {
        name: getattr(tf.keras.layers, name)
        for name in ['LSTM', 'Dense', 'RepeatVector', 'TimeDistributed']
    }
    model = tf.keras.models.load_model(
        MODEL_PATH,
        compile=False,
        custom_objects=legacy_layers,
    )
    scaler = joblib.load(SCALER_PATH)
    pca = joblib.load(PCA_PATH)

    threshold = THRESHOLD_FALLBACK
    if THRESHOLD_PATH.exists():
        threshold = float(joblib.load(THRESHOLD_PATH))

    calibration = joblib.load(SCORE_CALIBRATION_PATH)
    validated_metrics = joblib.load(VALIDATED_METRICS_PATH) if VALIDATED_METRICS_PATH.exists() else None

    return model, scaler, pca, threshold, calibration, validated_metrics


def analyze_dataframe(df: pd.DataFrame) -> AnalysisResult:
    model, scaler, pca, threshold, calibration, validated_metrics = load_resources()

    original_rows = len(df)
    df = normalize_kdd_dataframe(df)

    http_df = df[df['service'] == HTTP_SERVICE].copy()
    http_rows = len(http_df)
    label_values = http_df.get('result', pd.Series('', index=http_df.index)).astype(str).str.strip().str.lower()
    label_values = label_values.replace({'nan': '', 'none': ''})
    has_labels = label_values.ne('').any()

    if http_rows < WINDOW_SIZE:
        raise ValueError(
            f'Only {http_rows} HTTP rows found. At least {WINDOW_SIZE} rows are needed '
            'to create one analysis window.'
        )

    # Preserve labels only for the optional result table; inference does not use them.
    features = http_df.drop(columns=DROP_CATEGORICAL + DROP_CONSTANT, errors='ignore').copy()
    feature_names = list(features.columns)

    for column in feature_names:
        features[column] = pd.to_numeric(features[column], errors='coerce')

    features = features.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    scaled = scaler.transform(features)
    reduced = pca.transform(scaled)
    windows = _make_windows(reduced)

    if len(windows) == 0:
        raise ValueError('No complete 10-row windows could be created from the upload.')

    model_windows = _align_model_features(windows, model)
    predictions = model.predict(model_windows, verbose=0)

    # Match the notebook's reconstruction logic: compare each prediction with the input.
    errors = np.mean(np.linalg.norm(model_windows - predictions, axis=2), axis=1)
    raw_errors = np.asarray(errors, dtype=np.float64).flatten()

    raw_min = float(calibration['raw_min'])
    raw_max = float(calibration['raw_max'])
    span = max(raw_max - raw_min, np.finfo(np.float64).eps)
    anomaly_scores = np.clip((raw_errors - raw_min) / span, 0.0, 1.0)
    indicators = (anomaly_scores > threshold).astype(np.int32)

    normal_windows = int((indicators == 0).sum())
    intrusion_windows = int(indicators.sum())
    evaluation = None
    if has_labels:
        ground_truth = np.asarray([
            int((label_values.iloc[i:i + WINDOW_SIZE] != 'normal.').any())
            for i in range(0, len(label_values) - WINDOW_SIZE + 1, STRIDE)
        ], dtype=np.int32)
        predicted = indicators.astype(np.int32)
        tn, fp, fn, tp = confusion_matrix(ground_truth, predicted, labels=[0, 1]).ravel()
        evaluation = {
            'roc_auc': float(roc_auc_score(ground_truth, anomaly_scores)) if len(np.unique(ground_truth)) > 1 else None,
            'precision': float(precision_score(ground_truth, predicted, zero_division=0)),
            'recall': float(recall_score(ground_truth, predicted, zero_division=0)),
            'f1': float(f1_score(ground_truth, predicted, zero_division=0)),
            'accuracy': float(accuracy_score(ground_truth, predicted)),
            'confusion': {'tn': int(tn), 'fp': int(fp), 'fn': int(fn), 'tp': int(tp)},
        }

    return AnalysisResult(
        total_rows=original_rows,
        http_rows=http_rows,
        windows=len(windows),
        normal_windows=normal_windows,
        intrusion_windows=intrusion_windows,
        highest_score=float(anomaly_scores.max()) if len(anomaly_scores) else 0.0,
        average_score=float(anomaly_scores.mean()) if len(anomaly_scores) else 0.0,
        threshold=float(threshold),
        anomaly_rate=(intrusion_windows / len(windows) * 100.0),
        pca_components=int(reduced.shape[1]),
        scores=[float(x) for x in anomaly_scores],
        raw_errors=[float(x) for x in raw_errors],
        statuses=['Intrusion' if x else 'Normal' for x in indicators],
        metrics=evaluation,
        validated_metrics=validated_metrics,
    )


def make_report(result: AnalysisResult) -> pd.DataFrame:
    return pd.DataFrame({
        'window': np.arange(1, result.windows + 1),
        'start_record': np.arange(0, result.windows * STRIDE, STRIDE) + 1,
        'end_record': np.arange(WINDOW_SIZE, result.windows * STRIDE + 1, STRIDE),
        'raw_reconstruction_error': result.raw_errors,
        'anomaly_score': result.scores,
        'threshold': result.threshold,
        'score_margin': np.asarray(result.scores) - result.threshold,
        'status': result.statuses,
    })
