// Created: 2026-03-10 14:29

const canvas  = document.getElementById("canvas");
const ctx     = canvas.getContext("2d");
const SIZE    = 280;
const RADIUS  = 12;

canvas.width  = SIZE;
canvas.height = SIZE;

// ─── Drawing State ────────────────────────────────────────────────────────────

let drawing  = false;
let lastX    = null;
let lastY    = null;

function getPos(e) {
  const rect = canvas.getBoundingClientRect();
  const src  = e.touches ? e.touches[0] : e;
  return { x: src.clientX - rect.left, y: src.clientY - rect.top };
}

function drawDot(x, y) {
  ctx.beginPath();
  ctx.arc(x, y, RADIUS, 0, Math.PI * 2);
  ctx.fillStyle = "#cdd6f4";
  ctx.fill();
}

function drawLine(x1, y1, x2, y2) {
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.strokeStyle = "#cdd6f4";
  ctx.lineWidth   = RADIUS * 2;
  ctx.lineCap     = "round";
  ctx.lineJoin    = "round";
  ctx.stroke();
}

function onStart(e) {
  e.preventDefault();
  drawing = true;
  const { x, y } = getPos(e);
  lastX = x; lastY = y;
  drawDot(x, y);
}

function onMove(e) {
  e.preventDefault();
  if (!drawing) return;
  const { x, y } = getPos(e);
  drawLine(lastX, lastY, x, y);
  lastX = x; lastY = y;
}

function onEnd(e) {
  e.preventDefault();
  drawing = false;
  lastX = null; lastY = null;
}

// Mouse events
canvas.addEventListener("mousedown",  onStart);
canvas.addEventListener("mousemove",  onMove);
canvas.addEventListener("mouseup",    onEnd);
canvas.addEventListener("mouseleave", onEnd);

// Touch events (mobile support)
canvas.addEventListener("touchstart", onStart, { passive: false });
canvas.addEventListener("touchmove",  onMove,  { passive: false });
canvas.addEventListener("touchend",   onEnd,   { passive: false });

// ─── Clear ────────────────────────────────────────────────────────────────────

document.getElementById("btn-clear").addEventListener("click", () => {
  ctx.clearRect(0, 0, SIZE, SIZE);
  document.getElementById("result-digit").textContent      = "—";
  document.getElementById("result-confidence").textContent = "";
  document.getElementById("result-digit").style.color      = "var(--accent)";
  resetBars();
});

function resetBars() {
  document.querySelectorAll(".bar-fill").forEach(el => {
    el.style.width      = "0%";
    el.style.background = "var(--overlay)";
  });
  document.querySelectorAll(".pct").forEach(el => el.textContent = "0.0%");
}

// ─── Recognize ───────────────────────────────────────────────────────────────

document.getElementById("btn-recognize").addEventListener("click", async () => {
  const dataURL = canvas.toDataURL("image/png");

  try {
    const res  = await fetch("/predict", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ image: dataURL }),
    });
    const data = await res.json();

    if (data.digit === -1) {
      document.getElementById("result-digit").textContent      = "?";
      document.getElementById("result-digit").style.color      = "var(--red)";
      document.getElementById("result-confidence").textContent = "Nothing drawn — please draw a digit.";
      resetBars();
      return;
    }

    document.getElementById("result-digit").textContent      = data.digit;
    document.getElementById("result-digit").style.color      = "var(--accent)";
    document.getElementById("result-confidence").textContent = `Confidence: ${data.confidence.toFixed(1)}%`;

    // Update probability bars
    data.probabilities.forEach((prob, i) => {
      const fill  = document.getElementById(`bar-${i}`);
      const label = document.getElementById(`pct-${i}`);
      fill.style.width      = `${(prob * 100).toFixed(1)}%`;
      fill.style.background = i === data.digit ? "var(--accent)" : "var(--overlay)";
      label.textContent     = `${(prob * 100).toFixed(1)}%`;
    });

  } catch (err) {
    console.error("Prediction failed:", err);
    document.getElementById("result-digit").textContent      = "!";
    document.getElementById("result-digit").style.color      = "var(--red)";
    document.getElementById("result-confidence").textContent = "Server error — is the backend running?";
  }
});
