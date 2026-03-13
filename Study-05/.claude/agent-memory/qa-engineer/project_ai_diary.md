---
name: AI 공감 다이어리 프로젝트 개요
description: Study-05 디렉토리에 있는 AI 공감 다이어리 앱의 기술 스택, 구조, QA 이력
type: project
---

Study-05는 단일 `index.html` 파일로 동작하는 AI 공감 다이어리 앱이다.
OpenRouter API (google/gemma-3-27b-it:free 모델)를 통해 일기 텍스트를 감정 분석하고 공감 메시지를 반환한다.

**Why:** 외부 서버 없이 브라우저에서 바로 실행 가능한 자급자족 HTML 파일로 구현.

**How to apply:** 코드 수정 시 Node.js API (require, module.exports, process.env) 사용 금지.
API 키는 UI + localStorage 방식으로만 처리. 외부 JS 파일 참조 없이 인라인 스크립트만 사용.

## 통합 이력 (2026-03-12)
- `api.js` + `ui_template.html` → `index.html` 통합 완료
- 수정된 버그 목록은 `feedback_qa_diary_bugs.md` 참조

## PDF AI 요약기 추가 (2026-03-12)
- `index_pdf.html` + `server.js`: PDF 업로드 → PDF.js 텍스트 추출 → `/api/summarize` → OpenRouter API 요약 흐름
- 서버: Express 4.x, `express.json({ limit: "1mb" })`, dotenv
- 엔드포인트: `POST /api/analyze` (일기 분석), `POST /api/summarize` (PDF 요약)
- PDF.js CDN 3.11.174, workerSrc 분리 설정 패턴 사용
- QA 최종 패스에서 수정된 버그: setState() animation reflow (feedback_qa_diary_bugs.md #7)
