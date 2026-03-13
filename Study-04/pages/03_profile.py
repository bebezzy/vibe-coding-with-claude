import json
from datetime import datetime
import streamlit as st
from src.recipe_store import (
    profile_exists, create_profile, load_profile, save_profile,
    update_profile_settings, add_recipe, update_recipe,
    delete_recipe, get_thumbnail_b64,
)

st.set_page_config(page_title="내 레시피북", page_icon="📖", layout="wide")
st.title("📖 내 레시피북")

# ── 3단계 진행 상태 표시 ──────────────────────────────────────
st.markdown(
    """
<div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">
  <span style="background:#e0e0e0;color:#999;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;">1</span>
  <span style="color:#999;">재료 인식</span>
  <span style="color:#ccc;margin:0 4px;">→</span>
  <span style="background:#e0e0e0;color:#999;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;">2</span>
  <span style="color:#999;">레시피 추천</span>
  <span style="color:#ccc;margin:0 4px;">→</span>
  <span style="background:#1f77b4;color:white;border-radius:50%;width:28px;height:28px;
               display:inline-flex;align-items:center;justify-content:center;font-weight:bold;">3</span>
  <strong>레시피북 저장</strong>
</div>
""",
    unsafe_allow_html=True,
)


# P1: 썸네일 파일 I/O를 캐싱해 목록 렌더링 시 반복 디스크 읽기 방지
@st.cache_data(ttl=300)
def _cached_thumbnail_b64(thumbnail_path: str | None) -> str | None:
    return get_thumbnail_b64(thumbnail_path)

DIET_OPTIONS = ["일반", "채식", "저칼로리", "고단백"]
SORT_OPTIONS = ["최신순", "별점순", "이름순"]
STAR_LABELS = {0: "미평가", 1: "⭐", 2: "⭐⭐", 3: "⭐⭐⭐", 4: "⭐⭐⭐⭐", 5: "⭐⭐⭐⭐⭐"}


# ── session_state 초기화 ──────────────────────────────────────
if "profile" not in st.session_state:
    st.session_state.profile = None
if "detail_recipe_id" not in st.session_state:
    st.session_state.detail_recipe_id = None


# ── 프로필 생성 폼 ────────────────────────────────────────────
def render_profile_form():
    st.subheader("프로필 만들기")
    st.caption(
        "닉네임을 입력하면 레시피를 저장하고 나중에 다시 불러올 수 있습니다. "
        "이전에 만든 닉네임을 입력하면 기존 레시피북을 이어서 사용할 수 있습니다."
    )

    with st.form("profile_form"):
        nickname = st.text_input("닉네임 *", placeholder="예: 요리왕")
        diet = st.selectbox("식단 선호도", DIET_OPTIONS)
        allergies_input = st.text_input(
            "알레르기 재료 (쉼표로 구분, 선택)",
            placeholder="예: 땅콩, 우유, 밀",
        )
        submitted = st.form_submit_button("프로필 생성", type="primary", use_container_width=True)

        if submitted:
            if not nickname.strip():
                st.error("닉네임을 입력해주세요. 레시피를 저장하려면 닉네임이 필요합니다.")
            else:
                nick = nickname.strip()
                allergies = [a.strip() for a in allergies_input.split(",") if a.strip()]
                # B4: 기존 프로필 덮어쓰기 방지 — 존재하면 로드, 없으면 생성
                if profile_exists(nick):
                    profile = load_profile(nick)
                    saved_count = len(profile.get("recipes", []))
                    msg = f"'{nick}' 레시피북을 불러왔습니다."
                    if saved_count:
                        msg += f" 저장된 레시피 {saved_count}개가 있습니다."
                    st.toast(msg, icon="👋")
                else:
                    profile = create_profile(nick, diet, allergies)
                    st.toast(f"'{nick}' 레시피북을 만들었습니다! 레시피를 저장해보세요.", icon="🎉")
                st.session_state.profile = profile
                # session_state에 저장된 레시피가 있으면 프로필에 자동 병합
                _flush_pending_recipes(profile)
                st.rerun()


