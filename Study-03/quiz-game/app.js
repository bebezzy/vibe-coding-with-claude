// ── 1. 문제 데이터 ──────────────────────────────────────────────────────────
const QUESTIONS = [

  // ── 한국사 (id: 1~10) ───────────────────────────────────────────────────
  {
    id: 1,
    category: '한국사',
    question: '고려를 건국한 인물은?',
    options: ['왕건', '이성계', '궁예', '견훤'],
    answer: 0,
    explanation: '왕건은 918년 고려를 건국하고 936년 후삼국을 통일하였습니다.'
  },
  {
    id: 2,
    category: '한국사',
    question: '조선을 건국한 인물은?',
    options: ['이성계', '정몽주', '정도전', '이방원'],
    answer: 0,
    explanation: '이성계는 1392년 고려를 멸하고 조선을 건국하여 태조가 되었습니다.'
  },
  {
    id: 3,
    category: '한국사',
    question: '훈민정음을 창제한 왕은?',
    options: ['세종대왕', '태종', '성종', '영조'],
    answer: 0,
    explanation: '세종대왕은 1443년 훈민정음을 창제하고 1446년 반포하였습니다.'
  },
  {
    id: 4,
    category: '한국사',
    question: '임진왜란이 발생한 연도는?',
    options: ['1590년', '1592년', '1598년', '1600년'],
    answer: 1,
    explanation: '임진왜란은 1592년(선조 25년) 일본이 조선을 침략하면서 시작되었습니다.'
  },
  {
    id: 5,
    category: '한국사',
    question: '3·1 운동이 일어난 연도는?',
    options: ['1917년', '1919년', '1921년', '1923년'],
    answer: 1,
    explanation: '3·1 운동은 1919년 3월 1일, 일제 강점기에 일어난 독립 만세 운동입니다.'
  },
  {
    id: 6,
    category: '한국사',
    question: '백제의 마지막 수도는?',
    options: ['웅진', '사비', '한성', '평양'],
    answer: 1,
    explanation: '백제의 마지막 수도는 사비(현재의 충남 부여)이며, 660년 나당연합군에 의해 멸망하였습니다.'
  },
  {
    id: 7,
    category: '한국사',
    question: '신라의 삼국통일을 완성한 왕은?',
    options: ['문무왕', '진흥왕', '태종무열왕', '선덕여왕'],
    answer: 0,
    explanation: '문무왕은 676년 기벌포 전투에서 당나라 군을 격퇴하여 삼국통일을 완성하였습니다.'
  },
  {
    id: 8,
    category: '한국사',
    question: '고조선을 건국한 신화적 인물은?',
    options: ['단군왕검', '동명성왕', '온조왕', '박혁거세'],
    answer: 0,
    explanation: '단군왕검은 기원전 2333년 아사달을 도읍으로 고조선을 건국하였다고 전해집니다.'
  },
  {
    id: 9,
    category: '한국사',
    question: '조선의 기본 법전 \'경국대전\'을 최종 완성한 왕은?',
    options: ['세조', '성종', '중종', '태종'],
    answer: 1,
    explanation: '경국대전은 세조 때 편찬이 시작되어 성종 7년(1485년)에 최종 완성·시행되었습니다.'
  },
  {
    id: 10,
    category: '한국사',
    question: '현존하는 세계 최초의 금속 활자본으로 알려진 한국의 책은?',
    options: ['직지심체요절', '훈민정음 해례본', '팔만대장경', '조선왕조실록'],
    answer: 0,
    explanation: '직지심체요절(1377년)은 현존하는 세계 최고(最古)의 금속 활자본으로 유네스코 세계기록유산입니다.'
  },
  {
    id: 41,
    category: '한국사',
    question: '을사조약(을사늑약)이 체결된 연도는?',
    options: ['1895년', '1897년', '1902년', '1905년'],
    answer: 3,
    explanation: '을사조약은 1905년 11월 일본이 강압적으로 체결한 조약으로, 대한제국의 외교권을 박탈하고 일본의 보호국으로 만들었습니다.'
  },

  // ── 과학 (id: 11~20) ────────────────────────────────────────────────────
  {
    id: 11,
    category: '과학',
    question: '물의 화학식은?',
    options: ['H₂O', 'CO₂', 'NaCl', 'H₂SO₄'],
    answer: 0,
    explanation: '물은 수소 원자 2개와 산소 원자 1개가 결합한 H₂O입니다.'
  },
  {
    id: 12,
    category: '과학',
    question: '지구에서 가장 가까운 항성(恒星)은?',
    options: ['태양', '알파 센타우리', '시리우스', '베가'],
    answer: 0,
    explanation: '태양은 지구로부터 약 1억 5,000만 km 떨어진 가장 가까운 항성입니다.'
  },
  {
    id: 13,
    category: '과학',
    question: '원소 주기율표를 처음 만든 과학자는?',
    options: ['찰스 다윈', '아이작 뉴턴', '드미트리 멘델레예프', '알베르트 아인슈타인'],
    answer: 2,
    explanation: '러시아의 멘델레예프는 1869년 원소를 원자량 순서로 배열한 주기율표를 발표했습니다.'
  },
  {
    id: 14,
    category: '과학',
    question: '빛의 삼원색(가산 혼합)으로 올바른 것은?',
    options: ['빨강·초록·파랑', '빨강·노랑·파랑', '자홍·노랑·청록', '빨강·노랑·초록'],
    answer: 0,
    explanation: '빛의 삼원색은 빨강(Red)·초록(Green)·파랑(Blue)이며, 세 가지를 합치면 흰색이 됩니다.'
  },
  {
    id: 15,
    category: '과학',
    question: 'DNA의 이중나선 구조를 발견한 과학자는?',
    options: ['다윈·멘델', '왓슨·크릭', '퀴리·아인슈타인', '뉴턴·갈릴레이'],
    answer: 1,
    explanation: '제임스 왓슨과 프랜시스 크릭은 1953년 DNA의 이중나선 구조를 발견하였습니다.'
  },
  {
    id: 16,
    category: '과학',
    question: '지구 대기를 구성하는 기체 중 가장 많은 비율을 차지하는 것은?',
    options: ['산소', '질소', '이산화탄소', '아르곤'],
    answer: 1,
    explanation: '지구 대기의 약 78%는 질소(N₂)이며, 산소는 약 21%를 차지합니다.'
  },
  {
    id: 17,
    category: '과학',
    question: '소리의 속도는 15°C 공기 중에서 약 초속 얼마인가?',
    options: ['약 240m/s', '약 340m/s', '약 440m/s', '약 540m/s'],
    answer: 1,
    explanation: '15°C 공기 중에서 소리의 속도는 약 340m/s입니다. 온도가 높아질수록 빨라집니다.'
  },
  {
    id: 18,
    category: '과학',
    question: '인체에서 면적 기준으로 가장 큰 기관(organ)은?',
    options: ['심장', '간', '피부', '폐'],
    answer: 2,
    explanation: '피부는 성인 기준 면적 약 1.7㎡, 무게 약 3~4kg으로 인체에서 가장 큰 기관입니다.'
  },
  {
    id: 19,
    category: '과학',
    question: '진공에서 빛의 속도는 약 초속 얼마인가?',
    options: ['약 3만 km/s', '약 30만 km/s', '약 300만 km/s', '약 3,000만 km/s'],
    answer: 1,
    explanation: '진공에서 빛의 속도는 약 299,792km/s, 즉 약 30만 km/s입니다.'
  },
  {
    id: 20,
    category: '과학',
    question: '원자를 구성하는 입자가 아닌 것은?',
    options: ['양성자', '중성자', '전자', '광자'],
    answer: 3,
    explanation: '원자는 양성자·중성자(원자핵)와 전자로 구성됩니다. 광자(photon)는 빛 입자로 원자 구성 요소가 아닙니다.'
  },

  // ── 지리 (id: 21~30) ────────────────────────────────────────────────────
  {
    id: 21,
    category: '지리',
    question: '세계에서 가장 높은 산은?',
    options: ['K2', '에베레스트', '킬리만자로', '몽블랑'],
    answer: 1,
    explanation: '에베레스트(8,848.86m)는 네팔·중국 국경에 위치한 세계 최고봉입니다.'
  },
  {
    id: 22,
    category: '지리',
    question: '나일강이 흐르는 대륙은?',
    options: ['아시아', '아프리카', '유럽', '남아메리카'],
    answer: 1,
    explanation: '나일강은 아프리카 동북부를 흘러 지중해로 유입되는 강(약 6,650km)으로, 동북아프리카 11개국을 지납니다.'
  },
  {
    id: 23,
    category: '지리',
    question: '현재(2025년 기준) 세계에서 인구가 가장 많은 나라는?',
    options: ['중국', '인도', '미국', '인도네시아'],
    answer: 1,
    explanation: '인도는 2023년 중국을 추월하여 약 14.4억 명으로 세계 최다 인구 국가가 되었습니다.'
  },
  {
    id: 24,
    category: '지리',
    question: '유량(수량) 기준으로 세계에서 가장 큰 강은?',
    options: ['아마존강', '나일강', '양쯔강', '미시시피강'],
    answer: 0,
    explanation: '아마존강은 유량 기준으로 세계 최대의 강으로, 전 세계 강 유량의 약 20%를 차지합니다. 길이 기준으로는 나일강과 논쟁이 있습니다.'
  },
  {
    id: 25,
    category: '지리',
    question: '호주(오스트레일리아)의 수도는?',
    options: ['시드니', '캔버라', '멜버른', '브리즈번'],
    answer: 1,
    explanation: '캔버라가 호주의 수도입니다. 시드니와 멜버른의 수도 경쟁을 절충하여 1913년 건설된 계획도시입니다.'
  },
  {
    id: 26,
    category: '지리',
    question: '세계에서 가장 작은 나라(면적 기준)는?',
    options: ['모나코', '산마리노', '리히텐슈타인', '바티칸 시국'],
    answer: 3,
    explanation: '바티칸 시국은 면적 약 0.44㎢로 세계에서 가장 작은 독립국입니다.'
  },
  {
    id: 27,
    category: '지리',
    question: '유럽에서 면적이 가장 큰 나라는?',
    options: ['프랑스', '독일', '러시아', '우크라이나'],
    answer: 2,
    explanation: '러시아는 유럽과 아시아에 걸쳐 있으며, 유럽 내 면적 기준으로도 세계 최대의 나라입니다.'
  },
  {
    id: 28,
    category: '지리',
    question: '아마존강이 위치한 대륙은?',
    options: ['북아메리카', '아프리카', '남아메리카', '아시아'],
    answer: 2,
    explanation: '아마존강은 남아메리카 브라질을 중심으로 흐르며, 유량 기준 세계 최대의 강입니다.'
  },
  {
    id: 29,
    category: '지리',
    question: '한반도에서 가장 높은 산은?',
    options: ['한라산', '백두산', '설악산', '지리산'],
    answer: 1,
    explanation: '백두산은 해발 2,744m로 한반도 최고봉이며, 한라산(1,947m)은 남한 최고봉입니다.'
  },
  {
    id: 30,
    category: '지리',
    question: '다음 중 태평양이 아닌 인도양에 위치한 나라는?',
    options: ['일본', '뉴질랜드', '피지', '몰디브'],
    answer: 3,
    explanation: '몰디브는 인도양에 위치한 섬나라입니다. 일본·뉴질랜드·피지는 태평양 연안 또는 태평양 섬나라입니다.'
  },

  // ── 일반상식 (id: 31~40) ────────────────────────────────────────────────
  {
    id: 31,
    category: '일반상식',
    question: '하계 올림픽은 몇 년마다 개최되는가?',
    options: ['2년', '3년', '4년', '5년'],
    answer: 2,
    explanation: '하계 올림픽은 4년마다 개최됩니다. 동계 올림픽도 4년 주기이나 하계와 2년 차이를 두고 열립니다.'
  },
  {
    id: 32,
    category: '일반상식',
    question: '셰익스피어의 4대 비극에 속하지 않는 작품은?',
    options: ['햄릿', '맥베스', '오셀로', '로미오와 줄리엣'],
    answer: 3,
    explanation: '셰익스피어의 4대 비극은 햄릿, 오셀로, 리어왕, 맥베스입니다. 로미오와 줄리엣은 별도의 비극입니다.'
  },
  {
    id: 33,
    category: '일반상식',
    question: '노벨상이 수여되지 않는 학문 분야는?',
    options: ['문학', '수학', '평화', '경제학'],
    answer: 1,
    explanation: '노벨상에는 수학 부문이 없습니다. 수학의 노벨상으로 불리는 상은 필즈상(Fields Medal)입니다.'
  },
  {
    id: 34,
    category: '일반상식',
    question: '한국 최초의 노벨상 수상자는?',
    options: ['이승만', '김대중', '박정희', '김영삼'],
    answer: 1,
    explanation: '김대중 전 대통령은 2000년 노벨 평화상을 수상하며 한국 최초의 노벨상 수상자가 되었습니다.'
  },
  {
    id: 35,
    category: '일반상식',
    question: '파블로 피카소의 국적은?',
    options: ['프랑스', '이탈리아', '스페인', '포르투갈'],
    answer: 2,
    explanation: '피카소는 스페인 말라가 출신이며, 입체주의(Cubism)를 창시한 20세기 최대 화가로 평가받습니다.'
  },
  {
    id: 36,
    category: '일반상식',
    question: '유엔(UN) 본부가 위치한 도시는?',
    options: ['제네바', '파리', '뉴욕', '런던'],
    answer: 2,
    explanation: '유엔 본부는 미국 뉴욕 맨해튼에 위치합니다. 제네바에는 유엔 유럽 본부가 있습니다.'
  },
  {
    id: 37,
    category: '일반상식',
    question: '대한민국 국보 제1호는?',
    options: ['경복궁 근정전', '불국사 다보탑', '숭례문(남대문)', '원각사지 십층석탑'],
    answer: 2,
    explanation: '숭례문(남대문)은 대한민국 국보 제1호로, 조선 태조 때 건립된 서울 도성의 정문입니다.'
  },
  {
    id: 38,
    category: '일반상식',
    question: '세계 최초의 인터넷인 ARPANET을 개발한 나라는?',
    options: ['영국', '독일', '미국', '일본'],
    answer: 2,
    explanation: 'ARPANET은 1969년 미국 국방부 고등연구계획국(ARPA)이 개발한 세계 최초의 패킷 교환 네트워크입니다.'
  },
  {
    id: 39,
    category: '일반상식',
    question: '피타고라스 정리에서 직각삼각형의 두 변 a, b와 빗변 c의 관계로 올바른 것은?',
    options: ['a + b = c', 'a² + b² = c²', 'a × b = c', 'a² - b² = c'],
    answer: 1,
    explanation: '피타고라스 정리: 직각삼각형에서 두 변의 제곱합은 빗변의 제곱과 같습니다. (a² + b² = c²)'
  },
  {
    id: 40,
    category: '일반상식',
    question: 'FIFA 월드컵 역대 최다 우승 국가는?',
    options: ['독일', '아르헨티나', '이탈리아', '브라질'],
    answer: 3,
    explanation: '브라질은 1958·1962·1970·1994·2002년으로 총 5회 우승하여 역대 최다 우승국입니다.'
  }
];

