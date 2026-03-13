---
name: AI 공감 다이어리 프로젝트
description: Study-05 작업 디렉토리의 AI 감정 분석 일기 앱 — 기술 스택, 설계 결정, 파일 구조 요약
type: project
---

Study-05는 AI 공감 다이어리 앱 프로젝트입니다. 사용자가 오늘 있었던 일을 한 줄로 입력하면 OpenRouter API(google/gemma-3-27b-it:free)를 통해 감정 분석과 공감 메시지를 생성합니다.

**Why:** vibe coding 학습 시리즈(Study-05)의 결과물로, 브라우저에서 바로 열 수 있는 단일 HTML 파일로 배포.

**How to apply:** 외부 서버나 패키지 없이 단일 index.html(또는 ui_template.html)로 동작해야 함. CDN만 허용(Google Fonts 등). 프레임워크 없음.

## 핵심 파일
- `api.js` — analyzeDiaryEntry 함수 원본 (ui_template.html에 인라인됨)
- `ui_template.html` — 완성된 단일 파일 UI (CSS + JS 인라인)

## 기술 스택
- 순수 HTML/CSS/JavaScript (프레임워크 없음)
- Google Fonts: Nanum Myeongjo + Noto Sans KR
- OpenRouter API: google/gemma-3-27b-it:free 모델

## 디자인 토큰
- 배경: #faf7f2 (베이지), 카드: #fffdf8, 노트: #fdf9f0
- 포인트: #c9956b (따뜻한 테라코타)
- 보조: #9ecfbf (민트 그린, 확언 박스)
- 폰트: Nanum Myeongjo(세리프 본문), Noto Sans KR(UI)

## API 응답 스키마
```json
{ "emotion": "string", "emotionEmoji": "string", "intensity": 1~5, "empathyMessage": "string", "affirmation": "string" }
```

## 주요 UI 함수 (전역)
- analyzeDiaryEntry(diaryText, apiKey) — API 호출
- displayResult(data) — 결과 렌더링
- showLoading() / hideLoading() — 로딩 상태
- showError(message) — 에러 표시
