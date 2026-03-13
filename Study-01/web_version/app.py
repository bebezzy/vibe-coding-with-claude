# Created: 2026-03-10 14:29
"""
FastAPI backend for the handwritten digit recognizer web app.
Endpoints:
  GET  /          -> serves static/index.html
  POST /predict   -> accepts pixel data, returns predicted digit + probabilities
"""

import os
import pickle
import numpy as np
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from PIL import Image
import io
import base64

from model.train import train_and_save

# ─── Model: Load or Train ──────────────────────────────────────────────────────

MODEL_PATH = "model/model.pkl"

def load_model():
    if not os.path.exists(MODEL_PATH):
        print("[Server] Model not found — training now...")
        train_and_save(MODEL_PATH)
    with open(MODEL_PATH, "rb") as f:
        clf, scaler = pickle.load(f)
    print("[Server] Model loaded.")
    return clf, scaler

clf, scaler = load_model()

# ─── App Setup ────────────────────────────────────────────────────────────────

app = FastAPI(title="Digit Recognizer API")
app.mount("/static", StaticFiles(directory="static"), name="static")

# ─── Request / Response Schemas ───────────────────────────────────────────────

class PredictRequest(BaseModel):
    # Base64-encoded PNG of the canvas (sent from the browser)
    image: str

class PredictResponse(BaseModel):
    digit: int
    confidence: float
    probabilities: list[float]

# ─── Preprocessing ────────────────────────────────────────────────────────────

MODEL_SIZE = 8   # SVM trained on 8x8 images

def preprocess_image(pil_image: Image.Image) -> np.ndarray:
    """Convert a PIL image from the canvas to the 64-feature vector the SVM expects."""
    gray = pil_image.convert("L")
    arr  = np.array(gray)

    rows = np.any(arr > 10, axis=1)
    cols = np.any(arr > 10, axis=0)

    if not rows.any():
        return np.zeros(64)

    r_min, r_max = np.where(rows)[0][[0, -1]]
    c_min, c_max = np.where(cols)[0][[0, -1]]

    pad   = 20
    r_min = max(0, r_min - pad)
    r_max = min(arr.shape[0] - 1, r_max + pad)
    c_min = max(0, c_min - pad)
    c_max = min(arr.shape[1] - 1, c_max + pad)

    cropped = gray.crop((c_min, r_min, c_max + 1, r_max + 1))
    resized  = cropped.resize((MODEL_SIZE, MODEL_SIZE), Image.LANCZOS)

    # Scale to 0-16 to match sklearn digits dataset format
    small = np.array(resized, dtype=np.float64) / 255.0 * 16.0
    return small.flatten()

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def index():
    return FileResponse("static/index.html")

@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    # Decode base64 PNG from browser canvas
    header, encoded = req.image.split(",", 1)
    image_bytes = base64.b64decode(encoded)
    pil_image   = Image.open(io.BytesIO(image_bytes))

    features = preprocess_image(pil_image)

    if features.sum() == 0:
        return PredictResponse(digit=-1, confidence=0.0, probabilities=[0.0] * 10)

    features_scaled = scaler.transform(features.reshape(1, -1))
    digit           = int(clf.predict(features_scaled)[0])
    probs           = clf.predict_proba(features_scaled)[0].tolist()
    confidence      = round(probs[digit] * 100, 2)

    print(f"[Predict] digit={digit}  confidence={confidence:.1f}%")
    return PredictResponse(digit=digit, confidence=confidence, probabilities=probs)
