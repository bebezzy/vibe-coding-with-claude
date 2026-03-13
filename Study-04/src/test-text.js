import { config } from './config.js';

const res = await fetch(`${config.openrouter.baseUrl}/chat/completions`, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${config.openrouter.apiKey}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'google/gemma-3-27b-it:free',
    messages: [
      { role: 'user', content: '안녕하세요! 한국어로 짧게 자기소개 해주세요.' }
    ],
  }),
});

const data = await res.json();

if (!res.ok) {
  console.error('Error:', JSON.stringify(data, null, 2));
  process.exit(1);
}

console.log('[텍스트 테스트 결과]');
console.log('모델:', data.model);
console.log('응답:', data.choices[0].message.content);
