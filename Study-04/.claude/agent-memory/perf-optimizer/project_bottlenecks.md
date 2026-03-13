---
name: project_bottlenecks
description: Identified bugs and performance bottlenecks in the fridge ingredient recognition Streamlit app, and their fixes
type: project
---

Bugs and performance issues found and fixed in this codebase (2026-03-12).

**Why:** Code review surfaced 8 bugs (B1-B8) and 3 performance issues (P1-P3) across src/ and pages/.

**How to apply:** Use this as a reference when future changes touch these modules.

## Bugs Fixed

- B1 (openrouter.py): `resp.json()` could throw `json.JSONDecodeError` on 502 HTML responses. Fixed with try/except → `OpenRouterError`.
- B2 (openrouter.py): `extract_text()` could throw `IndexError`/`KeyError` on empty `choices`. Fixed with try/except → `OpenRouterError`.
- B3 (openrouter.py): `requests.exceptions.Timeout` was not caught (only built-in `TimeoutError` was). Fixed by catching both `requests.exceptions.Timeout` → `TimeoutError` and `requests.exceptions.ConnectionError` → `OpenRouterError`.
- B4 (03_profile.py): `create_profile()` overwrote existing profiles on duplicate nickname. Fixed by checking `profile_exists()` first and loading instead of creating.
- B5 (recipe_store.py): Path traversal vulnerability in `_profile_path()`. Fixed with `_sanitize_nickname()` regex and `.resolve()` boundary check against `PROFILES_DIR`.
- B6 (recipe_store.py): `update_profile_settings`, `update_recipe`, `delete_recipe`, `add_recipe` did not guard against `load_profile()` returning `None`. Fixed with explicit `if profile is None: raise ValueError(...)`.
- B7 (02_recipe.py): `time_map[time_limit]` could raise `KeyError`. Fixed with `.get(time_limit, 999)`.
- B8 (02_recipe.py): Ingredient highlight used `any(first_word in owned ...)` (substring), causing false positives. Fixed with exact set membership: `first_word in ingredient_set`.

## Performance Issues Fixed

- P1 (03_profile.py): `get_thumbnail_b64()` performed disk I/O on every render for every recipe card. Fixed by wrapping with `@st.cache_data(ttl=300)` as `_cached_thumbnail_b64()` in `03_profile.py` (keeping `src/` free of Streamlit dependency).
- P2 (02_recipe.py): `excluded_recipes` list grew unboundedly on repeated "다른 레시피 추천받기" clicks. Fixed by slicing to last 20 entries after each extend.
- P3 (app.py): `to_thumbnail()` and `to_base64()` each called `Image.open()` separately. Fixed by opening image once into a PIL object and reusing it for both thumbnail and base64 encoding inline.