def _flush_pending_recipes(profile: dict):
    """Step 2에서 session_state에 저장해둔 레시피를 프로필 JSON에 기록."""
    pending = st.session_state.get("saved_recipes", [])
    thumbnail_bytes = st.session_state.get("thumbnail_bytes")
    source_ings = st.session_state.get("ingredients", [])
    for recipe in pending:
        add_recipe(profile["nickname"], recipe, thumbnail_bytes, source_ings)
    if pending:
        names = ", ".join(r.get("name", "레시피") for r in pending)
        st.toast(f"레시피북에 저장했습니다: {names}", icon="✅")
        st.session_state.saved_recipes = []
        st.session_state.profile = load_profile(profile["nickname"])


# ── 프로필 설정 사이드바 ──────────────────────────────────────
def render_sidebar(profile: dict):
    with st.sidebar:
        st.subheader(f"👤 {profile['nickname']}")
        st.caption(f"가입일: {profile['created_at'][:10]}")
        st.divider()

        with st.expander("⚙️ 프로필 설정"):
            new_diet = st.selectbox("식단 선호도", DIET_OPTIONS,
                                    index=DIET_OPTIONS.index(profile.get("diet_preference", "일반")),
                                    key="sb_diet")
            new_allergies_str = st.text_input("알레르기 재료 (쉼표 구분)",
                                               value=", ".join(profile.get("allergies", [])),
                                               key="sb_allergy")
            if st.button("저장", key="save_settings"):
                allergies = [a.strip() for a in new_allergies_str.split(",") if a.strip()]
                updated = update_profile_settings(profile["nickname"], new_diet, allergies)
                st.session_state.profile = updated
                st.toast("프로필 설정을 저장했습니다.", icon="✅")
                st.rerun()

        st.divider()
        # JSON 내보내기
        export_data = json.dumps(profile, ensure_ascii=False, indent=2)
        st.download_button(
            label="📥 레시피북 내보내기 (JSON)",
            data=export_data.encode("utf-8"),
            file_name=f"{profile['nickname']}_recipes.json",
            mime="application/json",
            use_container_width=True,
        )
        st.divider()
        st.page_link("app.py", label="🧊 재료 인식하기", icon="🧊")
        st.page_link("pages/02_recipe.py", label="🍳 레시피 추천받기", icon="🍳")


# ── 레시피 상세 보기 ──────────────────────────────────────────
def render_detail(profile: dict, recipe_id: str):
    recipe = next((r for r in profile["recipes"] if r["id"] == recipe_id), None)
    if not recipe:
        st.session_state.detail_recipe_id = None
        st.rerun()
        return

    if st.button("← 목록으로"):
        st.session_state.detail_recipe_id = None
        st.rerun()

    st.subheader(recipe["name"])

    col1, col2 = st.columns([3, 1])
    with col1:
        # 썸네일 (P1: 캐시 래퍼 사용)
        thumb_b64 = _cached_thumbnail_b64(recipe.get("thumbnail"))
        if thumb_b64:
            st.image(f"data:image/jpeg;base64,{thumb_b64}", width=100)

        # 메타
        meta = []
        if recipe.get("time"):
            meta.append(f"⏱ {recipe['time']}분")
        if recipe.get("servings"):
            meta.append(f"👥 {recipe['servings']}인")
        if recipe.get("calories"):
            meta.append(f"🔥 {recipe['calories']}kcal")
        if meta:
            st.caption("  |  ".join(meta))

        st.markdown("**재료**")
        for ing in recipe.get("ingredients", []):
            st.markdown(f"- {ing}")

        st.markdown("**조리 순서**")
        for step in recipe.get("steps", []):
            st.markdown(step)

    with col2:
        st.markdown("**평가**")
        current_rating = recipe.get("rating", 0)
        new_rating = st.select_slider(
            "별점", options=[0, 1, 2, 3, 4, 5],
            value=current_rating,
            format_func=lambda x: STAR_LABELS[x],
            label_visibility="collapsed",
        )
        if new_rating != current_rating:
            update_recipe(profile["nickname"], recipe_id, rating=new_rating)
            st.session_state.profile = load_profile(profile["nickname"])
            st.rerun()

        st.markdown("**메모**")
        memo = st.text_area("메모", value=recipe.get("memo", ""),
                             placeholder="나만의 메모를 남겨보세요",
                             label_visibility="collapsed", height=120)
        if st.button("메모 저장", use_container_width=True):
            update_recipe(profile["nickname"], recipe_id, memo=memo)
            st.session_state.profile = load_profile(profile["nickname"])
            st.toast("메모를 저장했습니다.", icon="📝")

        st.divider()
        if st.button("🗑️ 레시피 삭제", use_container_width=True, type="secondary"):
            recipe_name = recipe.get("name", "레시피")
            delete_recipe(profile["nickname"], recipe_id)
            st.session_state.profile = load_profile(profile["nickname"])
            st.session_state.detail_recipe_id = None
            st.toast(f"'{recipe_name}'을(를) 삭제했습니다.", icon="🗑️")
            st.rerun()


