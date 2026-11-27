from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / 'models'
UPLOAD_DIR = BASE_DIR / 'uploads'

MODEL_PATH = MODEL_DIR / 'autoencoder.h5'
SCALER_PATH = MODEL_DIR / 'scaler.pkl'
PCA_PATH = MODEL_DIR / 'pca.pkl'
THRESHOLD_PATH = MODEL_DIR / 'threshold.pkl'
SCORE_CALIBRATION_PATH = MODEL_DIR / 'score_calibration.pkl'
VALIDATED_METRICS_PATH = MODEL_DIR / 'validated_metrics.pkl'

WINDOW_SIZE = 10
STRIDE = 10
THRESHOLD_FALLBACK = 0.3593592941761017

CANONICAL_COLUMNS = [
    'duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
    'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins',
    'logged_in', 'num_compromised', 'root_shell', 'su_attempted', 'num_root',
    'num_file_creations', 'num_shells', 'num_access_files',
    'num_outbound_cmds', 'is_host_login', 'is_guest_login', 'count',
    'srv_count', 'serror_rate', 'srv_serror_rate', 'rerror_rate',
    'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate',
    'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
    'dst_host_same_srv_rate', 'dst_host_diff_srv_rate',
    'dst_host_same_src_port_rate', 'dst_host_srv_diff_host_rate',
    'dst_host_serror_rate', 'dst_host_srv_serror_rate',
    'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'result'
]

DROP_CATEGORICAL = [
    'protocol_type', 'service', 'flag', 'land', 'logged_in',
    'is_host_login', 'is_guest_login', 'result'
]

DROP_CONSTANT = [
    'wrong_fragment', 'urgent', 'num_failed_logins', 'su_attempted',
    'num_file_creations', 'num_outbound_cmds'
]

HTTP_SERVICE = 'http'
