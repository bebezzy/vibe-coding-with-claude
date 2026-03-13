# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Handwritten digit recognizer (0–9) developed in two separate versions.

```
Study-01/
├── desktop_version/   # tkinter GUI app — see desktop_version/CLAUDE.md
└── web_version/       # FastAPI + HTML5 Canvas — see web_version/CLAUDE.md
```

## Shared Conventions

- All code and comments are written in **English**
- Every new file must include the **creation date and time** as a comment at the top
  - Python: `# Created: YYYY-MM-DD HH:MM`
  - JS/CSS/HTML: `// Created: YYYY-MM-DD HH:MM`
  - Batch: `:: Created: YYYY-MM-DD HH:MM`
- ML model: SVM (`sklearn.svm.SVC`, RBF kernel) trained on sklearn's 8×8 digits dataset
- Preprocessing pipeline (crop → 8×8 resize → flatten to 64 features) is shared between both versions

## Sub-project Details

See each folder's own `CLAUDE.md` for commands, architecture, and key details:
- `desktop_version/CLAUDE.md`
- `web_version/CLAUDE.md`
