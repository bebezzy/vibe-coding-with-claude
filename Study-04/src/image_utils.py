import base64
import io
from PIL import Image

MAX_SIZE_MB = 10
MAX_LONG_SIDE = 1024  # API 전송용 리사이즈 상한


def validate_size(file) -> bool:
    """업로드 파일이 10MB 이하인지 확인."""
    file.seek(0, 2)
    size_mb = file.tell() / (1024 * 1024)
    file.seek(0)
    return size_mb <= MAX_SIZE_MB


def to_base64(file, mime_type: str = "image/jpeg") -> str:
    """PIL Image 또는 파일 객체를 base64 data URL로 변환."""
    img = Image.open(file).convert("RGB")

    # 긴 변이 1024px 초과하면 비율 유지 리사이즈
    w, h = img.size
    if max(w, h) > MAX_LONG_SIDE:
        ratio = MAX_LONG_SIDE / max(w, h)
        img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def to_thumbnail(file, size: tuple = (100, 100)) -> bytes:
    """저장용 썸네일 bytes 반환."""
    img = Image.open(file).convert("RGB")
    img.thumbnail(size, Image.LANCZOS)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=80)
    return buffer.getvalue()
