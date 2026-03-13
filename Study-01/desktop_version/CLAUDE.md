# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
# GUI launcher (no console window)
start pythonw digit_recognizer.py

# Or via the Windows batch launcher (double-click in Explorer)
run_digit_recognizer.bat

# Console mode (shows prediction logs)
python digit_recognizer.py
```

## Installing Dependencies

```bash
pip install -r requirements.txt
```

## Architecture

Single-file app (`digit_recognizer.py`) with three layers:

**Model layer** — `train_model()` / `load_model()`
- Trains an SVM (`sklearn.svm.SVC`, RBF kernel) on sklearn's built-in 8×8 digits dataset (1797 samples, 64 features)
- Serializes `(clf, scaler)` tuple to `digit_model.pkl` via `pickle`
- On startup, loads existing `.pkl` or trains from scratch if missing

**Preprocessing** — `preprocess_canvas(pil_image)`
- Crops to the bounding box of drawn pixels (with padding), resizes to 8×8, scales values to 0–16 to match the training data format, flattens to a 64-element vector

**GUI layer** — `DigitRecognizerApp`
- tkinter canvas (280×280) captures mouse draw events, mirrored into a PIL `Image` for preprocessing
- "Recognize" button runs `preprocess_canvas` → `scaler.transform` → `clf.predict` + `predict_proba`
- Displays predicted digit, confidence %, and a per-class probability bar chart

## Key Details

- Training data is sklearn's `load_digits()` (NOT MNIST) — images are 8×8, not 28×28
- `digit_model.pkl` is auto-generated and can be deleted to force retraining
- `pythonw` is used in the `.bat` launcher to suppress the Windows console window
- All comments and code are written in English
