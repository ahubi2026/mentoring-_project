const factors = {
  behavior: {
    label: "행동중심전략",
    short: "행동",
    description: "목표 설정, 자기관찰, 실행 조절을 다루는 영역입니다.",
  },
  natural: {
    label: "자연적 보상전략",
    short: "의미",
    description: "과업 자체의 의미, 흥미, 내적 동기를 회복하는 영역입니다.",
  },
  thought: {
    label: "건설적 사고패턴전략",
    short: "사고",
    description: "긍정적 자기대화, 신념 점검, 성공 이미지화를 다루는 영역입니다.",
  },
};

const questions = [
  ["A1", "behavior", "나는 내가 성장하고 싶은 영역을 스스로 정하고, 구체적인 목표로 표현할 수 있다."],
  ["A2", "behavior", "나는 중요한 일을 미루지 않기 위해 일정, 우선순위, 진행상황을 주기적으로 점검한다."],
  ["A3", "behavior", "계획대로 되지 않았을 때, 원인을 확인하고 다음 행동을 수정하려고 한다."],
  ["B1", "natural", "나는 해야 할 일 속에서도 나에게 의미 있거나 흥미로운 부분을 찾으려고 한다."],
  ["B2", "natural", "반복적이거나 지루한 일도 나만의 방식으로 더 몰입할 수 있게 바꾸어 보려 한다."],
  ["B3", "natural", "어떤 일을 끝냈을 때 결과뿐 아니라 그 과정에서 얻은 배움과 성장을 돌아본다."],
  ["C1", "thought", "어려운 상황에서도 “나는 해결 방법을 찾을 수 있다”는 자기대화를 하려고 한다."],
  ["C2", "thought", "실패나 스트레스를 겪을 때, 그 경험에서 배울 점이나 다른 해석 가능성을 찾아본다."],
  ["C3", "thought", "중요한 일을 앞두고, 내가 차분히 준비하고 성공적으로 해내는 모습을 구체적으로 떠올려 본다."],
];

const mentors = {
  behavior: [
    ["마리 퀴리", "장기 목표, 반복 실험, 연구 몰입", "목표를 작게 쪼개고 검증 가능한 실행으로 옮기도록 돕습니다."],
    ["이순신", "기록, 상황판단, 위기 속 실행", "압박 속에서도 오늘 할 일을 정리하고 침착하게 실행하도록 돕습니다."],
    ["벤자민 프랭클린", "습관관리, 자기점검, 루틴 설계", "루틴과 점검표로 미루던 일을 시작하게 돕습니다."],
    ["김만덕", "현실 문제 해결, 책임 있는 실천", "주변 조건을 살피며 실질적인 첫 행동을 찾도록 돕습니다."],
  ],
  natural: [
    ["프리다 칼로", "고통과 경험의 의미화", "겪어온 경험을 나만의 언어와 의미로 다시 바라보게 돕습니다."],
    ["윤동주", "내면의 언어, 가치 중심 성찰", "해야 하는 일 안에서 나의 가치와 조용한 동기를 찾도록 돕습니다."],
    ["리처드 파인만", "호기심, 놀이, 배움의 즐거움", "지루한 과제에 실험과 놀이의 감각을 더하도록 돕습니다."],
    ["레이첼 카슨", "일의 의미, 자연과 책임감", "작은 일이 더 큰 책임과 연결되는 지점을 보게 돕습니다."],
  ],
  thought: [
    ["헬렌 켈러", "한계 재해석, 가능성 사고", "막힌 상황에서도 가능한 선택지를 다시 발견하도록 돕습니다."],
    ["넬슨 만델라", "장기적 관점, 감정의 전환", "감정에 휩쓸리지 않고 긴 호흡으로 판단하도록 돕습니다."],
    ["루스 베이더 긴즈버그", "논리적 자기확신, 차분한 저항", "근거 있는 자기확신과 차분한 표현을 연습하게 돕습니다."],
    ["플로렌스 나이팅게일", "사명감, 데이터 기반 문제해결", "상황을 숫자와 사실로 정리해 해결 실마리를 찾도록 돕습니다."],
  ],
};

