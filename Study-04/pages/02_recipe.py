import json
import re
import streamlit as st
from src.openrouter import chat, extract_text, OpenRouterError

MODEL = "google/gemma-3-12b-it:free"

st.set_page_config(
    page_title="레시피 추천",
    page_icon="🍳",
    layout="centered",
)

st.title("🍳 레시피 추천")

# ── 3단계 진행 상태 표시 ──────────────────────────────────────
st.markdown(
    """
<div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">
  <span style="background:#e0e0e0;color:#999;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;">1</span>
  <span style="color:#999;">재료 인식</span>
  <span style="color:#ccc;margin:0 4px;">→</span>
  <span style="background:#1f77b4;color:white;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;font-weight:bold;">2</span>
  <strong>레시피 추천</strong>
  <span style="color:#ccc;margin:0 4px;">→</span>
  <span style="background:#e0e0e0;color:#999;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;">3</span>
  <span style="color:#999;">레시피북 저장</span>
</div>
""",
    unsafe_allow_html=True,
)

# ── Step 1 데이터 확인 ────────────────────────────────────────
if not st.session_state.get("ingredients"):
    st.warning(
        "아직 재료가 없습니다. "
        "먼저 냉장고 사진을 업로드해서 재료를 인식하거나 직접 입력해주세요."
    )
    st.page_link("app.py", label="재료 인식하러 가기  →", icon="🧊")
    st.stop()

ingredients = st.session_state.ingredients

# ── session_state 초기화 ──────────────────────────────────────
if "recipes" not in st.session_state:
    st.session_state.recipes = []
if "excluded_recipes" not in st.session_state:
    st.session_state.excluded_recipes = []
if "saved_recipes" not in st.session_state:
    st.session_state.saved_recipes = []


# ── JSON 파싱 헬퍼 ────────────────────────────────────────────
def parse_recipes(text: str) -> list[dict]:
    # 코드블록 제거
    cleaned = re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()

    # JSON 객체 추출 시도
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict) and "recipes" in data:
            return data["recipes"]
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass

    # 부분 JSON 탐색
    match = re.search(r'\{.*"recipes"\s*:\s*\[.*\]\s*\}', cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())["recipes"]
        except (json.JSONDecodeError, KeyError):
            pass

    return []


def build_prompt(ingredients: list, servings: int, time_limit: str,
                 diet: str, difficulty: str, excluded: list,
                 allergies: list = None) -> str:
    exclude_text = ""
    if excluded:
        exclude_text = f"\n이미 추천한 레시피는 제외해주세요: {', '.join(excluded)}"

    allergy_text = ""
    if allergies:
        allergy_text = f"\n반드시 제외할 알레르기 재료: {', '.join(allergies)}"

    time_map = {"15분 이내": 15, "30분 이내": 30, "1시간 이내": 60, "제한 없음": 999}
    # B7: KeyError 방지 — 알 수 없는 값은 999(제한 없음)로 폴백
    time_val = time_map.get(time_limit, 999)
    time_str = f"{time_val}분 이내" if time_val != 999 else "시간 제한 없음"

    return f"""보유 재료: {', '.join(ingredients)}
조건: 인원 {servings}명, 조리 시간 {time_str}, 식단 {diet}, 난이도 {difficulty}{allergy_text}{exclude_text}

위 재료로 만들 수 있는 레시피 2개를 아래 JSON 형식으로만 반환해주세요. JSON 외 다른 텍스트는 출력하지 마세요.
{{
  "recipes": [
    {{
      "name": "레시피명",
      "time": 30,
      "servings": {servings},
      "ingredients": ["재료1 1개", "재료2 100g"],
      "steps": ["1. 설명", "2. 설명"],
      "calories": 450
    }}
  ]
}}"""


# ── 사이드바: 재료 확인 ───────────────────────────────────────
_profile = st.session_state.get("profile")
_allergies = _profile.get("allergies", []) if _profile else []

with st.sidebar:
    st.subheader("🥦 인식된 재료")
    for ing in ingredients:
        st.markdown(f"- {ing}")
    st.page_link("app.py", label="재료 수정하기", icon="✏️")
    if _allergies:
        st.divider()
        st.caption(f"🚫 알레르기 제외: {', '.join(_allergies)}")


# ── 조건 입력 UI ─────────────────────────────────────────────
st.subheader("요리 조건 설정")

DIET_OPTIONS = ["일반", "채식", "저칼로리", "고단백"]
_default_diet = _profile.get("diet_preference", "일반") if _profile else "일반"

col1, col2 = st.columns(2)
with col1:
    servings = st.selectbox("인원 수", [1, 2, 3, 4, 5, 6], index=1, format_func=lambda x: f"{x}인")
    diet = st.selectbox("식단 유형", DIET_OPTIONS, index=DIET_OPTIONS.index(_default_diet))
with col2:
    time_limit = st.selectbox("조리 시간", ["15분 이내", "30분 이내", "1시간 이내", "제한 없음"], index=1)
    difficulty = st.selectbox("난이도", ["쉬움", "보통", "어려움"])

