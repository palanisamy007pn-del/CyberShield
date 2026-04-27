import numpy as np
from core.model_loader import get_model

model, labels, severity_map, model_version = get_model()


def predict_attack(features: list) -> dict:
    """Run CNN-LSTM prediction and return full result dict with confidence + severity."""
    arr = np.array(features).reshape(1, 20, 1)
    probs = model.predict(arr, verbose=0)[0]
    idx = int(probs.argmax())
    prediction = labels[idx]
    confidence = round(float(probs[idx]) * 100, 2)
    severity = severity_map.get(prediction, "unknown")

    return {
        "prediction": prediction,
        "confidence": confidence,
        "severity": severity,
        "probabilities": {labels[i]: round(float(probs[i]) * 100, 2) for i in range(len(labels))},
    }
