/**
 * api.js
 * 일기 텍스트의 감정 분석과 공감 메시지를 생성하는 클라이언트 모듈.
 *
 * 변경 내역:
 *   - OpenRouter API를 직접 호출하던 방식에서
 *     서버의 POST /api/analyze 엔드포인트를 통해 호출하는 방식으로 변경.
 *   - API 키는 서버(server.js)에서 관리하며, 브라우저에는 절대 노출되지 않습니다.
 */

// ---------------------------------------------------------------------------
// 상수
// ---------------------------------------------------------------------------

// 서버 프록시 엔드포인트 (API 키는 서버에서 주입)
const ANALYZE_ENDPOINT = "/api/analyze";

// 응답 필드 목록 (문서화 목적)
// { emotion, emotionEmoji, intensity, empathyMessage, affirmation }

// ---------------------------------------------------------------------------
// 에러 분류 (서버로부터 받은 에러 코드 → 사용자 메시지)
// ---------------------------------------------------------------------------

/**
 * 서버(/api/analyze)의 HTTP 상태 코드를 사용자 친화적 에러로 변환합니다.
 * 실제 에러 메시지는 서버가 { error: string } JSON으로 반환합니다.
 * @param {number} status
 * @param {string} serverMessage - 서버가 반환한 error 문자열
 * @returns {Error}
 */
function classifyServerError(status, serverMessage) {
  // 서버가 보내온 메시지를 그대로 사용 (서버에서 이미 한국어로 분류됨)
  if (serverMessage) {
    return new Error(serverMessage);
  }
  // 폴백: 메시지가 없을 때
  switch (status) {
    case 401: return new Error("API 키가 유효하지 않습니다. 서버 설정을 확인해 주세요.");
    case 402: return new Error("OpenRouter 크레딧이 부족합니다. 충전 후 다시 시도해 주세요.");
    case 429: return new Error("요청 한도(Rate Limit)에 도달했습니다. 잠시 후 다시 시도해 주세요.");
    case 503: return new Error("현재 모델 서버가 일시적으로 사용 불가 상태입니다. 잠시 후 다시 시도해 주세요.");
    default:  return new Error(`서버 오류가 발생했습니다. (HTTP ${status})`);
  }
}

// ---------------------------------------------------------------------------
// 핵심 함수
// ---------------------------------------------------------------------------

/**
 * 일기 텍스트를 서버의 /api/analyze 엔드포인트를 통해 분석하여
 * 감정 정보와 공감 메시지를 반환합니다.
 *
 * OpenRouter API 키는 서버에서 관리하며 브라우저에 노출되지 않습니다.
 *
 * @param {string} diaryText - 사용자가 입력한 오늘의 일기 (한 줄)
 * @param {string} [apiKey]  - 하위 호환성을 위해 유지되나 더 이상 사용하지 않습니다.
 *                             서버가 .env 의 OPENROUTER_API_KEY 를 사용합니다.
 * @returns {Promise<{
 *   emotion: string,
 *   emotionEmoji: string,
 *   intensity: number,
 *   empathyMessage: string,
 *   affirmation: string
 * }>}
 * @throws {Error} 네트워크 오류 / 서버 오류 / Rate Limit 등
 */
async function analyzeDiaryEntry(diaryText, apiKey) { // apiKey 매개변수는 무시됨
  // ── 입력 검증 ────────────────────────────────────────────────────────────
  if (!diaryText || typeof diaryText !== "string" || diaryText.trim() === "") {
    throw new Error("일기 내용이 비어 있습니다. 오늘 있었던 일을 입력해 주세요.");
  }

  // ── 서버 프록시 호출 ─────────────────────────────────────────────────────
  let response;
  try {
    response = await fetch(ANALYZE_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ diaryText }),
    });
  } catch (networkError) {
    throw new Error(
      `네트워크 오류가 발생했습니다. 서버가 실행 중인지 확인해 주세요. (${networkError.message})`
    );
  }

  // ── 서버 에러 처리 ───────────────────────────────────────────────────────
  if (!response.ok) {
    let serverMessage = "";
    try {
      const errorBody = await response.json();
      serverMessage = errorBody?.error ?? "";
    } catch {
      // 바디 파싱 실패는 무시
    }
    throw classifyServerError(response.status, serverMessage);
  }

  // ── 응답 파싱 ────────────────────────────────────────────────────────────
  let result;
  try {
    result = await response.json();
  } catch {
    throw new Error("서버 응답을 JSON으로 파싱하는 데 실패했습니다.");
  }

  // 서버가 이미 검증된 구조를 반환하므로 그대로 반환
  return {
    emotion:        result.emotion,
    emotionEmoji:   result.emotionEmoji,
    intensity:      result.intensity,
    empathyMessage: result.empathyMessage,
    affirmation:    result.affirmation,
  };
}

// ---------------------------------------------------------------------------
// 모듈 내보내기 (브라우저 인라인 시에는 이 블록을 제거하거나 조건부 처리)
// ---------------------------------------------------------------------------

if (typeof module !== "undefined" && module.exports) {
  module.exports = { analyzeDiaryEntry };
}
