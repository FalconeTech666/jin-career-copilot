const state = {
  vacancies: [],
  artifacts: [],
  chatMessages: [],
  currentStep: 0,
  currentVacancyId: null,
  currentView: "chat",
  replyMode: "plan",
  networkStage: 0,
  networkNodes: [],
  networkEdges: [],
  animationStarted: false,
};

const $ = (id) => document.getElementById(id);

const viewTitles = {
  chat: "Карьерный диалог",
  pipeline: "Вакансия -> готовый пакет",
  tracker: "Трек и история",
};

const progressStages = [
  { label: "Ожидаю ссылку или текст вакансии.", status: "Ожидаю запрос", mode: "ожидание" },
  { label: "Вакансия принята. Фиксирую источник, компанию и роль.", status: "Фиксирую входные данные", mode: "приём данных" },
  { label: "Разбираю требования, ключевые слова и скрытые фильтры.", status: "Сканирую требования", mode: "сканирование" },
  { label: "Сверяю вакансию с карьерной памятью пользователя.", status: "Сопоставляю профиль", mode: "сопоставление" },
  { label: "Собираю черновик резюме под вакансию.", status: "Собираю резюме", mode: "черновик резюме" },
  { label: "Готовлю сопроводительный текст и интервью-план.", status: "Готовлю сопровождение", mode: "сопроводительное" },
  { label: "Пакет готов. Осталась финальная проверка пользователя.", status: "Готово к проверке", mode: "готовый пакет" },
];

const replyModes = {
  plan: "Ответь в формате: вывод -> риск -> действие -> следующий шаг.",
  brief: "Ответь коротко, только самое важное.",
  deep: "Разбери глубоко: контекст, варианты, риски, что проверить и план действий.",
  message: "Сформулируй готовый текст для рекрутера или HR, без лишней воды.",
};

const moduleByView = {
  chat: "profile",
  pipeline: "vacancy",
  tracker: "artifact",
};

const moduleByStep = ["vacancy", "vacancy", "requirements", "profile", "artifact", "artifact", "artifact"];

const requirementStopwords = new Set([
  "and",
  "the",
  "with",
  "for",
  "from",
  "you",
  "your",
  "our",
  "это",
  "как",
  "для",
  "или",
  "что",
  "будет",
  "работа",
  "опыт",
  "вакансии",
  "команда",
  "und",
  "der",
  "die",
  "das",
  "mit",
  "für",
]);

function toast(message) {
  const node = $("toast");
  node.textContent = message;
  node.hidden = false;
  setTimeout(() => {
    node.hidden = true;
  }, 3200);
}

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Request failed");
  }
  return data;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function statusRu(status) {
  const map = {
    evaluating: "оценка",
    drafting: "черновик",
    "ready-to-send": "готово к отправке",
    sent: "отправлено",
    screening: "скрининг",
    interview: "интервью",
    offer: "оффер",
    rejected: "отказ",
    closed: "закрыто",
  };
  return map[status] || status || "статус не указан";
}

function verdictRu(verdict) {
  const map = {
    "strong-fit": "сильное совпадение",
    "workable-fit": "рабочее совпадение",
    "needs-positioning": "нужно позиционирование",
  };
  return map[verdict] || verdict || "без оценки";
}

function providerRu(provider) {
  const map = {
    human: "человек",
    offline: "без API",
    ollama: "локальная модель",
    openai_compatible: "локальный API",
  };
  return map[provider] || provider || "без API";
}

function messageModeRu(mode) {
  const map = {
    human: "человек",
    offline: "без API",
    ollama: "локальная модель",
    openai_compatible: "локальный API",
  };
  return map[mode] || mode || "локально";
}

function selectedVacancy() {
  const select = $("vacancySelect");
  const id = Number(select?.value || state.currentVacancyId || 0);
  return state.vacancies.find((vacancy) => vacancy.id === id) || null;
}

function switchView(view) {
  const safeView = viewTitles[view] ? view : "chat";
  state.currentView = safeView;
  $("viewTitle").textContent = viewTitles[safeView];

  document.querySelectorAll(".view").forEach((node) => {
    node.classList.toggle("active", node.id === `view-${safeView}`);
  });
  document.querySelectorAll(".nav-item").forEach((node) => {
    node.classList.toggle("active", node.dataset.viewTarget === safeView);
  });

  if (safeView === "chat") {
    setAgentStatus("Готова обсудить карьерный трек", "карьерный диалог");
    setModuleMap(moduleByView.chat);
  } else if (safeView === "pipeline") {
    setProgress(state.currentStep);
  } else {
    setAgentStatus("Показываю историю и контекст", "локальная память");
    setModuleMap(moduleByView.tracker);
  }
}

