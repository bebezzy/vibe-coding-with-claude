/**
 * server.js
 * Express 서버: OpenRouter API 키를 서버 측에서 관리합니다.
 * 실행: node server.js  (기본 포트: 3000)
 */

"use strict";

require("dotenv").config();

const express = require("express");
const path    = require("path");

const PORT                = process.env.PORT || 3000;
const OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions";
const MODEL_ID            = "google/gemma-3-27b-it:free";

const RESPONSE_SCHEMA = {
  emotion:        "string",
  emotionEmoji:   "string",
  intensity:      "number",
  empathyMessage: "string",
  affirmation:    "string",
};

const SYSTEM_PROMPT = `당신은 따뜻하고 공감 능력이 뛰어난 심리 상담사입니다.
사용자가 오늘 있었던 일을 짧게 적으면, 그 속에 담긴 감정을 예민하게 포착하고
어떤 판단도 없이 진심으로 공감해 주세요.

응답 규칙:
1. 반드시 아래 JSON 형식 **만** 반환하세요. 마크다운 코드블록, 설명 문구, 추가 텍스트는 절대 포함하지 마세요.
2. 모든 문자열 값은 한국어로 작성하세요.
3. intensity 는 1(매우 약함) ~ 5(매우 강함) 사이의 정수입니다.
4. empathyMessage 는 2~3 문장으로, 따뜻하고 위로가 되는 어조를 유지하세요.
5. affirmation 은 한 문장 이내의 짧고 힘이 되는 확언이어야 합니다.

반환 형식:
{
  "emotion": "<감정 레이블>",
  "emotionEmoji": "<이모지>",
  "intensity": <1~5 정수>,
  "empathyMessage": "<공감·위로 메시지>",
  "affirmation": "<긍정 확언>"
}`;

function extractJSON(raw) {
  const start = raw.indexOf("{");
  const end   = raw.lastIndexOf("}");
  if (start === -1 || end === -1 || end < start) {
    throw new Error("응답에서 JSON 객체를 찾을 수 없습니다.");
  }
  return raw.slice(start, end + 1);
}

function validateResponse(obj) {
  for (const [key, expectedType] of Object.entries(RESPONSE_SCHEMA)) {
    if (!(key in obj)) {
      throw new Error(`응답 JSON에 필수 필드 ${key} 가 없습니다.`);
    }
    if (typeof obj[key] !== expectedType) {
      throw new Error(`필드 ${key} 의 타입 오류. 기대: ${expectedType}, 실제: ${typeof obj[key]}`);
    }
  }
  const { intensity } = obj;
  if (!Number.isInteger(intensity) || intensity < 1 || intensity > 5) {
    throw new Error(`intensity 값(${intensity})이 1~5 범위의 정수가 아닙니다.`);
  }
}

function classifyHttpError(status, body) {
  const detail = body && body.error && body.error.message ? body.error.message : "";
  if (status === 401) return { userMessage: "API 키가 유효하지 않습니다. 서버 환경변수를 확인해 주세요.", statusCode: 401 };
  if (status === 402) return { userMessage: "OpenRouter 크레딧이 부족합니다. 충전 후 다시 시도해 주세요.", statusCode: 402 };
  if (status === 429) return { userMessage: "요청 한도(Rate Limit)에 도달했습니다. 잠시 후 다시 시도해 주세요.", statusCode: 429 };
  if (status === 503) return { userMessage: "모델 서버가 일시적으로 사용 불가 상태입니다. 잠시 후 다시 시도해 주세요.", statusCode: 503 };
  return { userMessage: `OpenRouter API 오류 (HTTP ${status})${detail ? ": " + detail : ""}`, statusCode: 502 };
}

const app = express();
app.use(express.json({ limit: "1mb" }));
app.use(express.static(path.join(__dirname)));

/**
 * POST /api/analyze
 * Request body : { diaryText: string }
 * Response 200 : { emotion, emotionEmoji, intensity, empathyMessage, affirmation }
 * Response 4xx/5xx : { error: string }
 */
