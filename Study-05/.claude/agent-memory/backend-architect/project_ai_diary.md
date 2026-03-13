---
name: AI 공감 다이어리 프로젝트
description: Study-05 워크스페이스의 AI 감정 공감 일기 앱 프로젝트 개요 및 설계 결정사항
type: project
---

Study-05 는 AI 공감 다이어리 앱을 구현하는 프로젝트다.
초기에는 브라우저 단일 파일 구조였으나, API 키 보안을 위해 Express 서버 프록시 구조로 전환됨.

**Why:** .env 의 API 키가 브라우저에 노출되는 보안 문제 해결. OpenRouter API 키를 서버에서만 관리.

**How to apply:** 브라우저는 /api/analyze 만 호출. 서버(server.js)가 .env 를 읽어 OpenRouter 호출을 프록시함. API 키는 절대 프론트엔드로 전달하지 않는다.

## 기술 스택
- 런타임: Node.js >= 18 (Express 서버)
- AI API: OpenRouter (https://openrouter.ai/api/v1/chat/completions)
- 모델: google/gemma-3-27b-it:free
- 의존성: express ^4.18, dotenv ^16 (node-fetch 불필요 - Node 18+ 내장 fetch 사용)

## 파일 구조
- `server.js` — Express 서버. dotenv 로드, 정적 파일 제공, POST /api/analyze 구현
- `api.js` — 브라우저 클라이언트 모듈. /api/analyze 를 호출 (OpenRouter 직접 호출 제거됨)
- `package.json` — express, dotenv 의존성
- `.env` — OPENROUTER_API_KEY (서버만 읽음, 절대 커밋 금지)
- `.env.example` — 키 템플릿 (커밋 가능)
- `index.html` — 프론트엔드 SPA (수정 없음, 프론트엔드-개발자 에이전트 담당)

## API 흐름
브라우저 → POST /api/analyze { diaryText } → server.js → OpenRouter API → 서버가 결과 반환 → 브라우저

## 핵심 함수
- `analyzeDiaryEntry(diaryText, apiKey?)` — apiKey 매개변수는 무시됨, /api/analyze 호출
  반환: { emotion, emotionEmoji, intensity(1~5), empathyMessage, affirmation }

## 서버 설계 결정사항
- `response_format: { type: "json_object" }` 사용으로 JSON 모드 강제
- `extractJSON()`, `validateResponse()` 를 server.js 에서 수행
- HTTP 상태별 사용자 친화적 에러 메시지 (401/402/429/503) — 서버가 한국어로 반환
- temperature: 0.7, max_tokens: 512
- 포트: 3000 (환경변수 PORT 로 재정의 가능)
- 실행: npm install && node server.js