function setAgentStatus(status, mode) {
  $("activeThought").textContent = status;
  $("networkMode").textContent = `режим: ${mode}`;
  const lines = [
    status,
    "Работаю только с карьерой, вакансиями, резюме и рабочими решениями.",
    "Факты профиля не выдумываю; спорные пункты помечаю на подтверждение.",
    "Внешнее действие останется за пользователем.",
  ];
  $("mindLog").innerHTML = lines
    .map((line, index) => `<div class="mind-line ${index === 0 ? "active" : ""}">${escapeHtml(line)}</div>`)
    .join("");
}

function setModuleMap(activeModule) {
  document.querySelectorAll(".module-map [data-module]").forEach((node) => {
    node.classList.toggle("active", node.dataset.module === activeModule);
  });
}

function updateInputQuality(vacancy = null) {
  const qualityNode = $("inputQuality");
  if (!qualityNode) return;

  const text = String(vacancy?.text ?? $("vacancyText")?.value ?? "").trim();
  const url = String(vacancy?.url ?? $("url")?.value ?? "").trim();
  let quality = "Нужна ссылка или текст вакансии";

  if (text.length > 700) {
    quality = "Хорошо: текста достаточно для черновика";
  } else if (text.length > 120) {
    quality = "Средне: можно начать, но лучше полный текст";
  } else if (url || text) {
    quality = "Минимум: нужен полный текст вакансии";
  }

  qualityNode.textContent = quality;
}

function updateTrackerSummary() {
  if ($("vacancyCount")) {
    $("vacancyCount").textContent = String(state.vacancies.length);
  }
  if ($("artifactCount")) {
    $("artifactCount").textContent = String(state.artifacts.length);
  }
  if ($("trackerNextStep")) {
    if (!state.vacancies.length) {
      $("trackerNextStep").textContent = "добавить вакансию";
    } else if (!state.artifacts.length) {
      $("trackerNextStep").textContent = "собрать первый пакет";
    } else {
      $("trackerNextStep").textContent = "проверить последний черновик";
    }
  }
}

function setProgress(index) {
  const safeIndex = Math.max(0, Math.min(index, progressStages.length - 1));
  state.currentStep = safeIndex;
  const percent = Math.round((safeIndex / (progressStages.length - 1)) * 100);

  $("progressFill").style.width = `${percent}%`;
  $("progressPercent").textContent = `${percent}%`;
  $("currentStage").textContent = `Статус: ${progressStages[safeIndex].label}`;
  $("activeThought").textContent = progressStages[safeIndex].status;
  $("networkMode").textContent = `режим: ${progressStages[safeIndex].mode}`;
  state.networkStage = safeIndex;
  setModuleMap(moduleByStep[safeIndex]);

  document.querySelectorAll(".step").forEach((node) => {
    const nodeIndex = Number(node.dataset.step);
    node.classList.toggle("done", nodeIndex < safeIndex);
    node.classList.toggle("active", nodeIndex === safeIndex);
  });

  document.querySelectorAll(".stage-screen").forEach((node) => {
    node.classList.toggle("active", Number(node.dataset.screen) === safeIndex);
  });

  const lines = [
    progressStages[safeIndex].label,
    safeIndex >= 2 ? "Требования переводятся в проверяемые критерии." : "Пока не двигаюсь дальше без входных данных.",
    safeIndex >= 3 ? "Сопоставляю только подтверждённые факты профиля." : "Карьерная память остаётся источником истины.",
    safeIndex >= 6 ? "Готовый документ не отправляется автоматически." : "Внешнее действие останется за пользователем.",
  ];
  $("mindLog").innerHTML = lines
    .map((line, lineIndex) => `<div class="mind-line ${lineIndex === 0 ? "active" : ""}">${escapeHtml(line)}</div>`)
    .join("");
}