app.post("/api/analyze", async (req, res) => {
  const { diaryText } = req.body;

  if (!diaryText || typeof diaryText !== "string" || diaryText.trim() === "") {
    return res.status(400).json({ error: "일기 내용이 비어 있습니다." });
  }

  // API 키는 서버 환경변수에서만 읽음. 프론트엔드에 절대 전달하지 않음.
  const apiKey = process.env.OPENROUTER_API_KEY;
  if (!apiKey || apiKey.trim() === "") {
    console.error("[/api/analyze] OPENROUTER_API_KEY 환경변수가 설정되지 않았습니다.");
    return res.status(500).json({ error: "서버 설정 오류: API 키가 구성되지 않았습니다." });
  }

  const requestBody = {
    model: MODEL_ID,
    messages: [
      { role: "system", content: SYSTEM_PROMPT },
      { role: "user",   content: `오늘 있었던 일: ${diaryText.trim()}` },
    ],
    temperature:     0.7,
    max_tokens:      512,
    response_format: { type: "json_object" },
  };

  let openRouterResponse;
  try {
    openRouterResponse = await fetch(OPENROUTER_ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type":  "application/json",
        "Authorization": `Bearer ${apiKey.trim()}`,
        "HTTP-Referer":  `http://localhost:${PORT}`,
        "X-Title":       "AI 공감 다이어리",
      },
      body: JSON.stringify(requestBody),
    });
  } catch (networkError) {
    console.error("[/api/analyze] 네트워크 오류:", networkError.message);
    return res.status(502).json({ error: `OpenRouter 연결 실패. (${networkError.message})` });
  }

  if (!openRouterResponse.ok) {
    let errorBody = null;
    try { errorBody = await openRouterResponse.json(); } catch { /* noop */ }
    const { userMessage, statusCode } = classifyHttpError(openRouterResponse.status, errorBody);
    console.error(`[/api/analyze] OpenRouter 오류 HTTP ${openRouterResponse.status}:`, errorBody);
    return res.status(statusCode).json({ error: userMessage });
  }

  let responseData;
  try {
    responseData = await openRouterResponse.json();
  } catch {
    return res.status(502).json({ error: "OpenRouter 응답을 JSON으로 파싱하는 데 실패했습니다." });
  }

  const rawContent = responseData && responseData.choices && responseData.choices[0] && responseData.choices[0].message && responseData.choices[0].message.content;
  if (!rawContent || typeof rawContent !== "string") {
    console.error("[/api/analyze] 예상치 못한 응답 구조:", JSON.stringify(responseData));
    return res.status(502).json({ error: "API 응답 구조가 올바르지 않습니다. choices[0].message.content 가 없습니다." });
  }

  let parsed;
  try {
    parsed = JSON.parse(extractJSON(rawContent));
  } catch (parseError) {
    console.error("[/api/analyze] JSON 파싱 실패. 원본:", rawContent);
    return res.status(502).json({ error: `AI 응답 해석 실패. (${parseError.message})` });
  }

  try {
    validateResponse(parsed);
  } catch (validationError) {
    console.error("[/api/analyze] 응답 검증 실패:", validationError.message);
    return res.status(502).json({ error: `AI 응답 형식 오류. (${validationError.message})` });
  }

  return res.status(200).json({
    emotion:        parsed.emotion,
    emotionEmoji:   parsed.emotionEmoji,
    intensity:      parsed.intensity,
    empathyMessage: parsed.empathyMessage,
    affirmation:    parsed.affirmation,
  });
});

const SUMMARIZE_SYSTEM_PROMPT = `당신은 전문 문서 요약 분석가입니다. 사용자가 제공하는 텍스트를 분석하여 반드시 아래 규칙을 따르세요.

[필수 응답 규칙]
1. 반드시 유효한 JSON 객체 **만** 반환하세요. 마크다운 코드 펜스(\`\`\`json), 설명 문구, 추가 텍스트를 절대 포함하지 마세요.
2. 모든 문자열 값(title, keyPoints 항목, mainTopics 항목, conclusion)은 반드시 한국어로 작성하세요. 원문이 영어나 다른 언어여도 한국어로 번역하여 작성하세요.
3. keyPoints: 반드시 문자열 배열이며, 3개 이상 5개 이하로 작성하세요.
4. mainTopics: 반드시 문자열 배열이며, 2개 이상 4개 이하로 작성하세요.
5. conclusion: 2~3문장의 한국어 결론 문자열입니다.
6. wordCount: 제공된 입력 텍스트의 공백 기준 단어 수(정수)입니다.
7. 텍스트가 매우 짧거나(100단어 미만) 의미 있는 내용이 없을 경우에도 같은 JSON 형식을 유지하고, keyPoints와 mainTopics에 파악 가능한 내용을 최대한 채우세요.

[반환 형식 — 이 구조를 정확히 따르세요]
{
  "title": "문서의 핵심 주제나 제목을 한 줄로 요약한 한국어 문자열",
  "keyPoints": ["핵심 포인트 1 (한국어)", "핵심 포인트 2 (한국어)", "핵심 포인트 3 (한국어)"],
  "mainTopics": ["주요 주제 1 (한국어)", "주요 주제 2 (한국어)"],
  "conclusion": "전체 내용의 핵심 메시지를 2~3문장으로 정리한 한국어 문자열",
  "wordCount": 0
}`;

