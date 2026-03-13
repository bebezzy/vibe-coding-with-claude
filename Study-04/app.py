import json
import streamlit as st
from src.image_utils import validate_size, to_base64, to_thumbnail
from src.openrouter import chat, extract_text, OpenRouterError

MODEL = "google/gemma-3-27b-it:free"

st.set_page_config(
    page_title="냉장고 재료 인식",
    page_icon="🧊",
    layout="centered",
)

st.title("🧊 냉장고 재료 인식")
st.caption("냉장고 사진을 업로드하면 AI가 식재료를 자동으로 찾아드립니다.")

# ── 3단계 진행 상태 표시 ──────────────────────────────────────
st.markdown(
    """
<div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">
  <span style="background:#1f77b4;color:white;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;font-weight:bold;">1</span>
  <strong>재료 인식</strong>
  <span style="color:#ccc;margin:0 4px;">→</span>
  <span style="background:#e0e0e0;color:#999;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;">2</span>
  <span style="color:#999;">레시피 추천</span>
  <span style="color:#ccc;margin:0 4px;">→</span>
  <span style="background:#e0e0e0;color:#999;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;">3</span>
  <span style="color:#999;">레시피북 저장</span>
</div>
""",
    unsafe_allow_html=True,
)

# ── session_state 초기화 ──────────────────────────────────────
if "ingredients" not in st.session_state:
    st.session_state.ingredients = []
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "thumbnail_bytes" not in st.session_state:
    st.session_state.thumbnail_bytes = None


# ── 재료 파싱 헬퍼 ───────────────────────────────────────────
def parse_ingredients(text: str) -> list[str]:
    """모델 응답 텍스트에서 재료 목록 추출."""
    # JSON 형식 우선 파싱
    try:
        # 코드블록 제거
        cleaned = text.strip().strip("```json").strip("```").strip()
        data = json.loads(cleaned)
        if isinstance(data, dict) and "ingredients" in data:
            return [str(i).strip() for i in data["ingredients"] if str(i).strip()]
        if isinstance(data, list):
            return [str(i).strip() for i in data if str(i).strip()]
    except (json.JSONDecodeError, ValueError):
        pass

    # JSON 파싱 실패 시 줄바꿈/쉼표/번호 기반 분리
    lines = []
    for line in text.splitlines():
        line = line.strip().lstrip("-•*0123456789.)").strip()
        if line:
            lines.extend([x.strip() for x in line.split(",") if x.strip()])
    return lines


# ── 이미지 업로드 UI ─────────────────────────────────────────
uploaded = st.file_uploader(
    "냉장고 사진 업로드 (JPG, PNG, WEBP · 최대 10MB)",
    type=["jpg", "jpeg", "png", "webp"],
)