function makeNetwork() {
  const nodes = [];
  nodes.push({ x: 0.5, y: 0.54, r: 9, type: "core", phase: 0 });

  const clusterAngles = [-2.65, -1.25, -0.05, 1.0, 2.25];
  let index = 1;
  for (const angle of clusterAngles) {
    const cx = 0.5 + Math.cos(angle) * 0.25;
    const cy = 0.54 + Math.sin(angle) * 0.25;
    const count = 5 + (index % 3);
    for (let i = 0; i < count; i += 1) {
      const localAngle = (Math.PI * 2 * i) / count + angle * 0.22;
      nodes.push({
        x: cx + Math.cos(localAngle) * (0.065 + (i % 2) * 0.035),
        y: cy + Math.sin(localAngle) * (0.065 + (i % 3) * 0.025),
        r: 3.5 + ((i + index) % 4),
        type: index % 2 === 0 ? "active" : "sub",
        phase: index * 0.73,
      });
      index += 1;
    }
  }

  for (let i = 0; i < 8; i += 1) {
    nodes.push({
      x: 0.08 + ((i * 0.137) % 0.84),
      y: 0.12 + ((i * 0.219) % 0.76),
      r: 3 + (i % 4),
      type: "sub",
      phase: index * 0.51,
    });
    index += 1;
  }

  const edges = [];
  for (let i = 1; i < nodes.length; i += 1) {
    if (i % 2 === 0 || Math.abs(nodes[i].x - 0.5) < 0.24) {
      edges.push([0, i]);
    }
    const next = 1 + (i % (nodes.length - 1));
    if (i % 3 !== 0) {
      edges.push([i, next]);
    }
  }
  state.networkNodes = nodes;
  state.networkEdges = edges;
}

function drawNetwork(time = 0) {
  const canvas = $("mindCanvas");
  if (!canvas) return;

  const rect = canvas.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  const width = Math.max(1, Math.floor(rect.width * ratio));
  const height = Math.max(1, Math.floor(rect.height * ratio));
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }

  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, width, height);
  ctx.save();
  ctx.scale(ratio, ratio);

  const w = rect.width;
  const h = rect.height;
  const stageBoost = state.networkStage / Math.max(progressStages.length - 1, 1);
  const pulse = 0.5 + Math.sin(time / 420) * 0.5;

  ctx.lineWidth = 1;
  for (const [fromIndex, toIndex] of state.networkEdges) {
    const from = state.networkNodes[fromIndex];
    const to = state.networkNodes[toIndex];
    const activeEdge = fromIndex === 0 || toIndex <= 6 + state.networkStage * 4;
    ctx.strokeStyle = activeEdge
      ? `rgba(125, 220, 255, ${0.14 + stageBoost * 0.22 + pulse * 0.05})`
      : "rgba(103, 113, 137, 0.14)";
    ctx.beginPath();
    ctx.moveTo(from.x * w, from.y * h);
    ctx.lineTo(to.x * w, to.y * h);
    ctx.stroke();
  }

  for (let i = 0; i < state.networkNodes.length; i += 1) {
    const node = state.networkNodes[i];
    const jitterX = Math.sin(time / 900 + node.phase) * 1.8;
    const jitterY = Math.cos(time / 1100 + node.phase) * 1.8;
    const x = node.x * w + jitterX;
    const y = node.y * h + jitterY;
    const active = i === 0 || i <= 7 + state.networkStage * 5;
    const radius = node.r + (active ? pulse * 1.5 : 0);

    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    if (i === 0) {
      ctx.fillStyle = "#ffe6a5";
      ctx.shadowColor = "rgba(216, 182, 106, 0.9)";
      ctx.shadowBlur = 18;
    } else if (active && node.type === "active") {
      ctx.fillStyle = "#7ddcff";
      ctx.shadowColor = "rgba(125, 220, 255, 0.62)";
      ctx.shadowBlur = 12;
    } else if (active) {
      ctx.fillStyle = "#4c8dff";
      ctx.shadowColor = "rgba(76, 141, 255, 0.48)";
      ctx.shadowBlur = 9;
    } else {
      ctx.fillStyle = "rgba(103, 113, 137, 0.45)";
      ctx.shadowBlur = 0;
    }
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = active ? "rgba(244, 247, 251, 0.78)" : "rgba(103, 113, 137, 0.24)";
    ctx.stroke();
  }

  ctx.restore();
  requestAnimationFrame(drawNetwork);
}

function startNetwork() {
  if (state.animationStarted) return;
  makeNetwork();
  state.animationStarted = true;
  requestAnimationFrame(drawNetwork);
}

