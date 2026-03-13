"""
Handwritten Digit Recognizer
Draw a digit (0-9) on the canvas and click "Recognize" to see the prediction.
Model: SVM trained on sklearn's digits dataset (8x8 grayscale images).
"""

import tkinter as tk
from tkinter import font as tkfont
import numpy as np
from PIL import Image, ImageDraw
from sklearn import datasets, svm, metrics
from sklearn.preprocessing import StandardScaler
import pickle
import os

# ─── Constants ────────────────────────────────────────────────────────────────
CANVAS_SIZE = 280       # Drawing canvas pixel size (280x280)
MODEL_SIZE  = 8         # SVM was trained on 8x8 images
BRUSH_RADIUS = 12       # Brush radius in pixels
MODEL_PATH  = "digit_model.pkl"
BG_COLOR    = "#1e1e2e"
FG_COLOR    = "#cdd6f4"
ACCENT      = "#89b4fa"
CANVAS_BG   = "#11111b"
DRAW_COLOR  = "#cdd6f4"

# ─── Model: Train or Load ──────────────────────────────────────────────────────

def train_model():
    """Train an SVM classifier on sklearn's built-in digits dataset and save it."""
    print("[Model] Loading digits dataset...")
    digits = datasets.load_digits()
    X, y   = digits.data, digits.target

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Use RBF kernel SVM — good accuracy (~98%) on this dataset
    clf = svm.SVC(kernel="rbf", gamma=0.001, C=10, probability=True)
    clf.fit(X_scaled, y)

    acc = clf.score(X_scaled, y)
    print(f"[Model] Training accuracy: {acc:.4f}")

    with open(MODEL_PATH, "wb") as f:
        pickle.dump((clf, scaler), f)
    print(f"[Model] Saved to '{MODEL_PATH}'")
    return clf, scaler


def load_model():
    """Load saved model, or train a fresh one if not found."""
    if os.path.exists(MODEL_PATH):
        print(f"[Model] Loading existing model from '{MODEL_PATH}'...")
        with open(MODEL_PATH, "rb") as f:
            clf, scaler = pickle.load(f)
        print("[Model] Model loaded.")
        return clf, scaler
    return train_model()


# ─── Image Preprocessing ──────────────────────────────────────────────────────

def preprocess_canvas(pil_image: Image.Image) -> np.ndarray:
    """
    Convert a drawn PIL image into the 64-feature vector the SVM expects.
    Steps:
      1. Grayscale
      2. Crop to bounding box of drawn content (with padding)
      3. Resize to 8x8
      4. Invert colors (sklearn digits: white digit on black background)
      5. Flatten to 1-D array of length 64
    """
    gray = pil_image.convert("L")

    # Find bounding box of non-background pixels
    arr = np.array(gray)
    rows = np.any(arr > 10, axis=1)
    cols = np.any(arr > 10, axis=0)

    if not rows.any():
        # Nothing drawn — return zeros
        return np.zeros(64)

    r_min, r_max = np.where(rows)[0][[0, -1]]
    c_min, c_max = np.where(cols)[0][[0, -1]]

    # Add padding around the digit
    pad = 20
    r_min = max(0, r_min - pad)
    r_max = min(arr.shape[0] - 1, r_max + pad)
    c_min = max(0, c_min - pad)
    c_max = min(arr.shape[1] - 1, c_max + pad)

    cropped = gray.crop((c_min, r_min, c_max + 1, r_max + 1))
    resized  = cropped.resize((MODEL_SIZE, MODEL_SIZE), Image.LANCZOS)

    # sklearn digits dataset: pixel values 0-16, digit is bright on dark
    small = np.array(resized, dtype=np.float64) / 255.0 * 16.0
    return small.flatten()


# ─── GUI Application ──────────────────────────────────────────────────────────

