const API_BASE = "http://127.0.0.1:8000";

let currentSessionId = null;
let currentUserId = null;
let currentUserType = "GENERAL";
const localSessions = new Map();
const ACTIVE_SESSION_KEY = "albaq.activeSessionId";

const messages = document.querySelector("#messages");
const input = document.querySelector("#messageInput");
const sendButton = document.querySelector("#sendButton");
const sessionList = document.querySelector("#sessionList");
const newSessionButton = document.querySelector("#newSessionButton");
const calculatorToggle = document.querySelector("#calculatorToggle");
const calculatorPanel = document.querySelector("#calculatorPanel");
const calculatorClose = document.querySelector("#calculatorClose");
const calculateButton = document.querySelector("#calculateButton");
const calculatorResult = document.querySelector("#calculatorResult");
const welcomeMessage = "안녕하세요, 알바Q예요. 주휴수당, 청소년 알바, 유학생 시간제 취업 규정을 문서 기준으로 도와드릴게요.";

document.addEventListener("submit", (event) => {
  event.preventDefault();
});

function renderCalculatorResult(isEligible, allowance, formula, desc) {
  calculatorResult.replaceChildren();

  const amountLine = document.createElement("strong");
  amountLine.className = "result-title";
  amountLine.textContent = isEligible
    ? `주에 ${allowance.toLocaleString()}원`
    : "주휴수당 대상이 아니에요";

  const statusLine = document.createElement("strong");
  statusLine.className = "result-status";
  statusLine.textContent = isEligible ? "대상" : "비대상";

  const formulaLine = document.createElement("div");
  formulaLine.className = "result-formula";
  formulaLine.textContent = formula;

  const descLine = document.createElement("div");
  descLine.className = "result-desc";
  descLine.textContent = desc;

  calculatorResult.append(amountLine, statusLine, formulaLine, descLine);
}

function appendMessage(role, content, sources = []) {
  const node = document.createElement("article");
  node.className = `message ${role}`;
  node.textContent = content;

  if (sources.length) {
    const sourceNode = document.createElement("div");
    sourceNode.className = "sources";
    sourceNode.textContent = `출처: ${sources.map((source) => source.title).join(", ")}`;
    node.appendChild(sourceNode);
  }

  messages.appendChild(node);
  messages.scrollTop = messages.scrollHeight;
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "요청에 실패했습니다.");
  }

  return response.json();
}

async function createSession() {
  const session = await request("/api/chat/session", {
    method: "POST",
    body: JSON.stringify({ user_type: currentUserType }),
  });
  currentSessionId = session.session_id;
  currentUserId = session.user_id;
  sessionStorage.setItem(ACTIVE_SESSION_KEY, currentSessionId);
  return session;
}

function startNewConversation() {
  currentSessionId = null;
  currentUserId = null;
  sessionStorage.removeItem(ACTIVE_SESSION_KEY);
  messages.innerHTML = "";
  appendMessage("model", welcomeMessage);
  input.focus();
}

async function loadSessions() {
  const sessions = await request("/api/chat/sessions");
  sessions.forEach((session) => {
    localSessions.set(session.session_id, {
      sessionId: session.session_id,
      userId: session.user_id,
      title: session.session_title || "새 대화",
    });
  });
  renderSessionList();
}

async function loadMessages(sessionId) {
  const session = localSessions.get(sessionId);
  if (session) {
    currentSessionId = session.sessionId;
    currentUserId = session.userId;
    sessionStorage.setItem(ACTIVE_SESSION_KEY, session.sessionId);
  }

  const history = await request(`/api/chat/sessions/${sessionId}/messages`);
  messages.innerHTML = "";
  history.forEach((message) => {
    appendMessage(message.role === "user" ? "user" : "model", message.content, message.used_sources || []);
  });
}

function renderSessionList() {
  sessionList.replaceChildren();

  for (const session of localSessions.values()) {
    const row = document.createElement("div");
    row.className = "session-row";
    row.dataset.sessionId = session.sessionId;

    const button = document.createElement("button");
    button.type = "button";
    button.className = "session-title";
    button.textContent = session.title;
    button.addEventListener("click", async () => {
      currentSessionId = session.sessionId;
      currentUserId = session.userId;
      await loadMessages(session.sessionId);
    });

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "session-delete";
    deleteButton.textContent = "×";
    deleteButton.setAttribute("aria-label", `${session.title} 삭제`);
    deleteButton.addEventListener("click", async (event) => {
      event.stopPropagation();
      await deleteSession(session.sessionId);
    });

    row.append(button, deleteButton);
    sessionList.appendChild(row);
  }
}

