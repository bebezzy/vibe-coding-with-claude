---
name: PDF AI Summarizer — Study-05 Project
description: Context for the PDF AI summarizer frontend built in Study-05 (index_pdf.html)
type: project
---

Study-05 contains a PDF AI summarizer app. The frontend lives in `index_pdf.html` (single self-contained file). A Node.js Express server at port 3000 (`server.js`) handles `POST /api/summarize` which accepts `{ text: string }` and returns `{ title, keyPoints, mainTopics, conclusion, wordCount }`.

**Why:** vibeCoding study series learning project demonstrating AI + file processing integration with a pure frontend (no framework) pattern.

**How to apply:** When modifying or extending this project, keep everything in the single HTML file. Use PDF.js 3.11.174 from CDN. All API calls use relative URLs (no hardcoded localhost). The state machine is: `idle → file-selected → extracting → summarizing → complete | error`. CSS custom properties follow the indigo (`#4f46e5`) color scheme defined in the file.
