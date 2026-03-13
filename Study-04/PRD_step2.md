# PRD Step 2 — 재료 기반 레시피 생성

## 목표
Step 1에서 추출된 재료 목록을 입력으로 받아, `google/gemma-3-12b-it:free` 모델이 맞춤 레시피를 생성하고 사용자에게 제안한다.

---

## 기능 요구사항

### FR-1. 레시피 생성 조건 입력
- Step 1의 `session_state.ingredients`를 자동으로 불러와 표시
- 추가 조건을 사용자가 선택할 수 있는 옵션 UI 제공:
  - 인원 수 (1~6인, 기본 2인)
  - 조리 시간 (15분 이내 / 30분 이내 / 1시간 이내 / 제한 없음)
  - 식단 유형 (일반 / 채식 / 저칼로리 / 고단백)
  - 요리 난이도 (쉬움 / 보통 / 어려움)

### FR-2. 레시피 생성 API 호출
- 모델: `google/gemma-3-12b-it:free`
- 재료 목록 + 사용자 조건을 조합해 프롬프트 구성
- 레시피 2~3개를 한 번에 생성 요청
- API 요청 중 Streamlit `st.spinner`로 로딩 표시

### FR-3. 레시피 결과 표시
- 각 레시피를 카드 형태로 표시하며 다음 항목 포함:
  - 레시피 이름
  - 예상 조리 시간 / 인원
  - 필요 재료 목록 (보유 재료 강조 표시)
  - 조리 순서 (번호 매긴 단계별 설명)
  - 칼로리 추정치 (모델이 제공하는 경우)
- 각 레시피에 **"저장하기"** 버튼 제공 (Step 3 연동)

### FR-4. 레시피 재생성
- "다른 레시피 추천받기" 버튼으로 새로운 추천 요청 가능
- 이전 결과와 중복되지 않도록 프롬프트에 제외 목록 포함

### FR-5. 오류 처리
- Step 1 데이터 없이 Step 2 접근 시 Step 1으로 리다이렉트 안내
- API 오류 처리는 Step 1과 동일 정책 적용

---

## 기술 스택

| 항목 | 내용 |
|------|------|
| UI 프레임워크 | Streamlit (multi-page: `pages/02_recipe.py`) |
| API 클라이언트 | `requests` 또는 `httpx` |
| 상태 관리 | `st.session_state` |
| 데이터 포맷 | 모델 응답을 JSON 파싱 후 구조화 |

---

## 데이터 흐름

```
[session_state] ingredients + 사용자 조건
    ↓
[프롬프트 빌더] 재료 + 조건 → 구조화된 프롬프트
    ↓
[OpenRouter API] google/gemma-3-12b-it:free
    ↓
[응답] 레시피 JSON 배열
    ↓
[Streamlit] 카드 UI로 레시피 표시
    ↓
[session_state] selected_recipe 저장 (Step 3 전달용)
```

---

## API 요청 스펙

```python
{
  "model": "google/gemma-3-12b-it:free",
  "messages": [
    {
      "role": "system",
      "content": "당신은 전문 요리사입니다. 주어진 재료로 만들 수 있는 레시피를 JSON 형식으로 제안해주세요."
    },
    {
      "role": "user",
      "content": """
        보유 재료: {ingredients}
        조건: 인원 {servings}명, 조리 시간 {time}분 이내, 식단 {diet_type}, 난이도 {difficulty}

        레시피 2개를 다음 JSON 형식으로 반환해주세요:
        {
          "recipes": [
            {
              "name": "레시피명",
              "time": 30,
              "servings": 2,
              "ingredients": ["재료1 1개", "재료2 100g"],
              "steps": ["1. ...", "2. ..."],
              "calories": 450
            }
          ]
        }
      """
    }
  ]
}
```

---

## 완료 조건 (Definition of Done)

- [ ] Step 1 재료 목록을 자동으로 불러와 레시피 생성 요청
- [ ] 조건 옵션 UI (인원/시간/식단/난이도) 동작
- [ ] 레시피 2개 이상 카드 형태로 표시
- [ ] "저장하기" 버튼이 session_state에 레시피 저장
- [ ] "다른 레시피 추천받기" 재생성 동작
- [ ] Step 1 없이 진입 시 안내 메시지 표시
