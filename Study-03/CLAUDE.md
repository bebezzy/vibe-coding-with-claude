# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Vanilla JavaScript General Knowledge Quiz Game** (상식 퀴즈 게임). No frameworks, no build tools — pure HTML/CSS/JS that runs by opening `index.html` directly in a browser.

## Running the Project

No build step required. Open `index.html` in a browser directly, or use a local server:

```bash
# Using Python
python -m http.server 8080

# Using Node.js (npx)
npx serve .
```

## Target File Structure

The project is designed to consist of exactly 3 files:

- `index.html` — Full HTML structure and markup
- `style.css` — Styling and layout
- `app.js` — All game logic, quiz data (40 questions), and localStorage handling

## Architecture

All game state and logic lives in `app.js` with no external dependencies.

**Key systems:**
- **Screen management:** Multiple `<div>` screens (start, quiz, result) toggled via CSS class or `display` style
- **Quiz data:** 40 hardcoded general knowledge questions as a JS array
- **Persistence:** `localStorage` for saving scores and leaderboard rankings
- **Game flow:** Start screen → Quiz question → Immediate answer feedback → Next question → Results/Leaderboard

## Implementation Reference

The `.docx` files in this directory contain the full PRD and step-by-step Claude Code prompts for building this project:

- `상식_퀴즈게임_PRD.docx` — Product Requirements Document
- `상식퀴즈_VanillaJS_PRD.docx` — Vanilla JS specific PRD
- `상식퀴즈_ClaudeCode_VanillaJS_프롬프트.docx` — Implementation prompts (Vanilla JS)
- `상식퀴즈_ClaudeCode_구현프롬프트.docx` — Implementation prompts (general)

##퀴즈 문제 교차 검증 가이드라인
퀴즈 문제 교차 검증 가이드라인

모든 문제 작성 시 확인 사항
1. 정답이 하나 뿐인가?
 - 다른 해석 가능 시 조건 명시(예: 면적 기준, 2024년 기준)
2. 최상급 표현에 기준이 있는가?
 - '가장 큰', '최초의' 등 표현에 측정 기준 명시
3. 시간과 범위가 명확한가?
 - 변할 수 있는 정보는 시점 명시
 - 지리적, 분류적 범위 한정
4. 교차 검증했는가?
 - 의심스러운 정보는 2개 이상 출처 확인
 - 논란 있는 내용은 주류 학설 기준