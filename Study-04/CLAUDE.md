# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요
냉장고 사진에서 재료를 인식하고 레시피를 추천하는 Streamlit 웹 앱.
OpenRouter API를 통해 Google Gemma 멀티모달 모델을 사용한다.

## 실행 명령

```bash
# 앱 실행
streamlit run app.py

# 의존성 설치
pip install -r requirements.txt
```

## 환경변수
`.env` 파일에 `OPENROUTER_API_KEY` 설정 필요. `.env.example` 참고.

## 아키텍처

### 페이지 구조 (Streamlit multi-page)
- `app.py` — Step 1: 이미지 업로드 & 재료 인식 (`google/gemma-3-27b-it:free`)
- `pages/02_recipe.py` — Step 2: 레시피 생성 (`google/gemma-3-12b-it:free`)
- `pages/03_profile.py` — Step 3: 사용자 프로필 & 레시피 저장

### 공통 모듈 (`src/`)
- `config.py` — dotenv로 API 키 로드, 미설정 시 EnvironmentError
- `openrouter.py` — `chat()` 함수로 API 호출, `OpenRouterError` 예외로 오류 처리
- `image_utils.py` — base64 인코딩 (`to_base64`), 썸네일 생성 (`to_thumbnail`), 크기 검증
- `recipe_store.py` — (Step 3) 프로필/레시피 JSON CRUD (`data/profiles/`)

### 데이터 저장
- `data/profiles/{nickname}.json` — 사용자 프로필 & 저장 레시피
- `data/thumbnails/{id}.jpg` — 레시피 썸네일 이미지

### 상태 관리
Streamlit `session_state` 키:
- `ingredients: List[str]` — Step 1에서 확정된 재료 목록 (Step 2로 전달)
- `selected_recipe: dict` — Step 2에서 선택한 레시피 (Step 3로 전달)

## 모델 정보
| 단계 | 모델 | 용도 |
|------|------|------|
| Step 1 | `google/gemma-3-27b-it:free` | 이미지 → 재료 인식 (Vision) |
| Step 2 | `google/gemma-3-12b-it:free` | 재료 → 레시피 생성 (Text) |

Free 모델은 upstream rate limit(429) 발생 가능. `OpenRouterError.code == 429` 로 처리.
