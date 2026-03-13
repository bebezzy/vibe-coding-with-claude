# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Web-based handwritten digit recognizer.
Users draw a digit on an HTML5 canvas; the drawing is sent to a Python backend for inference and the result is returned as JSON.

## Planned Stack

- **Backend:** Python (FastAPI) — serves the ML model via REST API
- **Frontend:** HTML5 + vanilla JavaScript (Canvas API for drawing)
- **Model:** SVM trained on sklearn's digits dataset (shared with desktop version)

## Running the App (planned)

```bash
# Install dependencies
pip install -r requirements.txt

# Start the backend server
uvicorn app:app --reload

# Open frontend
# Open index.html in a browser, or serve with:
python -m http.server 3000
```

## Planned Architecture

```
web_version/
├── app.py            # FastAPI backend — /predict endpoint
├── model/
│   └── train.py      # SVM training script, saves model.pkl
├── static/
│   ├── index.html    # Drawing canvas UI
│   ├── app.js        # Canvas drawing + fetch to /predict
│   └── style.css
└── requirements.txt
```

**Request flow:**
1. User draws on canvas → JS exports to grayscale pixel array
2. POST `/predict` with pixel data as JSON
3. Backend preprocesses (crop → resize 8×8 → flatten) → SVM inference
4. Returns `{ digit, confidence, probabilities }` → UI updates

## Key Details

- All comments and code are written in English
- Preprocessing logic mirrors `desktop_version/digit_recognizer.py::preprocess_canvas()`
