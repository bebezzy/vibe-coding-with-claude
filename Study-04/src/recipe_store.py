import json
import re
import uuid
import base64
from datetime import datetime
from pathlib import Path

PROFILES_DIR = Path("data/profiles")
THUMBNAILS_DIR = Path("data/thumbnails")

PROFILES_DIR.mkdir(parents=True, exist_ok=True)
THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)


def _sanitize_nickname(nickname: str) -> str:
    """닉네임에서 경로 구분자 및 위험 문자를 제거한다."""
    # 알파벳, 숫자, 한글, 밑줄, 하이픈만 허용
    return re.sub(r"[^\w\-가-힣]", "_", nickname)


def _profile_path(nickname: str) -> Path:
    # B5: 경로 순회 취약점 방지 — sanitize 후 resolve로 디렉터리 이탈 검증
    safe_name = _sanitize_nickname(nickname)
    candidate = (PROFILES_DIR / f"{safe_name}.json").resolve()
    profiles_resolved = PROFILES_DIR.resolve()
    if not str(candidate).startswith(str(profiles_resolved)):
        raise ValueError(f"유효하지 않은 닉네임: {nickname!r}")
    return candidate


# ── 프로필 CRUD ───────────────────────────────────────────────

def profile_exists(nickname: str) -> bool:
    return _profile_path(nickname).exists()


def load_profile(nickname: str) -> dict | None:
    path = _profile_path(nickname)
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_profile(profile: dict) -> None:
    path = _profile_path(profile["nickname"])
    with open(path, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)


def create_profile(nickname: str, diet: str = "일반", allergies: list = None) -> dict:
    profile = {
        "nickname": nickname,
        "diet_preference": diet,
        "allergies": allergies or [],
        "created_at": datetime.now().isoformat(),
        "recipes": [],
    }
    save_profile(profile)
    return profile


def update_profile_settings(nickname: str, diet: str, allergies: list) -> dict:
    # B6: load_profile None 반환 시 TypeError 방지
    profile = load_profile(nickname)
    if profile is None:
        raise ValueError(f"프로필을 찾을 수 없습니다: {nickname!r}")
    profile["diet_preference"] = diet
    profile["allergies"] = allergies
    save_profile(profile)
    return profile


def list_profiles() -> list[str]:
    return [p.stem for p in PROFILES_DIR.glob("*.json")]


# ── 레시피 CRUD ───────────────────────────────────────────────

def add_recipe(nickname: str, recipe: dict, thumbnail_bytes: bytes | None,
               source_ingredients: list) -> dict:
    """레시피를 프로필에 추가. 동일 이름 중복 방지."""
    # B6: load_profile None 반환 시 TypeError 방지
    profile = load_profile(nickname)
    if profile is None:
        raise ValueError(f"프로필을 찾을 수 없습니다: {nickname!r}")

    # 중복 확인
    existing_names = [r["name"] for r in profile["recipes"]]
    if recipe["name"] in existing_names:
        return profile  # 이미 존재

    recipe_id = str(uuid.uuid4())

    # 썸네일 저장
    thumbnail_path = None
    if thumbnail_bytes:
        thumb_file = THUMBNAILS_DIR / f"{recipe_id}.jpg"
        with open(thumb_file, "wb") as f:
            f.write(thumbnail_bytes)
        thumbnail_path = str(thumb_file)

    entry = {
        "id": recipe_id,
        "name": recipe.get("name", ""),
        "saved_at": datetime.now().isoformat(),
        "rating": 0,
        "memo": "",
        "thumbnail": thumbnail_path,
        "ingredients": recipe.get("ingredients", []),
        "steps": recipe.get("steps", []),
        "calories": recipe.get("calories"),
        "time": recipe.get("time"),
        "servings": recipe.get("servings"),
        "source_ingredients": source_ingredients,
    }

    profile["recipes"].append(entry)
    save_profile(profile)
    return profile


def update_recipe(nickname: str, recipe_id: str, rating: int = None,
                  memo: str = None) -> dict:
    # B6: load_profile None 반환 시 TypeError 방지
    profile = load_profile(nickname)
    if profile is None:
        raise ValueError(f"프로필을 찾을 수 없습니다: {nickname!r}")
    for r in profile["recipes"]:
        if r["id"] == recipe_id:
            if rating is not None:
                r["rating"] = rating
            if memo is not None:
                r["memo"] = memo
            break
    save_profile(profile)
    return profile


def delete_recipe(nickname: str, recipe_id: str) -> dict:
    # B6: load_profile None 반환 시 TypeError 방지
    profile = load_profile(nickname)
    if profile is None:
        raise ValueError(f"프로필을 찾을 수 없습니다: {nickname!r}")
    # 썸네일 파일 삭제
    for r in profile["recipes"]:
        if r["id"] == recipe_id and r.get("thumbnail"):
            thumb = Path(r["thumbnail"])
            if thumb.exists():
                thumb.unlink()
    profile["recipes"] = [r for r in profile["recipes"] if r["id"] != recipe_id]
    save_profile(profile)
    return profile


def get_thumbnail_b64(thumbnail_path: str | None) -> str | None:
    """썸네일 파일을 base64로 반환 (Streamlit 이미지 표시용)."""
    if not thumbnail_path:
        return None
    path = Path(thumbnail_path)
    if not path.exists():
        return None
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()