function upsertCurrentSessionTitle(title) {
  if (!currentSessionId) {
    return;
  }

  const nextSession = {
    sessionId: currentSessionId,
    userId: currentUserId,
    title,
  };
  localSessions.delete(currentSessionId);
  const reorderedSessions = new Map([[currentSessionId, nextSession], ...localSessions]);
  localSessions.clear();
  for (const [sessionId, session] of reorderedSessions) {
    localSessions.set(sessionId, session);
  }
  sessionStorage.setItem(ACTIVE_SESSION_KEY, currentSessionId);
  renderSessionList();
}

async function deleteSession(sessionId) {
  await request(`/api/chat/sessions/${sessionId}`, {
    method: "DELETE",
  });
  localSessions.delete(sessionId);
  renderSessionList();

  if (currentSessionId === sessionId) {
    startNewConversation();
  }
}

async function sendMessage(text) {
  if (sendButton.disabled) {
    return;
  }

  sendButton.disabled = true;
  appendMessage("user", text);
  input.value = "";
  input.focus();

  const pending = document.createElement("article");
  pending.className = "message model";
  pending.textContent = "문서를 찾아보고 있어요...";
  messages.appendChild(pending);
  messages.scrollTop = messages.scrollHeight;

  if (!currentSessionId) {
    try {
      await createSession();
      upsertCurrentSessionTitle(text.slice(0, 40));
    } catch (error) {
      pending.textContent = `세션을 만들지 못했어요. ${error.message}`;
      sendButton.disabled = false;
      return;
    }
  }

  try {
    const result = await request("/api/chat/message", {
      method: "POST",
      body: JSON.stringify({ session_id: currentSessionId, message: text }),
    });
    pending.remove();
    appendMessage("model", result.response, result.sources);
    upsertCurrentSessionTitle(text.slice(0, 40));
  } catch (error) {
    pending.textContent = error.message;
  } finally {
    sendButton.disabled = false;
  }
}

async function handleSend() {
  const text = input.value.trim();
  if (text) {
    await sendMessage(text);
  }
}

sendButton.addEventListener("click", handleSend);

input.addEventListener("keydown", async (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    await handleSend();
  }
});

document.querySelectorAll(".chips button").forEach((chip) => {
  chip.addEventListener("click", (event) => {
    event.preventDefault();
    sendMessage(chip.textContent);
  });
});

document.querySelectorAll(".mode").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".mode").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    currentUserType = button.dataset.userType;
  });
});

newSessionButton.addEventListener("click", startNewConversation);

calculatorToggle.addEventListener("click", () => {
  calculatorPanel.classList.toggle("open");
  calculatorPanel.setAttribute("aria-hidden", String(!calculatorPanel.classList.contains("open")));
});

calculatorClose.addEventListener("click", () => {
  calculatorPanel.classList.remove("open");
  calculatorPanel.setAttribute("aria-hidden", "true");
});

calculateButton.addEventListener("click", (event) => {
  event.preventDefault();
  event.stopPropagation();

  const hourlyWage = Number(document.querySelector("#hourlyWage").value);
  const weeklyHours = Number(document.querySelector("#weeklyHours").value);
  const attendedAll = document.querySelector("#attendedAll").checked;

  if (!hourlyWage || hourlyWage <= 0) {
    calculatorResult.textContent = "시급을 1원 이상으로 입력해 주세요.";
    return;
  }

  const isEligible = weeklyHours >= 15 && attendedAll;
  const allowance = isEligible ? Math.floor((weeklyHours / 5) * hourlyWage) : 0;
  const formula = `(${weeklyHours.toLocaleString()}시간 / 5) * ${hourlyWage.toLocaleString()}원`;
  let desc = "일주일 소정근로시간이 15시간 이상이고 개근했으므로 주휴수당 대상입니다.";

  if (!attendedAll) {
    desc = "계약된 근무일에 결근이 있어 주휴수당 대상이 아닙니다.";
  } else if (weeklyHours < 15) {
    desc = "일주일 소정근로시간이 15시간 미만이므로 주휴수당 대상이 아닙니다.";
  }

  calculatorPanel.classList.add("open");
  calculatorPanel.setAttribute("aria-hidden", "false");
  renderCalculatorResult(isEligible, allowance, formula, desc);
});

async function init() {
  await loadSessions().catch((error) => {
    console.warn("최근 대화를 불러오지 못했습니다.", error);
  });

  const activeSessionId = sessionStorage.getItem(ACTIVE_SESSION_KEY);
  if (activeSessionId && localSessions.has(activeSessionId)) {
    await loadMessages(activeSessionId).catch(() => {
      startNewConversation();
    });
    return;
  }

  startNewConversation();
}

init();
