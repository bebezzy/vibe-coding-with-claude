---
name: AI 공감 다이어리 QA 수정 이력
description: ui_template.html → index.html 통합 시 발견 및 수정한 버그 패턴
type: feedback
---

## 수정된 버그 패턴 (2026-03-12)

### 1. XSS 취약점 - innerHTML에 이스케이프 없는 동적 값 삽입
`entry.emoji`, `entry.time`이 `escapeHtml()` 없이 `innerHTML` 템플릿 리터럴에 직접 삽입됨.
`entry.text`, `entry.emotion`은 이미 처리되어 있었으나 emoji/time은 누락.

**Why:** API 응답에서 반환되는 모든 문자열은 신뢰할 수 없으므로 HTML에 삽입 시 반드시 이스케이프 필요.

**How to apply:** innerHTML 템플릿 리터럴에 삽입하는 모든 동적 값에 escapeHtml() 적용.
결과 표시(displayResult)는 textContent를 우선 사용하고, innerHTML이 불가피한 경우만 escapeHtml 적용.

### 2. CSS animation 단축 속성에 CSS 변수 사용 시 파싱 오류
`animation: fade-slide-up 0.5s var(--transition-slow) both` 에서
`--transition-slow: 400ms cubic-bezier(0.16, 1, 0.3, 1)` 값이 확장되면
`animation` 단축 속성 파서가 두 번째 `<time>` 위치를 `easing-function`으로 파싱하여
`animation-delay` 처리가 불명확해짐.

**Why:** CSS animation 단축 속성에서 easing-function을 포함한 변수를 삽입하면
일부 파서에서 timing-function과 delay 순서 파악이 혼동될 수 있음.

**How to apply:** animation 단축 속성에는 CSS 변수 대신 `cubic-bezier(...)` 값을 직접 명시.
transition 속성에는 변수 사용 가능.

### 3. result-section 초기 CSS opacity:0 + display:none 조합
`.result-section`에 `opacity: 0; transform: translateY(12px)` 초기 스타일을 두면
`is-visible` 추가 시 animation-fill-mode:both에만 의존하게 되어
접근성 설정(prefers-reduced-motion)이나 일부 브라우저에서 결과가 보이지 않을 위험.

**Fix:** `.result-section`에서 `opacity:0` 초기값 제거, `.result-section.is-visible`에 `opacity: 1` 명시.

### 5. server.js 리팩터링 후 index.html 내 응답 파싱 로직 미동기화 (2026-03-12)

server.js 가 `/api/analyze` 에서 flat JSON `{emotion, emotionEmoji, intensity, empathyMessage, affirmation}` 을 반환하도록 변경됐으나,
index.html 의 `analyzeDiaryEntry()` 는 기존 OpenRouter 직접 호출 코드에서 쓰이던 `responseData.choices[0].message.content` 경로를 여전히 참조하고 있었음.
결과: 서버 응답이 정상이어도 "API 응답 구조가 올바르지 않습니다" 에러 발생, 앱이 완전히 동작 불가.

**Why:** api.js 와 index.html 인라인 스크립트가 별도로 존재하고, 인라인 스크립트가 독립적으로 업데이트되지 않았음.

**How to apply:** 서버 응답 구조 변경 시 index.html 인라인 script 의 파싱 로직도 함께 검토. 서버가 flat JSON 을 반환하면 클라이언트는 `result.emotion` 등 직접 접근.

### 6. server.js 추가 시 .gitignore 누락 — .env 파일 노출 위험 (2026-03-12)

서버 기반 구조로 전환하면서 .env 파일에 실제 API 키를 저장하게 됐으나 .gitignore 가 없어 API 키가 버전 관리에 포함될 위험이 있었음.

**Why:** server.js / .env 는 항상 세트. server.js 가 생성되면 .gitignore 도 함께 생성해야 함.

**How to apply:** Node.js 서버가 추가되는 모든 PR 에서 .gitignore 존재 여부를 반드시 확인.

### 7. setState() 에서 같은 DOM 섹션을 재사용하는 상태 전환 시 animation reflow 버그 (2026-03-12)

`index_pdf.html` 에서 `'extracting'` → `'summarizing'` 전환 시 두 상태 모두 `section-progress` 를 사용.
기존 `setState()` 는 무조건 `el.classList.remove('is-visible') → void el.offsetWidth → add` 시퀀스를 실행하여
`fade-slide-up` 애니메이션이 강제 재실행되고 progress bar 가 0 위치로 시각적으로 초기화됨.

**Why:** 애니메이션 재실행 reflow 는 섹션이 실제로 바뀔 때만 필요. 같은 section ID 를 공유하는 두 상태 간 전환에서는 이미 visible 상태이므로 reflow 가 역효과를 냄.

**Fix:** `setState()` 진입 시 `prevSectionId` 를 저장하고, `targetId !== prevSectionId` 일 때만 reflow 수행.

**How to apply:** 여러 논리적 상태가 하나의 DOM 섹션을 공유하는 설계에서는 항상 이 패턴 적용.

### 4. renderHistory()의 emptyMsg DOM 참조 패턴
원본 코드: HTML에 `id="history-empty-msg"` 요소를 두고, `list.innerHTML = ""`로 초기화 후
`appendChild(emptyMsg)`로 재삽입하는 패턴.
`innerHTML = ""`이 emptyMsg를 DOM에서 제거하여 재사용하는 구조가 혼란스러움.

**Fix:** `list.innerHTML = ""`으로 통일 후, 빈 상태 시 `createElement`로 새 li를 생성하는 방식으로 단순화.