const SUMMARIZE_RESPONSE_SCHEMA = {
  title:      "string",
  keyPoints:  "object",  // Array
  mainTopics: "object",  // Array
  conclusion: "string",
  wordCount:  "number",
};

/**
 * coerceSummarizeResponse
 * AI 응답이 부분적으로 잘못된 타입을 반환할 때 가능한 한 자동 변환합니다.
 * - keyPoints/mainTopics 가 문자열이면 줄바꿈/쉼표로 분리하여 배열로 변환
 * - wordCount 가 없거나 숫자가 아니면 inputText 의 공백 기준 단어 수로 계산
 * 변환 불가능한 경우에만 오류를 던집니다.
 * @param {object} obj       - JSON.parse 결과 객체
 * @param {string} inputText - 원본 입력 텍스트 (wordCount 폴백 계산용)
 */
function coerceSummarizeResponse(obj, inputText) {
  // title
  if (!obj.title || typeof obj.title !== "string") {
    obj.title = "제목 없음";
  }

  // keyPoints: string → array 변환 시도
  if (typeof obj.keyPoints === "string") {
    obj.keyPoints = obj.keyPoints
      .split(/\n|,|·|•/)
      .map((s) => s.trim())
      .filter(Boolean);
  }
  if (!Array.isArray(obj.keyPoints) || obj.keyPoints.length === 0) {
    throw new Error("keyPoints 를 배열로 변환할 수 없습니다.");
  }

  // mainTopics: string → array 변환 시도
  if (typeof obj.mainTopics === "string") {
    obj.mainTopics = obj.mainTopics
      .split(/\n|,|·|•/)
      .map((s) => s.trim())
      .filter(Boolean);
  }
  if (!Array.isArray(obj.mainTopics) || obj.mainTopics.length === 0) {
    throw new Error("mainTopics 를 배열로 변환할 수 없습니다.");
  }

  // conclusion
  if (!obj.conclusion || typeof obj.conclusion !== "string") {
    obj.conclusion = "결론을 생성할 수 없습니다.";
  }

  // wordCount: 없거나 숫자가 아니면 입력 텍스트 단어 수로 대체
  if (obj.wordCount === undefined || obj.wordCount === null || typeof obj.wordCount !== "number") {
    obj.wordCount = inputText.trim().split(/\s+/).filter(Boolean).length;
  }
  // 소수점이면 반올림
  obj.wordCount = Math.round(obj.wordCount);
  if (obj.wordCount < 0) {
    obj.wordCount = 0;
  }
}

function validateSummarizeResponse(obj) {
  for (const [key, expectedType] of Object.entries(SUMMARIZE_RESPONSE_SCHEMA)) {
    if (!(key in obj)) {
      throw new Error(`응답 JSON에 필수 필드 ${key} 가 없습니다.`);
    }
    if (typeof obj[key] !== expectedType) {
      throw new Error(`필드 ${key} 의 타입 오류. 기대: ${expectedType}, 실제: ${typeof obj[key]}`);
    }
  }
  if (!Array.isArray(obj.keyPoints)) {
    throw new Error("keyPoints 는 배열이어야 합니다.");
  }
  if (!Array.isArray(obj.mainTopics)) {
    throw new Error("mainTopics 는 배열이어야 합니다.");
  }
  if (!Number.isInteger(obj.wordCount) || obj.wordCount < 0) {
    throw new Error(`wordCount 값(${obj.wordCount})이 0 이상의 정수가 아닙니다.`);
  }
}

/**
 * POST /api/summarize
 * Request body : { text: string } (max 50000 chars; truncated if longer)
 * Response 200 : { title, keyPoints, mainTopics, conclusion, wordCount }
 * Response 4xx/5xx : { error: string }
 */
