---
name: PDF Summarize Prompt Engineering Decisions
description: Prompt and parameter choices for the /api/summarize endpoint using Gemma 3 27B on OpenRouter
type: project
---

The /api/summarize endpoint uses google/gemma-3-27b-it:free via OpenRouter to produce a structured JSON summary of PDF text.

**Why:** Prompt language should match the model's instruction-following language cues. The original English system prompt produced inconsistent Korean output; a full Korean system prompt with numbered rules yields better compliance.

**Key decisions:**
- System prompt written entirely in Korean — Gemma 3 IT follows Korean instructions more reliably when Korean is the target output language.
- Explicit rule: "원문이 영어나 다른 언어여도 한국어로 번역" — covers PDFs in non-Korean languages.
- Rule 7 handles very short texts (under 100 words) — instructs model to still fill all fields rather than return sparse or empty arrays.
- User message wraps input with `[입력 텍스트 시작]` / `[입력 텍스트 끝]` delimiters — helps the model distinguish document content from instructions.
- temperature: 0.3 — correct for structured JSON output.
- max_tokens raised from 1024 → 1536 — 1024 is tight for a full JSON with 5 key points and a 3-sentence conclusion in Korean; 1536 gives safe headroom.
- response_format: { type: "json_object" } is already set — keeps at it.

**coerceSummarizeResponse (new helper):**
- Runs before validateSummarizeResponse.
- Converts keyPoints/mainTopics string → array by splitting on `\n`, `,`, `·`, `•`.
- Falls back wordCount to server-side word count of input text if AI omits it or returns non-number.
- title/conclusion get safe fallback strings if missing.
- Only throws when an array field cannot be recovered at all.

**How to apply:** When touching /api/summarize prompts in future conversations, preserve the all-Korean system prompt structure and the two-phase coerce→validate pipeline.
