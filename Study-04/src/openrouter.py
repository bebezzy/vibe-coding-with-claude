import json
import requests
from src.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL

HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
}

TIMEOUT = 30  # seconds


def chat(model: str, messages: list, **kwargs) -> dict:
    """
    OpenRouter /chat/completions 호출.
    성공 시 응답 dict 반환, 실패 시 예외 발생.
    """
    payload = {"model": model, "messages": messages, **kwargs}

    # B3: requests 전용 예외를 앱 레이어 예외로 변환
    try:
        resp = requests.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers=HEADERS,
            json=payload,
            timeout=TIMEOUT,
        )
    except requests.exceptions.Timeout:
        raise TimeoutError("요청 시간이 초과되었습니다.")
    except requests.exceptions.ConnectionError as e:
        raise OpenRouterError(code=0, message=f"연결 오류: {e}")

    # B1: 502 HTML 등 JSON이 아닌 응답 처리
    try:
        data = resp.json()
    except json.JSONDecodeError:
        raise OpenRouterError(
            code=resp.status_code,
            message=f"JSON이 아닌 응답 수신 (HTTP {resp.status_code})",
            raw=resp.text,
        )

    if not resp.ok:
        error = data.get("error", {})
        code = error.get("code", resp.status_code)
        message = error.get("message", "알 수 없는 오류")
        raise OpenRouterError(code=code, message=message, raw=data)

    return data


def extract_text(response: dict) -> str:
    """chat() 응답에서 텍스트 추출."""
    # B2: 빈 choices 또는 content 누락 처리
    try:
        return response["choices"][0]["message"]["content"]
    except (IndexError, KeyError) as e:
        raise OpenRouterError(
            code=0,
            message=f"응답에서 텍스트를 추출할 수 없습니다: {e}",
            raw=response,
        )


class OpenRouterError(Exception):
    def __init__(self, code, message, raw=None):
        self.code = code
        self.message = message
        self.raw = raw
        super().__init__(f"[{code}] {message}")