const state = JSON.parse(localStorage.getItem("herselfState") || "{}");
state.answers ||= Object.fromEntries(questions.map(([id]) => [id, 3]));
state.issue ||= "커리어";
state.tone ||= "전략 코칭형";
state.scores ||= null;
state.preScore ||= null;
state.postScore ||= null;
state.chat ||= [];
state.journals ||= [];

const save = () => localStorage.setItem("herselfState", JSON.stringify(state));
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];

function initQuestions() {
  const form = $("#diagnosisForm");
  form.innerHTML = questions
    .map(([id, factor, text]) => `
      <article class="question-card">
        <span>${id} · ${factors[factor].label}</span>
        <p>${text}</p>
        <div class="range-row">
          <input type="range" min="1" max="5" step="1" value="${state.answers[id]}" name="${id}" aria-label="${id}">
          <strong class="score-badge" id="badge-${id}">${state.answers[id]}</strong>
        </div>
      </article>
    `)
    .join("");
  form.addEventListener("input", (event) => {
    if (event.target.matches("input[type='range']")) {
      state.answers[event.target.name] = Number(event.target.value);
      $(`#badge-${event.target.name}`).textContent = event.target.value;
      save();
    }
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    calculateScores();
    state.preScore ||= state.scores.overall;
    save();
    renderAll();
    showView("result");
  });
}

function calculateScores() {
  const byFactor = {};
  Object.keys(factors).forEach((factor) => {
    const ids = questions.filter(([, key]) => key === factor).map(([id]) => id);
    byFactor[factor] = average(ids.map((id) => state.answers[id]));
  });
  state.scores = {
    ...byFactor,
    overall: average(Object.values(byFactor)),
    lowest: Object.keys(byFactor).sort((a, b) => byFactor[a] - byFactor[b])[0],
  };
  state.mentor = chooseMentor();
}

function average(values) {
  return Math.round((values.reduce((sum, value) => sum + value, 0) / values.length) * 10) / 10;
}

function interpretation(score) {
  if (score >= 4.1) return "강점 영역";
  if (score >= 3.1) return "보통 이상";
  if (score >= 2.1) return "성장 필요 영역";
  return "우선 개입 필요 영역";
}

function chooseMentor() {
  const pool = mentors[state.scores.lowest];
  const toneIndex = ["전략 코칭형", "따뜻한 격려형", "단호한 조언형", "성찰 질문형"].indexOf(state.tone);
  const issueIndex = ["커리어", "관계", "학습", "자기돌봄", "전환기"].indexOf(state.issue);
  return pool[(Math.max(toneIndex, 0) + Math.max(issueIndex, 0)) % pool.length];
}

function renderScores() {
  if (!state.scores) calculateScores();
  const scoreList = $("#scoreList");
  scoreList.innerHTML = Object.keys(factors)
    .map((key) => `
      <article class="score-row">
        <header><span>${factors[key].label}</span><strong>${state.scores[key].toFixed(1)} · ${interpretation(state.scores[key])}</strong></header>
        <p>${factors[key].description}</p>
        <div class="bar"><span style="width:${state.scores[key] * 20}%"></span></div>
      </article>
    `)
    .join("");
  drawRadar();
}

function drawRadar() {
  const canvas = $("#radarChart");
  const ctx = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;
  const center = width / 2;
  const radius = 150;
  const keys = Object.keys(factors);
  ctx.clearRect(0, 0, width, height);
  ctx.font = "15px Segoe UI, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";

  for (let level = 1; level <= 5; level += 1) {
    ctx.beginPath();
    keys.forEach((key, index) => {
      const point = radarPoint(index, keys.length, (radius * level) / 5, center);
      if (index === 0) ctx.moveTo(point.x, point.y);
      else ctx.lineTo(point.x, point.y);
    });
    ctx.closePath();
    ctx.strokeStyle = "#d9ded7";
    ctx.stroke();
  }

  keys.forEach((key, index) => {
    const outer = radarPoint(index, keys.length, radius + 34, center);
    ctx.fillStyle = "#355442";
    ctx.fillText(factors[key].short, outer.x, outer.y);
  });

  ctx.beginPath();
  keys.forEach((key, index) => {
    const point = radarPoint(index, keys.length, (radius * state.scores[key]) / 5, center);
    if (index === 0) ctx.moveTo(point.x, point.y);
    else ctx.lineTo(point.x, point.y);
  });
  ctx.closePath();
  ctx.fillStyle = "rgba(111, 138, 116, 0.32)";
  ctx.strokeStyle = "#355442";
  ctx.lineWidth = 3;
  ctx.fill();
  ctx.stroke();
}