col_gen, col_re = st.columns(2)
with col_gen:
    generate_btn = st.button("🍽️ 레시피 추천받기", type="primary", use_container_width=True)
with col_re:
    regen_btn = st.button("🔄 다른 레시피 추천받기", use_container_width=True,
                          disabled=not st.session_state.recipes)


# ── API 호출 ─────────────────────────────────────────────────
def fetch_recipes(exclude_previous: bool = False):
    excluded = st.session_state.excluded_recipes if exclude_previous else []
    profile = st.session_state.get("profile")
    allergies = profile.get("allergies", []) if profile else []
    prompt = build_prompt(ingredients, servings, time_limit, diet, difficulty, excluded, allergies)

    with st.spinner("AI가 재료로 만들 수 있는 레시피를 찾는 중입니다... (최대 30초 소요)"):
        try:
            response = chat(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "당신은 전문 요리사입니다. 주어진 재료로 만들 수 있는 레시피를 JSON 형식으로만 제안해주세요.",
                    },
                    {"role": "user", "content": prompt},
                ],
            )
            raw = extract_text(response)
            parsed = parse_recipes(raw)

            if not parsed:
                st.error(
                    "AI가 레시피 형식으로 응답하지 못했습니다. "
                    "아래 버튼을 눌러 다시 시도해주세요."
                )
                with st.expander("AI 원본 응답 확인 (디버그용)"):
                    st.code(raw)
                return

            st.session_state.recipes = parsed
            # 다음 재생성 시 제외할 목록에 추가
            st.session_state.excluded_recipes.extend([r.get("name", "") for r in parsed])
            # P2: 무한 증가 방지 — 최근 20개만 유지
            st.session_state.excluded_recipes = st.session_state.excluded_recipes[-20:]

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
                    f"레시피 생성 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요. "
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


if generate_btn:
    st.session_state.excluded_recipes = []
    fetch_recipes(exclude_previous=False)

if regen_btn:
    fetch_recipes(exclude_previous=True)


# ── 레시피 없는 빈 상태 안내 ─────────────────────────────────
if not st.session_state.recipes:
    st.info(
        "조건을 설정한 후 '레시피 추천받기' 버튼을 눌러주세요. "
        "보유한 재료로 만들 수 있는 레시피를 AI가 추천해 드립니다. 🍽️"
    )

# ── 레시피 카드 표시 ──────────────────────────────────────────
if st.session_state.recipes:
    st.divider()
    st.subheader(f"추천 레시피 ({len(st.session_state.recipes)}개)")

    ingredient_set = {ing.split()[0] for ing in ingredients}  # 보유 재료 첫 단어 기준

    for idx, recipe in enumerate(st.session_state.recipes):
        with st.container(border=True):
            # 헤더
            col_title, col_badge = st.columns([7, 3])
            with col_title:
                st.markdown(f"### {recipe.get('name', '레시피')}")
            with col_badge:
                time_val = recipe.get("time")
                cal_val = recipe.get("calories")
                srv_val = recipe.get("servings")
                badges = []
                if time_val:
                    badges.append(f"⏱ {time_val}분")
                if srv_val:
                    badges.append(f"👥 {srv_val}인")
                if cal_val:
                    badges.append(f"🔥 {cal_val}kcal")
                st.markdown("&nbsp;&nbsp;".join(badges))

            # 재료
            st.markdown("**재료**")
            recipe_ings = recipe.get("ingredients", [])
            ing_cols = st.columns(2)
            for i, ing in enumerate(recipe_ings):
                # 보유 재료 강조 (B8: 부분 문자열 오탐 방지 — 정확한 첫 단어 일치)
                first_word = ing.split()[0] if ing.split() else ""
                is_owned = first_word in ingredient_set
                label = f"✅ {ing}" if is_owned else f"🛒 {ing}"
                ing_cols[i % 2].markdown(label)

            # 조리 순서
            st.markdown("**조리 순서**")
            for step in recipe.get("steps", []):
                st.markdown(f"{step}")

            # 저장 버튼
            already_saved = recipe.get("name") in [r.get("name") for r in st.session_state.saved_recipes]
            if already_saved:
                st.success("레시피북에 저장됨 ✓")
            else:
                if st.button("💾 레시피북에 저장하기", key=f"save_{idx}", use_container_width=True):
                    st.session_state.saved_recipes.append(recipe)
                    st.session_state.selected_recipe = recipe
                    st.toast(f"'{recipe.get('name')}' 레시피를 저장했습니다!", icon="✅")
                    st.rerun()

    # 저장된 레시피가 있으면 Step 3 안내
    if st.session_state.saved_recipes:
        st.divider()
        st.success(
            f"레시피 **{len(st.session_state.saved_recipes)}개**를 저장했습니다. "
            "레시피북에서 저장한 레시피를 확인하고 별점과 메모를 남겨보세요!"
        )
        st.page_link("pages/03_profile.py", label="내 레시피북 보기  →", icon="📖")
