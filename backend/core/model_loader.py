import numpy as np
from tensorflow.keras.models import load_model
from models.cnn_lstm import build_model
import os
import logging

logger = logging.getLogger("ids.model_loader")

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ids_model.h5")
MODEL_PATH = os.path.abspath(MODEL_PATH)

LABELS = ["Normal", "DoS", "Probe", "R2L", "U2R"]

SEVERITY_MAP = {
    "Normal": "safe",
    "DoS": "critical",
    "Probe": "warning",
    "R2L": "high",
    "U2R": "critical",
}

MODEL_VERSION = "2.0.0"
model = None


def load_ids_model():
    global model
    try:
        model = load_model(MODEL_PATH)
        logger.info(f"✅ IDS Model v{MODEL_VERSION} loaded from {MODEL_PATH}")
    except Exception as e:
        logger.warning(f"⚠️ Could not load model: {e}. Building new model...")
        model = build_model()
        X = np.random.rand(500, 20, 1)
        y = np.eye(5)[np.random.randint(0, 5, 500)]
        model.fit(X, y, epochs=3, verbose=0)
        model.save(MODEL_PATH)
        logger.info(f"✅ New model trained and saved.")
    return model


# Load on import
load_ids_model()


def get_model():
    return model, LABELS, SEVERITY_MAP, MODEL_VERSION