function radarPoint(index, total, radius, center) {
  const angle = -Math.PI / 2 + (Math.PI * 2 * index) / total;
  return { x: center + Math.cos(angle) * radius, y: center + Math.sin(angle) * radius };
}

function renderMentor() {
  if (!state.scores) calculateScores();
  const [name, focus, summary] = state.mentor;
  const lowest = factors[state.scores.lowest].label;
  $("#mentorCard").innerHTML = `
    <div class="mentor-name">
      <div>
        <p class="eyebrow">Inspired Mentor</p>
        <h2>${name}</h2>
      </div>
      <div class="portrait">${name.slice(0, 1)}</div>
    </div>
    <p>${name}의 삶과 가치에서 영감을 받은 AI 멘토입니다. 실제 인물의 발언을 사칭하지 않고, 진단 결과에 맞춘 코칭 관점만 제공합니다.</p>
    <div class="tag-list">
      <span>${lowest}</span>
      <span>${state.issue}</span>
      <span>${state.tone}</span>
    </div>
    <p><strong>매칭 이유</strong><br>${summary}</p>
    <p><strong>오늘의 실천과제</strong><br>${missionFor(state.scores.lowest)}</p>
  `;
  if (state.chat.length === 0) {
    addMentorMessage(openingMessage());
  }
  renderChat();
}

function missionFor(factor) {
  const missions = {
    behavior: "오늘 자기 전까지 내일 반드시 실행할 행동 1가지를 10자 이내로 적어보세요.",
    natural: "오늘 해야 할 일 하나에 ‘내가 얻는 배움’ 한 줄을 붙여보세요.",
    thought: "걱정 하나를 적고, 그 안에서 내가 통제할 수 있는 선택지 1개를 찾아보세요.",
  };
  return missions[factor];
}

function openingMessage() {
  const [name] = state.mentor;
  return `${name}의 가치에서 영감을 받은 멘토입니다. ${factors[state.scores.lowest].label} 점수가 상대적으로 낮게 나타났어요. 지금 가장 미루고 있거나 마음에 걸리는 일을 하나만 알려주세요.`;
}

function addMentorMessage(text) {
  state.chat.push({ role: "mentor", text, at: new Date().toISOString() });
  save();
}

function renderChat() {
  $("#chatLog").innerHTML = state.chat
    .map((message) => `<div class="chat-message ${message.role === "user" ? "user" : ""}"><p>${escapeHtml(message.text)}</p></div>`)
    .join("");
  $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
}

function mentorReply(text) {
  const factor = state.scores.lowest;
  const strategy = {
    behavior: `좋아요. 그 일을 ‘생각’이 아니라 ‘첫 행동’으로 바꿔봅시다. 1단계는 15분 안에 가능한 조각으로 줄이기, 2단계는 오늘 할 시간을 정하기, 3단계는 끝난 뒤 표시하기입니다. 오늘의 과제: ${missionFor(factor)}`,
    natural: `그 일 안에서 의미를 찾는 방향으로 다뤄볼게요. 먼저 왜 해야 하는지보다, 끝낸 뒤 어떤 배움이 남을지 적어보세요. 지루함을 줄이기 위해 방식 하나를 바꾸는 것도 좋습니다. 오늘의 과제: ${missionFor(factor)}`,
    thought: `지금 필요한 것은 억지 긍정보다 해석의 폭을 넓히는 일입니다. 걱정 문장을 하나 적고, 사실과 추측을 분리해보세요. 그다음 내가 선택할 수 있는 작은 행동을 고릅니다. 오늘의 과제: ${missionFor(factor)}`,
  };
  return `${state.tone}으로 답해볼게요. “${text}”에 대해 ${strategy[factor]}`;
}