app.post("/api/summarize", async (req, res) => {
  let { text } = req.body;

  if (!text || typeof text !== "string" || text.trim() === "") {
    return res.status(400).json({ error: "텍스트가 없습니다. PDF에서 텍스트를 추출할 수 없었습니다." });
  }

  // Truncate to 50000 chars if necessary; do not reject.
  if (text.length > 50000) {
    text = text.slice(0, 50000);
  }

  // API 키는 서버 환경변수에서만 읽음. 프론트엔드에 절대 전달하지 않음.
  const apiKey = process.env.OPENROUTER_API_KEY;
  if (!apiKey || apiKey.trim() === "") {
    console.error("[/api/summarize] OPENROUTER_API_KEY 환경변수가 설정되지 않았습니다.");
    return res.status(500).json({ error: "서버 설정 오류: API 키가 구성되지 않았습니다." });
  }

  const userMessage =
    `아래 텍스트는 PDF에서 추출한 내용입니다. 위의 규칙에 따라 JSON 객체 하나만 반환하세요.\n\n` +
    `[입력 텍스트 시작]\n${text.trim()}\n[입력 텍스트 끝]`;

  const requestBody = {
    model: MODEL_ID,
    messages: [
      { role: "system", content: SUMMARIZE_SYSTEM_PROMPT },
      { role: "user",   content: userMessage },
    ],
    temperature:     0.3,
    max_tokens:      1536,
    response_format: { type: "json_object" },
  };

  let openRouterResponse;
  try {
    openRouterResponse = await fetch(OPENROUTER_ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type":  "application/json",
        "Authorization": `Bearer ${apiKey.trim()}`,
        "HTTP-Referer":  `http://localhost:${PORT}`,
        "X-Title":       "PDF AI 요약기",
      },
      body: JSON.stringify(requestBody),
    });
  } catch (networkError) {
    console.error("[/api/summarize] 네트워크 오류:", networkError.message);
    return res.status(502).json({ error: `OpenRouter 연결 실패. (${networkError.message})` });
  }

  if (!openRouterResponse.ok) {
    let errorBody = null;
    try { errorBody = await openRouterResponse.json(); } catch { /* noop */ }
    const { userMessage, statusCode } = classifyHttpError(openRouterResponse.status, errorBody);
    console.error(`[/api/summarize] OpenRouter 오류 HTTP ${openRouterResponse.status}:`, errorBody);
    return res.status(statusCode).json({ error: userMessage });
  }

  let responseData;
  try {
    responseData = await openRouterResponse.json();
  } catch {
    return res.status(502).json({ error: "OpenRouter 응답을 JSON으로 파싱하는 데 실패했습니다." });
  }

  const rawContent = responseData && responseData.choices && responseData.choices[0] && responseData.choices[0].message && responseData.choices[0].message.content;
  if (!rawContent || typeof rawContent !== "string") {
    console.error("[/api/summarize] 예상치 못한 응답 구조:", JSON.stringify(responseData));
    return res.status(502).json({ error: "API 응답 구조가 올바르지 않습니다. choices[0].message.content 가 없습니다." });
  }

  let parsed;
  try {
    parsed = JSON.parse(extractJSON(rawContent));
  } catch (parseError) {
    console.error("[/api/summarize] JSON 파싱 실패. 원본:", rawContent);
    return res.status(500).json({ error: `AI 응답을 JSON으로 해석하는 데 실패했습니다. (${parseError.message})` });
  }

  // 1단계: 타입 불일치를 가능한 한 자동 복구
  try {
    coerceSummarizeResponse(parsed, text);
  } catch (coerceError) {
    console.error("[/api/summarize] 응답 자동 복구 실패:", coerceError.message, "원본:", rawContent);
    return res.status(502).json({ error: `AI 응답을 복구할 수 없습니다. (${coerceError.message})` });
  }

  // 2단계: 복구 후 최종 스키마 검증
  try {
    validateSummarizeResponse(parsed);
  } catch (validationError) {
    console.error("[/api/summarize] 응답 검증 실패:", validationError.message);
    return res.status(502).json({ error: `AI 응답 형식 오류. (${validationError.message})` });
  }

  return res.status(200).json({
    title:      parsed.title,
    keyPoints:  parsed.keyPoints,
    mainTopics: parsed.mainTopics,
    conclusion: parsed.conclusion,
    wordCount:  parsed.wordCount,
  });
});

app.listen(PORT, () => {
  const keyOk = !!process.env.OPENROUTER_API_KEY;
  console.log(`서버 실행 중: http://localhost:${PORT}`);
  console.log(`OPENROUTER_API_KEY: ${keyOk ? "설정됨" : "미설정 (주의!)"}`);
});
