---
name: PDF AI 요약기 프로젝트 컨텍스트
description: Study-05 PDF AI 요약기(index_pdf.html) 프로젝트의 기술 스택, 아키텍처, 주요 의사결정 사항
type: project
---

PDF AI 요약기(PDF AI Summarizer) 프로젝트가 Study-05 워크스페이스에서 시작되었다.

**기술 스택**:
- 프론트엔드: 단일 HTML 파일 `index_pdf.html` (Vanilla JS, CDN 의존)
- PDF 텍스트 추출: PDF.js CDN (버전 3.11.174 고정)
- AI 요약: OpenRouter API — `google/gemma-3-27b-it:free` 모델
- 서버 프록시: 기존 `server.js` (Express, 포트 3000)에 `/api/summarize` 라우트 추가

**핵심 의사결정**:
- 서버에 `/api/summarize` 라우트를 추가 (기존 `/api/analyze`와 독립 동작)
- 텍스트 추출 한도: 최대 50페이지, 최대 50,000자 truncate
- AI 응답 포맷: `{ keyPoints: string[], mainTopics: string[], conclusion: string }`
- temperature: 0.3 (일관된 구조적 요약을 위해 낮게 설정)
- max_tokens: 1024

**PRD 파일 위치**: `D:/dev/workspace/vibeCoding/Study-05/PRD_pdf_summarizer.md`

**Why**: Study-05 vibe coding 시리즈 학습 산출물. AI + 파일 처리 통합 패턴 실증이 목적.

**How to apply**: 구현 작업 시 PRD의 FR-01~FR-07, 오류 코드 ERR-01~ERR-08, API 명세를 참조할 것.