function renderJournals() {
  const list = $("#journalList");
  if (state.journals.length === 0) {
    list.innerHTML = `<div class="empty-state">아직 저장된 성찰 기록이 없습니다.</div>`;
    return;
  }
  list.innerHTML = state.journals
    .slice()
    .reverse()
    .map((entry) => `
      <article class="journal-entry">
        <time>${new Date(entry.at).toLocaleString("ko-KR")}</time>
        <h3>${escapeHtml(entry.action)}</h3>
        <p>${escapeHtml(entry.reflection)}</p>
      </article>
    `)
    .join("");
}

function renderDashboard() {
  if (!state.scores) calculateScores();
  $("#overallScore").textContent = state.scores.overall.toFixed(1);
  $("#journalCount").textContent = state.journals.length;
  $("#chatCount").textContent = state.chat.filter((message) => message.role === "user").length;
  $("#changeScore").textContent = state.postScore ? `${(state.postScore - state.preScore).toFixed(1)}` : "대기";
  const items = [
    ["사전진단", state.preScore ? `${state.preScore.toFixed(1)}점 저장` : "첫 진단 결과가 사전 점수로 저장됩니다."],
    ["멘토 매칭", `${state.mentor?.[0] || "멘토"} · ${factors[state.scores.lowest].label}`],
    ["성찰일지", `${state.journals.length}건 저장`],
    ["연구 내보내기", "익명 CSV로 점수, 대화수, 성찰수를 저장할 수 있습니다."],
  ];
  $("#growthTimeline").innerHTML = items
    .map(([label, body]) => `<div class="timeline-item"><strong>${label}</strong><span>${body}</span></div>`)
    .join("");
}

function showView(viewId) {
  $$(".view").forEach((view) => view.classList.toggle("active-view", view.id === viewId));
  $$(".nav-item").forEach((button) => button.classList.toggle("active", button.dataset.view === viewId));
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
  }[char]));
}

function exportCsv() {
  if (!state.scores) calculateScores();
  const rows = [
    ["created_at", "issue", "tone", "behavior", "natural_reward", "constructive_thought", "overall", "mentor", "chat_count", "journal_count"],
    [
      new Date().toISOString(),
      state.issue,
      state.tone,
      state.scores.behavior,
      state.scores.natural,
      state.scores.thought,
      state.scores.overall,
      state.mentor[0],
      state.chat.filter((message) => message.role === "user").length,
      state.journals.length,
    ],
  ];
  const csv = rows.map((row) => row.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(",")).join("\n");
  const blob = new Blob([`\ufeff${csv}`], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "herself-mentor-anonymous-export.csv";
  link.click();
  URL.revokeObjectURL(url);
}

function renderAll() {
  renderScores();
  renderMentor();
  renderJournals();
  renderDashboard();
}

function initEvents() {
  $$(".nav-item").forEach((button) => button.addEventListener("click", () => showView(button.dataset.view)));
  $("#issue").value = state.issue;
  $("#tone").value = state.tone;
  $("#issue").addEventListener("change", (event) => {
    state.issue = event.target.value;
    calculateScores();
    save();
    renderAll();
  });
  $("#tone").addEventListener("change", (event) => {
    state.tone = event.target.value;
    calculateScores();
    save();
    renderAll();
  });
  $("#chatForm").addEventListener("submit", (event) => {
    event.preventDefault();
    const input = $("#chatInput");
    const text = input.value.trim();
    if (!text) return;
    state.chat.push({ role: "user", text, at: new Date().toISOString() });
    addMentorMessage(mentorReply(text));
    input.value = "";
    renderAll();
  });
  $("#journalForm").addEventListener("submit", (event) => {
    event.preventDefault();
    const action = $("#actionDone").value.trim();
    const reflection = $("#reflection").value.trim();
    if (!action || !reflection) return;
    state.journals.push({ action, reflection, at: new Date().toISOString() });
    $("#actionDone").value = "";
    $("#reflection").value = "";
    save();
    renderAll();
  });
  $("#savePostScore").addEventListener("click", () => {
    if (!state.scores) calculateScores();
    state.postScore = state.scores.overall;
    save();
    renderDashboard();
  });
  $("#exportCsv").addEventListener("click", exportCsv);
}

initQuestions();
initEvents();
calculateScores();
renderAll();
