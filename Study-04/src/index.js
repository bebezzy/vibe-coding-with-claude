import { config } from './config.js';

console.log('OpenRouter API key loaded:', config.openrouter.apiKey.slice(0, 12) + '...');
console.log('Base URL:', config.openrouter.baseUrl);