class DigitRecognizerApp:
    def __init__(self, root: tk.Tk, clf, scaler):
        self.root   = root
        self.clf    = clf
        self.scaler = scaler

        # PIL image used to capture drawings (white on black)
        self.pil_image = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), "black")
        self.pil_draw  = ImageDraw.Draw(self.pil_image)

        self._build_ui()
        self._bind_events()

    # ── UI Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.root.title("Handwritten Digit Recognizer")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        title_font  = tkfont.Font(family="Segoe UI", size=16, weight="bold")
        label_font  = tkfont.Font(family="Segoe UI", size=12)
        result_font = tkfont.Font(family="Segoe UI", size=48, weight="bold")
        prob_font   = tkfont.Font(family="Segoe UI", size=10)
        btn_font    = tkfont.Font(family="Segoe UI", size=12, weight="bold")

        # ── Title
        tk.Label(
            self.root, text="Handwritten Digit Recognizer",
            bg=BG_COLOR, fg=ACCENT, font=title_font
        ).pack(pady=(16, 4))

        tk.Label(
            self.root, text="Draw a digit (0–9) on the canvas below",
            bg=BG_COLOR, fg=FG_COLOR, font=label_font
        ).pack(pady=(0, 10))

        # ── Canvas
        canvas_frame = tk.Frame(self.root, bg=ACCENT, padx=2, pady=2)
        canvas_frame.pack()

        self.canvas = tk.Canvas(
            canvas_frame,
            width=CANVAS_SIZE, height=CANVAS_SIZE,
            bg=CANVAS_BG, cursor="crosshair",
            highlightthickness=0
        )
        self.canvas.pack()

        # ── Buttons
        btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        btn_frame.pack(pady=14)

        tk.Button(
            btn_frame, text="Recognize", font=btn_font,
            bg=ACCENT, fg="#1e1e2e", activebackground="#74c7ec",
            relief="flat", padx=20, pady=8,
            command=self._recognize
        ).grid(row=0, column=0, padx=8)

        tk.Button(
            btn_frame, text="Clear", font=btn_font,
            bg="#313244", fg=FG_COLOR, activebackground="#45475a",
            relief="flat", padx=20, pady=8,
            command=self._clear
        ).grid(row=0, column=1, padx=8)

        # ── Result display
        result_frame = tk.Frame(self.root, bg=BG_COLOR)
        result_frame.pack(pady=(0, 10))

        tk.Label(result_frame, text="Prediction:", bg=BG_COLOR, fg=FG_COLOR,
                 font=label_font).pack()

        self.result_label = tk.Label(
            result_frame, text="—", bg=BG_COLOR, fg=ACCENT, font=result_font
        )
        self.result_label.pack()

        self.confidence_label = tk.Label(
            result_frame, text="", bg=BG_COLOR, fg="#a6adc8", font=prob_font
        )
        self.confidence_label.pack()

        # ── Probability bar chart (simple text-based)
        prob_frame = tk.Frame(self.root, bg=BG_COLOR)
        prob_frame.pack(pady=(0, 16), padx=20, fill="x")

        tk.Label(prob_frame, text="Class probabilities:", bg=BG_COLOR,
                 fg=FG_COLOR, font=prob_font).pack(anchor="w")

        self.bar_labels = []
        for i in range(10):
            row = tk.Frame(prob_frame, bg=BG_COLOR)
            row.pack(fill="x", pady=1)

            tk.Label(row, text=f"{i}", width=2, bg=BG_COLOR, fg=FG_COLOR,
                     font=prob_font, anchor="e").pack(side="left")

            bar_bg = tk.Frame(row, bg="#313244", height=14, width=200)
            bar_bg.pack(side="left", padx=4)
            bar_bg.pack_propagate(False)

            bar_fill = tk.Frame(bar_bg, bg="#45475a", height=14, width=0)
            bar_fill.place(x=0, y=0, relheight=1)

            pct_label = tk.Label(row, text="0.0%", bg=BG_COLOR, fg="#a6adc8",
                                 font=prob_font, width=6, anchor="w")
            pct_label.pack(side="left")

            self.bar_labels.append((bar_fill, pct_label))

    # ── Event Bindings ─────────────────────────────────────────────────────────

    def _bind_events(self):
        self.canvas.bind("<B1-Motion>",      self._on_drag)
        self.canvas.bind("<Button-1>",       self._on_click)
        self.canvas.bind("<ButtonRelease-1>",self._on_release)
        self._last_x = None
        self._last_y = None

    def _on_click(self, event):
        self._last_x, self._last_y = event.x, event.y
        self._draw_point(event.x, event.y)

    def _on_drag(self, event):
        if self._last_x is not None:
            self._draw_line(self._last_x, self._last_y, event.x, event.y)
        self._last_x, self._last_y = event.x, event.y

    def _on_release(self, event):
        self._last_x = None
        self._last_y = None

    # ── Drawing Helpers ────────────────────────────────────────────────────────

    def _draw_point(self, x, y):
        r = BRUSH_RADIUS
        self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                fill=DRAW_COLOR, outline=DRAW_COLOR)
        self.pil_draw.ellipse([x - r, y - r, x + r, y + r],
                              fill="white")

    def _draw_line(self, x1, y1, x2, y2):
        r = BRUSH_RADIUS
        self.canvas.create_line(x1, y1, x2, y2,
                                fill=DRAW_COLOR, width=r * 2,
                                capstyle=tk.ROUND, joinstyle=tk.ROUND)
        self.pil_draw.line([x1, y1, x2, y2], fill="white", width=r * 2)

    # ── Actions ────────────────────────────────────────────────────────────────

    def _clear(self):
        self.canvas.delete("all")
        self.pil_image = Image.new("RGB", (CANVAS_SIZE, CANVAS_SIZE), "black")
        self.pil_draw  = ImageDraw.Draw(self.pil_image)
        self.result_label.config(text="—", fg=ACCENT)
        self.confidence_label.config(text="")
        # Reset bars
        for bar_fill, pct_label in self.bar_labels:
            bar_fill.place(x=0, y=0, relheight=1, width=0)
            pct_label.config(text="0.0%")

    def _recognize(self):
        features = preprocess_canvas(self.pil_image)

        if features.sum() == 0:
            self.result_label.config(text="?", fg="#f38ba8")
            self.confidence_label.config(text="Nothing drawn — please draw a digit.")
            return

        features_scaled = self.scaler.transform(features.reshape(1, -1))
        prediction      = self.clf.predict(features_scaled)[0]
        probabilities   = self.clf.predict_proba(features_scaled)[0]

        confidence = probabilities[prediction] * 100
        self.result_label.config(text=str(prediction), fg=ACCENT)
        self.confidence_label.config(
            text=f"Confidence: {confidence:.1f}%"
        )

        # Update probability bars
        max_width = 200
        for i, (bar_fill, pct_label) in enumerate(self.bar_labels):
            prob = probabilities[i]
            bar_w = int(prob * max_width)
            color = ACCENT if i == prediction else "#45475a"
            bar_fill.config(bg=color)
            bar_fill.place(x=0, y=0, relheight=1, width=bar_w)
            pct_label.config(text=f"{prob * 100:.1f}%")

        print(f"[Predict] Digit={prediction}  Confidence={confidence:.1f}%  "
              f"Probs={np.round(probabilities, 3)}")


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    clf, scaler = load_model()

    root = tk.Tk()
    app  = DigitRecognizerApp(root, clf, scaler)
    root.mainloop()
