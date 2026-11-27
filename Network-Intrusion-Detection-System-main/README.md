# AegisNet — Network Intelligence Platform

A Flask web interface for the LSTM Autoencoder project in the supplied notebook. The application accepts a KDD Cup 99-style CSV, focuses on HTTP traffic, applies the notebook's preprocessing pipeline, and shows anomaly scores and flagged windows.

## What it uses

- Python + Flask
- TensorFlow / Keras
- Pandas + NumPy
- Scikit-learn
- Tailwind CSS via CDN
- Chart.js via CDN

## Model pipeline

`HTTP filter → feature cleanup → StandardScaler → PCA (80% variance) → 10-row windows → LSTM Autoencoder → raw reconstruction error → persisted calibration → normalized anomaly score → threshold`

The supplied `autoencoder.h5` is copied from the project notebook. The notebook's completed run reported a best threshold of `0.3593592941761017`; that value is used as the fallback threshold in this web app.

## Setup

1. Create a virtual environment.
2. Install packages:

```bash
pip install -r requirements.txt
```

3. Generate the preprocessing artifacts:

```bash
python setup_artifacts.py
```

The setup script downloads the 10% KDD Cup 99 data through scikit-learn, fits the StandardScaler and PCA to normal HTTP training rows, calculates reference reconstruction-error bounds with the existing autoencoder, and saves `scaler.pkl`, `pca.pkl`, `threshold.pkl` and `score_calibration.pkl` in `models/`. The configured threshold remains `0.3593592941761017`; inference no longer fits a scaler on each upload.

4. Start the app:

```bash
python app.py
```

5. Open `http://127.0.0.1:5000`.

## Upload format

The web app expects the 42 KDD99 columns. It can handle a CSV with the standard header or the headerless layout from the original notebook. Only rows with `service == http` are analyzed.

## Notes

Educational project interface, not a live network sensor. It analyzes stored connection records rather than capturing packets from a network interface.

## Included

- `models/autoencoder.h5` — supplied trained model
- `notebooks/intrusion_detection.ipynb` — supplied notebook
- `reference_README.md` — supplied README
- `reference_requirements.txt` — supplied dependency list