function renderChat() {
  const container = $("chatMessages");
  if (!state.chatMessages.length) {
    container.innerHTML = `
      <div class="chat-empty">
        <h3>Джин готова</h3>
        <p>Спроси про карьерный маршрут, вакансию, резюме, интервью, рекрутера или рабочую ситуацию.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = state.chatMessages
    .map((message) => {
      const isUser = message.role === "user";
      const label = isUser ? "пользователь" : "Джин";
      return `
        <div class="message ${isUser ? "user" : "assistant"}">
          <small>${escapeHtml(label)} · ${escapeHtml(messageModeRu(message.model_mode))}</small>
          ${escapeHtml(message.content)}
        </div>
      `;
    })
    .join("");
  container.scrollTop = container.scrollHeight;
}

async function sendChat() {
  const input = $("chatInput");
  const rawMessage = input.value.trim();
  if (!rawMessage) {
    toast("Напиши вопрос для Джин.");
    return;
  }

  input.value = "";
  $("sendChat").disabled = true;
  $("sendChat").textContent = "Думаю...";
  setAgentStatus("Разбираю карьерный запрос", "карьерный диалог");

  const tempUser = {
    id: `temp-${Date.now()}`,
    role: "user",
    content: rawMessage,
    model_mode: "human",
  };
  state.chatMessages.push(tempUser);
  renderChat();

  try {
    const data = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message: rawMessage, reply_mode: state.replyMode }),
    });
    state.chatMessages = state.chatMessages.filter((item) => item.id !== tempUser.id);
    state.chatMessages.push(data.user_message, data.assistant_message);
    renderChat();
    setAgentStatus("Готова продолжить карьерный разбор", "ответ готов");
  } finally {
    $("sendChat").disabled = false;
    $("sendChat").textContent = "Отправить";
  }
}

function renderVacancies() {
  const select = $("vacancySelect");
  const list = $("vacancyList");
  select.innerHTML = "";
  list.innerHTML = "";
  updateTrackerSummary();

  if (!state.vacancies.length) {
    const option = document.createElement("option");
    option.textContent = "Пока нет вакансий";
    option.value = "";
    select.appendChild(option);
    list.innerHTML = '<div class="vac-card"><strong>Пусто</strong><span>Добавь первую вакансию.</span></div>';
    renderVacancySummary(null);
    updateInputQuality();
    return;
  }

  for (const vacancy of state.vacancies) {
    const label = `${vacancy.company || "Компания"} — ${vacancy.role || "Роль"} (#${vacancy.id})`;
    const option = document.createElement("option");
    option.value = vacancy.id;
    option.textContent = label;
    select.appendChild(option);

    const card = document.createElement("button");
    card.type = "button";
    card.className = "vac-card";
    card.innerHTML = `
      <strong>${escapeHtml(vacancy.role || "Роль не указана")}</strong>
      <span>${escapeHtml(vacancy.company || "Компания не указана")}</span>
      <div class="card-meta">
        <span class="meta-pill">${escapeHtml(statusRu(vacancy.status))}</span>
        <span class="meta-pill">${escapeHtml(vacancy.updated_at)}</span>
      </div>
    `;
    card.addEventListener("click", () => {
      state.currentVacancyId = vacancy.id;
      $("vacancySelect").value = String(vacancy.id);
      renderVacancySummary(vacancy);
      switchView("pipeline");
      setProgress(1);
    });
    list.appendChild(card);
  }

  if (state.currentVacancyId) {
    select.value = String(state.currentVacancyId);
  } else if (state.vacancies[0]) {
    state.currentVacancyId = state.vacancies[0].id;
    select.value = String(state.currentVacancyId);
  }
  renderVacancySummary(selectedVacancy());
  updateTrackerSummary();
}

function renderVacancySummary(vacancy) {
  if (!vacancy) {
    $("vacancySummary").innerHTML = "Пока нет выбранной вакансии.";
    updateInputQuality();
    return;
  }
  const textPreview = vacancy.text ? vacancy.text.slice(0, 420) : "";
  $("vacancySummary").innerHTML = `
    <strong>${escapeHtml(vacancy.role || "Роль не указана")}</strong><br />
    Компания: ${escapeHtml(vacancy.company || "не указана")}<br />
    Источник: ${vacancy.url ? `<a class="inline-link" href="${escapeHtml(vacancy.url)}" target="_blank">открыть ссылку</a>` : "текстовая вставка"}<br /><br />
    <span>${escapeHtml(textPreview)}${textPreview.length >= 420 ? "..." : ""}</span>
  `;
  updateInputQuality(vacancy);
}

function renderArtifacts() {
  const list = $("artifactList");
  updateTrackerSummary();
  if (!state.artifacts.length) {
    list.innerHTML = '<div class="artifact-card"><strong>Пока пусто</strong><span>Готовые пакеты появятся здесь.</span></div>';
    return;
  }

  list.innerHTML = state.artifacts
    .map((artifact) => `
      <div class="artifact-card">
        <strong>${escapeHtml(artifact.title || "Карьерный пакет")}</strong>
        <span>${escapeHtml(artifact.created_at)}</span>
        <div class="artifact-meta">
          <span class="meta-pill">${escapeHtml(providerRu(artifact.model_mode))}</span>
          <span class="meta-pill">экспорт файла</span>
        </div>
        <a class="inline-link" href="/api/export/${artifact.id}">скачать файл</a>
      </div>
    `)
    .join("");
  updateTrackerSummary();

  const latest = state.artifacts[0];
  if (latest?.content) {
    $("output").textContent = latest.content;
    $("downloadLink").hidden = false;
    $("downloadLink").href = `/api/export/${latest.id}`;
  }
}

function keywordScan(text) {
  const words = String(text || "")
    .toLowerCase()
    .match(/[a-zа-яё0-9+#.-]{3,}/gi) || [];
  const counts = new Map();
  for (const word of words) {
    if (requirementStopwords.has(word) || /^\d+$/.test(word)) continue;
    counts.set(word, (counts.get(word) || 0) + 1);
  }
  return [...counts.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 18)
    .map(([word]) => word);
}

function renderRequirementScan(vacancy) {
  if (!vacancy) {
    $("analysis").classList.add("empty");
    $("analysis").innerHTML = "Сначала выбери или добавь вакансию.";
    return;
  }
  const keywords = keywordScan(vacancy.text);
  $("analysis").classList.remove("empty");
  $("analysis").innerHTML = `
    <strong>Источник принят.</strong><br />
    Джин выделила первые требования и ключевые сигналы. Финальная сверка с профилем будет при сборке пакета.<br /><br />
    <strong>Ключевые слова:</strong> ${escapeHtml(keywords.join(", ") || "нужен полный текст вакансии")}<br />
    <strong>Контроль:</strong> если есть только ссылка без текста, нужен ручной текст вакансии или будущий парсер.
  `;
}

function splitArtifact(content) {
  const text = String(content || "");
  const cvMatch = text.match(/# Tailored CV Draft[\s\S]*?(?=\n---\n|# Cover Letter Draft|$)/i);
  const coverMatch = text.match(/# Cover Letter Draft[\s\S]*?(?=\n---\n|# Interview Prep|$)/i);
  const prepMatch = text.match(/# Interview Prep[\s\S]*/i);
  return {
    cv: cvMatch ? cvMatch[0].trim() : text.slice(0, 1600),
    letter: [coverMatch?.[0], prepMatch?.[0]].filter(Boolean).join("\n\n").trim() || text.slice(0, 1600),
  };
}

function renderFinalAnalysis(analysis) {
  const html = `
    <strong>Совпадение:</strong> ${analysis.score}% / ${escapeHtml(verdictRu(analysis.verdict))}<br />
    <strong>Сильные совпадения:</strong> ${escapeHtml(analysis.matched.join(", ") || "нужно подтверждение")}<br />
    <strong>Частично подходит:</strong> ${escapeHtml(analysis.partial.join(", ") || "не найдено")}<br />
    <strong>Пробелы:</strong> ${escapeHtml(analysis.gaps.slice(0, 8).join(", ") || "критичных нет")}
  `;
  $("analysis").classList.remove("empty");
  $("analysis").innerHTML = html;
  $("matchPanel").classList.remove("empty");
  $("matchPanel").innerHTML = html;
}

async function load() {
  const data = await api("/api/bootstrap");
  state.vacancies = data.vacancies || [];
  state.artifacts = data.artifacts || [];
  state.chatMessages = data.chat_messages || [];
  $("modelBadge").textContent = providerRu(data.model?.provider);
  startNetwork();
  renderChat();
  renderVacancies();
  renderArtifacts();
  setProgress(state.vacancies.length ? 1 : 0);
  switchView("chat");
}

async function saveVacancyAndContinue() {
  const url = $("url").value.trim();
  const rawText = $("vacancyText").value.trim();
  if (!url && !rawText) {
    toast("Нужна ссылка или текст вакансии.");
    return;
  }

  const text = rawText || `Ссылка на вакансию: ${url}\n\nТекст вакансии ещё не добавлен.`;
  const data = await api("/api/vacancies", {
    method: "POST",
    body: JSON.stringify({
      company: $("company").value,
      role: $("role").value,
      url,
      text,
    }),
  });
  state.vacancies.unshift(data.vacancy);
  state.currentVacancyId = data.vacancy.id;
  renderVacancies();
  setProgress(1);
  toast("Вакансия принята.");
}

function nextRequirements() {
  const vacancy = selectedVacancy();
  if (!vacancy) {
    toast("Сначала добавь или выбери вакансию.");
    return;
  }
  state.currentVacancyId = vacancy.id;
  renderVacancySummary(vacancy);
  renderRequirementScan(vacancy);
  setProgress(2);
}

async function generatePackage() {
  const vacancy = selectedVacancy();
  if (!vacancy) {
    toast("Сначала добавь или выбери вакансию.");
    return;
  }

  $("nextGenerate").disabled = true;
  $("nextGenerate").textContent = "Джин работает...";
  try {
    setProgress(3);
    await delay(180);
    setProgress(4);
    const data = await api("/api/generate", {
      method: "POST",
      body: JSON.stringify({ vacancy_id: Number(vacancy.id), language: "ru" }),
    });
    renderFinalAnalysis(data.analysis);

    const content = data.artifact.content;
    const parts = splitArtifact(content);
    $("cvPreview").textContent = parts.cv;
    $("letterPreview").textContent = parts.letter;
    $("output").textContent = content;
    $("downloadLink").hidden = false;
    $("downloadLink").href = `/api/export/${data.artifact.id}`;

    state.artifacts.unshift(data.artifact);
    renderArtifacts();
    setProgress(6);
    toast("Карьерный пакет готов.");
  } finally {
    $("nextGenerate").disabled = false;
    $("nextGenerate").textContent = "Собрать пакет";
  }
}

function resetFlow() {
  $("company").value = "";
  $("role").value = "";
  $("url").value = "";
  $("vacancyText").value = "";
  $("analysis").classList.add("empty");
  $("analysis").textContent = "Разбор появится после запуска проверки.";
  $("matchPanel").classList.add("empty");
  $("matchPanel").textContent = "После генерации здесь будет видно, что совпадает с твоим профилем, а что нужно подтвердить.";
    $("cvPreview").textContent = "Черновик резюме появится после сборки пакета.";
  $("letterPreview").textContent = "Сопроводительный текст и интервью-план появятся после сборки пакета.";
  $("output").textContent = "Пока нет артефакта.";
  $("downloadLink").hidden = true;
  setProgress(0);
}

document.querySelectorAll(".nav-item").forEach((button) => {
  button.addEventListener("click", () => switchView(button.dataset.viewTarget));
});

document.querySelectorAll("[data-prompt]").forEach((button) => {
  button.addEventListener("click", () => {
    $("chatInput").value = button.dataset.prompt;
    $("chatInput").focus();
  });
});

document.querySelectorAll("[data-reply-mode]").forEach((button) => {
  button.addEventListener("click", () => {
    state.replyMode = button.dataset.replyMode;
    document.querySelectorAll("[data-reply-mode]").forEach((node) => {
      node.classList.toggle("active", node === button);
    });
    setAgentStatus(`Режим ответа: ${button.textContent.trim().replace(/\s+/g, " ")}`, "настройка ответа");
  });
});

$("sendChat").addEventListener("click", sendChat);
$("chatInput").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    sendChat();
  }
});

$("nextVacancy").addEventListener("click", saveVacancyAndContinue);
$("nextRequirements").addEventListener("click", nextRequirements);
$("nextGenerate").addEventListener("click", generatePackage);
$("vacancySelect").addEventListener("change", () => {
  state.currentVacancyId = Number($("vacancySelect").value || 0);
  renderVacancySummary(selectedVacancy());
});

["url", "vacancyText"].forEach((id) => {
  $(id).addEventListener("input", () => updateInputQuality());
});

document.querySelectorAll("[data-back]").forEach((button) => {
  button.addEventListener("click", () => setProgress(Math.max(0, state.currentStep - 1)));
});

document.querySelectorAll("[data-reset]").forEach((button) => {
  button.addEventListener("click", resetFlow);
});

document.querySelectorAll(".step").forEach((button) => {
  button.addEventListener("click", () => {
    const target = Number(button.dataset.step);
    if (target > 1 && !selectedVacancy()) {
      toast("Сначала нужна вакансия.");
      return;
    }
    if (target > state.currentStep && target > 2) {
      toast("Идём по порядку: сначала разбор требований и сборка пакета.");
      return;
    }
    setProgress(target);
  });
});

load().catch((error) => {
  console.error(error);
  toast(error.message);
});