if uploaded:
    if not validate_size(uploaded):
        st.error("파일 크기가 10MB를 초과합니다. 다른 이미지를 선택해주세요.")
        st.stop()

    st.image(uploaded, caption="업로드된 이미지", use_container_width=True)

    analyze_btn = st.button("🔍 재료 분석 시작", type="primary", use_container_width=True)

    if analyze_btn:
        st.session_state.analysis_done = False
        st.session_state.ingredients = []

        with st.spinner("AI가 사진을 분석하고 재료를 찾는 중입니다... (최대 30초 소요)"):
            try:
                # P3: Image.open()을 한 번만 호출해 PIL 객체를 재사용
                from PIL import Image
                import io as _io
                uploaded.seek(0)
                pil_img = Image.open(uploaded).convert("RGB")

                # 썸네일 생성 (PIL 객체 직접 사용)
                thumb = pil_img.copy()
                thumb.thumbnail((100, 100), Image.LANCZOS)
                _buf = _io.BytesIO()
                thumb.save(_buf, format="JPEG", quality=80)
                st.session_state.thumbnail_bytes = _buf.getvalue()

                # base64 변환 (동일 PIL 객체 재사용)
                import base64 as _b64
                from src.image_utils import MAX_LONG_SIDE
                w, h = pil_img.size
                if max(w, h) > MAX_LONG_SIDE:
                    ratio = MAX_LONG_SIDE / max(w, h)
                    pil_img = pil_img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)
                _enc_buf = _io.BytesIO()
                pil_img.save(_enc_buf, format="JPEG", quality=85)
                encoded = _b64.b64encode(_enc_buf.getvalue()).decode("utf-8")
                image_data_url = f"data:image/jpeg;base64,{encoded}"

                response = chat(
                    model=MODEL,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {"url": image_data_url},
                                },
                                {
                                    "type": "text",
                                    "text": (
                                        "이 냉장고 사진에서 보이는 식재료를 모두 찾아서 "
                                        "JSON 형식으로만 반환해주세요. "
                                        '형식: {"ingredients": ["재료1", "재료2", ...]} '
                                        "수량이나 상태가 보이면 재료명에 포함해도 됩니다. "
                                        "JSON 외 다른 텍스트는 출력하지 마세요."
                                    ),
                                },
                            ],
                        }
                    ],
                )

                raw_text = extract_text(response)
                st.session_state.ingredients = parse_ingredients(raw_text)
                st.session_state.analysis_done = True

            except OpenRouterError as e:
                if e.code == 429:
                    st.warning(
                        "AI 서버가 잠시 바쁩니다. 1~2분 후 다시 시도해주세요. 🙏",
                        icon="⏳",
                    )
                elif e.code == 0:
                    st.error(
                        "인터넷 연결을 확인하고 다시 시도해주세요. "
                        "문제가 계속되면 잠시 후 재시도해 주세요. 📡"
                    )
                else:
                    st.error(
                        f"재료 인식 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요. "
                        f"(오류 코드: {e.code})"
                    )
            except TimeoutError:
                st.warning(
                    "AI 응답이 늦어지고 있습니다. 잠시 후 다시 시도해주세요. ⏱"
                )
            except Exception:
                st.error(
                    "예상치 못한 오류가 발생했습니다. "
                    "페이지를 새로고침하거나 잠시 후 다시 시도해주세요."
                )


# ── 인식 결과 & 편집 UI ──────────────────────────────────────
if st.session_state.analysis_done or st.session_state.ingredients:
    st.divider()
    st.subheader("🥦 인식된 재료 목록")

    if not st.session_state.ingredients:
        st.info(
            "사진에서 재료를 찾지 못했습니다. "
            "냉장고 문이 열린 사진이나 조명이 밝은 사진을 사용하면 더 잘 인식됩니다. "
            "아래에서 재료를 직접 추가해도 됩니다. 👇"
        )

    # 재료 삭제
    to_delete = []
    for i, ingredient in enumerate(st.session_state.ingredients):
        col1, col2 = st.columns([8, 1])
        with col1:
            st.markdown(f"- {ingredient}")
        with col2:
            if st.button("✕", key=f"del_{i}", help="삭제"):
                to_delete.append(i)

    for idx in sorted(to_delete, reverse=True):
        st.session_state.ingredients.pop(idx)
    if to_delete:
        st.rerun()

    # 재료 추가
    st.divider()
    col_input, col_add = st.columns([7, 2])
    with col_input:
        new_item = st.text_input("재료 직접 추가", placeholder="예: 두부 1모", label_visibility="collapsed")
    with col_add:
        if st.button("추가", use_container_width=True) and new_item.strip():
            st.session_state.ingredients.append(new_item.strip())
            st.rerun()

    # 다음 단계
    st.divider()
    if st.session_state.ingredients:
        st.success(
            f"총 **{len(st.session_state.ingredients)}가지** 재료가 확인되었습니다. "
            "재료 목록이 맞으면 아래 버튼을 눌러 레시피를 추천받으세요!"
        )
        st.page_link("pages/02_recipe.py", label="레시피 추천받기  →", icon="🍳")
    else:
        st.warning("재료를 하나 이상 추가한 뒤 다음 단계로 이동해주세요. 위 입력란에서 직접 추가할 수 있습니다.")
