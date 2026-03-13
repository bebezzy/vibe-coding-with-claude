import { config } from './config.js';

// 공개 이미지 URL (Wikipedia - 고양이)
const imageUrl = 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Cat03.jpg/320px-Cat03.jpg';

const res = await fetch(`${config.openrouter.baseUrl}/chat/completions`, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${config.openrouter.apiKey}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'google/gemma-3-27b-it:free',
    messages: [
      {
        role: 'user',
        content: [
          { type: 'image_url', image_url: { url: imageUrl } },
          { type: 'text', text: '이 이미지에 무엇이 있나요? 한국어로 설명해주세요.' },
        ],
      }
    ],
  }),
});

const data = await res.json();

if (!res.ok) {
  console.error('Error:', JSON.stringify(data, null, 2));
  process.exit(1);
}

console.log('[이미지 테스트 결과]');
console.log('모델:', data.model);
console.log('이미지 URL:', imageUrl);
console.log('응답:', data.choices[0].message.content);
