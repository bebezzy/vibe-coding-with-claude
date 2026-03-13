# PRD Step 1 — 냉장고 이미지 업로드 & 재료 인식

## 목표
사용자가 냉장고 사진을 업로드하면, OpenRouter의 `google/gemma-3-27b-it:free` 비전 모델이 이미지를 분석해 식재료 목록을 추출한다.

---

## 기능 요구사항

### FR-1. 이미지 업로드
- Streamlit `st.file_uploader`로 이미지 파일(JPG, JPEG, PNG, WEBP) 업로드
- 업로드된 이미지를 화면에 미리보기로 표시
- 파일 크기 제한: 10MB 이하

### FR-2. 이미지 → 재료 인식 (Vision API 호출)
- 업로드 이미지를 base64로 인코딩해 OpenRouter API에 전달
- 모델: `google/gemma-3-27b-it:free`
- 프롬프트 방향:
  - 이미지에서 식별 가능한 식재료 이름을 목록으로 추출
  - 수량/상태(신선도 등)가 보이면 함께 기록
  - 인식 불가 항목은 제외
- API 요청 형식: OpenRouter `/chat/completions` (multimodal content 배열)

### FR-3. 인식 결과 표시
- 추출된 재료를 화면에 리스트 형태로 표시
- 사용자가 재료를 수동으로 추가/삭제할 수 있는 편집 UI 제공
- 최종 확정된 재료 목록을 Streamlit `session_state`에 저장 (다음 단계로 전달)

### FR-4. 오류 처리
- API rate limit(429): 사용자에게 안내 메시지 표시 후 재시도 버튼 노출
- 이미지 분석 실패: 에러 내용 표시 및 재업로드 유도
- 네트워크 오류: 타임아웃 30초, 실패 시 에러 메시지

---

## 기술 스택

| 항목 | 내용 |
|------|------|
| UI 프레임워크 | Streamlit |
| API 클라이언트 | `requests` 또는 `httpx` (Python) |
| 이미지 처리 | `Pillow` (base64 인코딩) |
| 환경변수 | `python-dotenv` (`.env`에서 `OPENROUTER_API_KEY` 로드) |
| 상태 관리 | `st.session_state` |

---

## 데이터 흐름

```
[사용자] 이미지 업로드
    ↓
[Streamlit] base64 인코딩
    ↓
[OpenRouter API] google/gemma-3-27b-it:free (Vision)
    ↓
[응답] 재료 목록 (JSON 또는 텍스트)
    ↓
[Streamlit] 파싱 → 편집 가능한 리스트 표시
    ↓
[session_state] ingredients: List[str] 저장
```

---

## API 요청 스펙

```python
{
  "model": "google/gemma-3-27b-it:free",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "image_url",
          "image_url": {
            "url": "data:image/jpeg;base64,{base64_string}"
          }
        },
        {
          "type": "text",
          "text": "이 냉장고 사진에서 보이는 식재료를 모두 찾아서 JSON 배열로 반환해주세요. 형식: {\"ingredients\": [\"재료1\", \"재료2\", ...]}"
        }
      ]
    }
  ]
}
```

---

## 완료 조건 (Definition of Done)

- [ ] 이미지 업로드 → 재료 리스트 추출 end-to-end 동작
- [ ] session_state에 `ingredients` 키로 재료 목록 저장
- [ ] 재료 수동 편집 (추가/삭제) 동작
- [ ] rate limit 및 오류 상황에서 크래시 없이 안내 메시지 표시
- [ ] `streamlit run app.py` 한 줄로 실행 가능