# ── 레시피 목록 그리드 ────────────────────────────────────────
def render_recipe_list(profile: dict):
    recipes = profile.get("recipes", [])

    if not recipes:
        # Step 2에서 넘어온 pending 레시피 자동 저장 시도
        _flush_pending_recipes(profile)
        profile = st.session_state.profile or profile
        recipes = profile.get("recipes", [])

    col_search, col_sort = st.columns([3, 1])
    with col_search:
        query = st.text_input("🔍 검색", placeholder="레시피명 또는 재료명", label_visibility="collapsed")
    with col_sort:
        sort_by = st.selectbox("정렬", SORT_OPTIONS, label_visibility="collapsed")

    # 필터링
    if query:
        q = query.lower()
        recipes = [
            r for r in recipes
            if q in r["name"].lower()
            or any(q in ing.lower() for ing in r.get("ingredients", []))
            or any(q in ing.lower() for ing in r.get("source_ingredients", []))
        ]

    # 정렬
    if sort_by == "최신순":
        recipes = sorted(recipes, key=lambda r: r["saved_at"], reverse=True)
    elif sort_by == "별점순":
        recipes = sorted(recipes, key=lambda r: r.get("rating", 0), reverse=True)
    elif sort_by == "이름순":
        recipes = sorted(recipes, key=lambda r: r["name"])

    if not recipes:
        if query:
            st.info(f"'{query}'에 대한 검색 결과가 없습니다. 다른 검색어를 입력해보세요.")
        else:
            st.info(
                "아직 저장된 레시피가 없습니다. "
                "레시피 추천 페이지에서 마음에 드는 레시피를 저장해보세요! 🍳"
            )
            st.page_link("pages/02_recipe.py", label="레시피 추천받기  →", icon="🍳")
        return

    st.caption(f"총 {len(recipes)}개")

    # 3열 그리드
    cols = st.columns(3)
    for i, recipe in enumerate(recipes):
        with cols[i % 3]:
            with st.container(border=True):
                # 썸네일 (P1: 캐시 래퍼 사용)
                thumb_b64 = _cached_thumbnail_b64(recipe.get("thumbnail"))
                if thumb_b64:
                    st.image(f"data:image/jpeg;base64,{thumb_b64}", use_container_width=True)
                else:
                    st.markdown("🍽️")

                st.markdown(f"**{recipe['name']}**")
                st.caption(recipe["saved_at"][:10])

                rating = recipe.get("rating", 0)
                st.markdown(STAR_LABELS.get(rating, "미평가"))

                if st.button("자세히 보기", key=f"detail_{recipe['id']}", use_container_width=True):
                    st.session_state.detail_recipe_id = recipe["id"]
                    st.rerun()


# ── 메인 렌더링 ───────────────────────────────────────────────

# Step 2에서 pending 레시피가 있고 프로필도 있으면 자동 저장
if st.session_state.profile and st.session_state.get("saved_recipes"):
    _flush_pending_recipes(st.session_state.profile)

if st.session_state.profile is None:
    render_profile_form()
else:
    profile = st.session_state.profile
    render_sidebar(profile)

    if st.session_state.detail_recipe_id:
        render_detail(profile, st.session_state.detail_recipe_id)
    else:
        render_recipe_list(profile)