// ── 2. 전역 상태 ────────────────────────────────────────────────────────────
const gameState = {
  questions:    [],   // 현재 게임 문제 배열 (셔플됨)
  currentIndex: 0,
  score:        0,
  answers:      [],   // { id, selectedIdx, isCorrect, category }
  category:     'all',
};

// ── 3. 화면 전환 ────────────────────────────────────────────────────────────
function switchScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}

// ── 4. 유틸리티 함수 ────────────────────────────────────────────────────────

/* Fisher-Yates 알고리즘으로 배열을 섞어 새 배열 반환 (원본 불변) */
function shuffleArray(arr) {
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/* 점수 → 'S'|'A'|'B'|'C' 반환 */
function getGrade(score) {
  if (score >= 360) return 'S';
  if (score >= 300) return 'A';
  if (score >= 240) return 'B';
  return 'C';
}

/* ISO 날짜 문자열 → 'MM/DD' 형식으로 반환 */
function formatDate(dateStr) {
  const d = new Date(dateStr);
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return `${mm}/${dd}`;
}

// ── 5. 게임 초기화 및 문제 렌더링 ───────────────────────────────────────────

function initGame(category) {
  const pool = category === 'all'
    ? QUESTIONS
    : QUESTIONS.filter(q => q.category === category);

  gameState.questions    = shuffleArray(pool);
  gameState.currentIndex = 0;
  gameState.score        = 0;
  gameState.answers      = [];
  gameState.category     = category;

  switchScreen('screen-quiz');
  renderQuestion();
}

function renderQuestion() {
  const q     = gameState.questions[gameState.currentIndex];
  const total = gameState.questions.length;
  const n     = gameState.currentIndex + 1;
  const LABELS = ['A', 'B', 'C', 'D'];

  // 1. 진행 바
  document.getElementById('progress-bar').style.width =
    `${(n / total) * 100}%`;

  // 2. 진행 텍스트
  document.getElementById('progress-text').textContent = `${n} / ${total}`;

  // 3. 카테고리 뱃지
  document.getElementById('category-badge').textContent = q.category;

  // 4. 문제 텍스트
  document.getElementById('question-text').textContent = q.question;

  // 5. 선택지 버튼 생성
  const wrap = document.getElementById('options-wrap');
  wrap.innerHTML = '';
  q.options.forEach((opt, i) => {
    const btn = document.createElement('button');
    btn.className   = 'option-btn';
    btn.dataset.idx = i;
    btn.textContent = `${LABELS[i]}. ${opt}`;
    wrap.appendChild(btn);
  });

  // 6. 피드백 박스 초기화
  const fb = document.getElementById('feedback-box');
  fb.classList.add('hidden');
  fb.classList.remove('show');
  fb.innerHTML = '';

  // 7. 다음 버튼 숨김
  document.getElementById('btn-next').classList.add('hidden');
}

// ── 6. 정답 처리 및 피드백 ──────────────────────────────────────────────────

function handleAnswer(selectedIdx) {
  const q      = gameState.questions[gameState.currentIndex];
  const total  = gameState.questions.length;
  const btns   = document.querySelectorAll('.option-btn');

  // 1. 모든 버튼 비활성화
  btns.forEach(b => (b.disabled = true));

  // 2~4. 정오답 처리
  const isCorrect = selectedIdx === q.answer;
  if (isCorrect) {
    btns[selectedIdx].classList.add('correct');
    gameState.score += 10;
  } else {
    btns[selectedIdx].classList.add('wrong');
    btns[q.answer].classList.add('correct');
  }

  // 5. 피드백 박스 표시 (fadeIn)
  const fb = document.getElementById('feedback-box');
  fb.innerHTML = `<strong>해설</strong> ${q.explanation}`;
  fb.classList.remove('hidden');
  setTimeout(() => fb.classList.add('show'), 50);

  // 6. 답 기록
  gameState.answers.push({
    id:          q.id,
    selectedIdx,
    isCorrect,
    category:    q.category,
  });

  // 7. 다음 버튼
  const btnNext = document.getElementById('btn-next');
  btnNext.classList.remove('hidden');
  btnNext.textContent =
    gameState.currentIndex === total - 1 ? '결과 보기' : '다음 문제';
}

// ── 7. 다음 문제 / 결과 화면 ────────────────────────────────────────────────

function nextQuestion() {
  gameState.currentIndex++;
  if (gameState.currentIndex < gameState.questions.length) {
    renderQuestion();
  } else {
    showResult();
  }
}

function showResult() {
  const answers   = gameState.answers;
  const total     = answers.length;
  const correct   = answers.filter(a => a.isCorrect).length;
  const pct       = Math.round((correct / total) * 100);
  const grade     = getGrade(gameState.score);
  const CATS      = ['한국사', '과학', '지리', '일반상식'];

  // 1. 점수
  document.getElementById('result-score').textContent =
    `${gameState.score} / ${total * 10}`;

  // 2. 등급 뱃지
  document.getElementById('result-grade').innerHTML =
    `<span class="grade-badge grade-${grade}">${grade}</span>`;

  // 3. 정답 수
  document.getElementById('result-correct').textContent =
    `${total}문제 중 ${correct}개 정답 (${pct}%)`;

  // 4. 카테고리별 집계
  const breakdown = document.getElementById('category-breakdown');
  breakdown.innerHTML = '';
  CATS.forEach(cat => {
    const catAnswers = answers.filter(a => a.category === cat);
    if (catAnswers.length === 0) return;
    const catCorrect = catAnswers.filter(a => a.isCorrect).length;
    const catTotal   = catAnswers.length;
    const catPct     = Math.round((catCorrect / catTotal) * 100);

    breakdown.innerHTML += `
      <div class="cat-bar-wrap">
        <span class="cat-label">${cat}</span>
        <div class="cat-bar-bg">
          <div class="cat-bar-fill" style="width:${catPct}%"></div>
        </div>
        <span class="cat-pct">${catCorrect}/${catTotal}</span>
      </div>`;
  });

  // 5~6. 닉네임 입력 초기화 / 저장 버튼 활성화
  document.getElementById('nickname-input').value = '';
  document.getElementById('btn-save-score').disabled = false;
  document.getElementById('btn-save-score').textContent = '점수 저장';

  switchScreen('screen-result');
}

// ── 8. localStorage 저장 및 순위표 ──────────────────────────────────────────

function saveScore(nickname) {
  if (nickname.trim().length < 2 || nickname.trim().length > 10) {
    alert('닉네임은 2~10자로 입력해주세요.');
    return;
  }

  const CATS = ['한국사', '과학', '지리', '일반상식'];
  const categoryScores = {};
  CATS.forEach(cat => {
    const catAnswers = gameState.answers.filter(a => a.category === cat);
    categoryScores[cat] = {
      correct: catAnswers.filter(a => a.isCorrect).length,
      total:   catAnswers.length,
    };
  });

  const entry = {
    nickname:       nickname.trim(),
    score:          gameState.score,
    grade:          getGrade(gameState.score),
    date:           new Date().toISOString(),
    categoryScores,
  };

  const scores = JSON.parse(localStorage.getItem('quiz_scores') || '[]');
  scores.push(entry);
  scores.sort((a, b) => b.score - a.score);
  const top10 = scores.slice(0, 10);
  localStorage.setItem('quiz_scores', JSON.stringify(top10));

  const btnSave = document.getElementById('btn-save-score');
  btnSave.disabled    = true;
  btnSave.textContent = '저장 완료 ✓';

  switchScreen('screen-leaderboard');
  renderLeaderboard();
}

function renderLeaderboard() {
  const MEDALS = ['🥇', '🥈', '🥉'];
  const scores = JSON.parse(localStorage.getItem('quiz_scores') || '[]');
  const list   = document.getElementById('leaderboard-list');
  list.innerHTML = '';

  if (scores.length === 0) {
    list.innerHTML = '<p class="empty-msg">아직 기록이 없습니다.</p>';
    return;
  }

  scores.forEach((s, i) => {
    const rankLabel = i < 3 ? MEDALS[i] : String(i + 1);
    list.innerHTML += `
      <div class="rank-item rank-${i + 1}">
        <span class="rank-num">${rankLabel}</span>
        <span class="rank-nick">${s.nickname}</span>
        <span class="rank-score">${s.score}점</span>
        <span class="rank-grade grade-badge grade-${s.grade}">${s.grade}</span>
        <span class="rank-date">${formatDate(s.date)}</span>
      </div>`;
  });
}

// ── 9. DOMContentLoaded 이벤트 리스너 등록 ──────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  switchScreen('screen-home');

  // 홈 화면 최고점 표시
  const scores = JSON.parse(localStorage.getItem('quiz_scores') || '[]');
  if (scores.length > 0) {
    document.getElementById('home-best-score').textContent =
      '내 최고점: ' + scores[0].score + '점 (' + scores[0].grade + ')';
  }

  // 홈 화면
  document.getElementById('btn-start')
    .addEventListener('click', () => switchScreen('screen-category'));
  document.getElementById('btn-leaderboard')
    .addEventListener('click', () => {
      renderLeaderboard();
      switchScreen('screen-leaderboard');
    });

  // 카테고리 화면
  document.querySelectorAll('.category-card').forEach(card => {
    card.addEventListener('click', () => initGame(card.dataset.category));
  });
  document.getElementById('btn-all')
    .addEventListener('click', () => initGame('all'));
  document.getElementById('btn-back-home')
    .addEventListener('click', () => switchScreen('screen-home'));

  // 퀴즈 화면 — 선택지 버튼은 이벤트 위임으로 처리
  document.getElementById('options-wrap')
    .addEventListener('click', e => {
      const btn = e.target.closest('.option-btn');
      if (btn && !btn.disabled) handleAnswer(Number(btn.dataset.idx));
    });
  document.getElementById('btn-next')
    .addEventListener('click', nextQuestion);

  // 결과 화면
  document.getElementById('btn-save-score')
    .addEventListener('click', () => {
      const nick = document.getElementById('nickname-input').value;
      saveScore(nick);
    });
  document.getElementById('btn-retry')
    .addEventListener('click', () => switchScreen('screen-category'));

  // 순위표 화면
  document.getElementById('btn-home')
    .addEventListener('click', () => switchScreen('screen-home'));
  document.getElementById('btn-play-again')
    .addEventListener('click', () => switchScreen('screen-category'));

  // 키보드 단축키: 1~4로 선택지 선택
  document.addEventListener('keydown', e => {
    if (['1', '2', '3', '4'].includes(e.key)) {
      const idx = Number(e.key) - 1;
      const btn = document.querySelector(`.option-btn[data-idx='${idx}']`);
      if (btn && !btn.disabled) btn.click();
    }
  });
});
