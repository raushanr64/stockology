const API = "/chat";
const form = document.getElementById("form");
const input = document.getElementById("input");
const box = document.getElementById("messages");
const button = document.getElementById("send");
const langButtons = document.querySelectorAll(".lang button");
const suggestions = document.getElementById("suggestions");
let questions = [];
const note = document.getElementById("note");

const TEXT = {
  hi: {
    welcome: "नमस्ते! मैं कैसे मदद कर सकता हूँ?",
    placeholder: "अपना सवाल लिखें...",
    note: "निवेश सलाह नहीं। OTP, PIN या पासवर्ड न लिखें।",
    send: "भेजें",
    waiting: "लिख रहा हूँ...",
    error: "अभी जवाब नहीं मिल पाया। थोड़ी देर बाद कोशिश करें।",
  },
  en: {
    welcome: "Hello! How can I help you?",
    placeholder: "Type your question...",
    note: "No investment advice. Do not type OTP, PIN or password.",
    send: "Send",
    waiting: "Typing...",
    error: "Could not get a reply. Please try again later.",
  },
};
let lang = "hi";
try { if (localStorage.getItem("lang") === "en") lang = "en"; } catch (e) {}
const history = [];

function show(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text; // textContent: HTML injection se bachav
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
  return div;
}

const welcome = show("assistant", "");

function applyLanguage() {
  const t = TEXT[lang];
  document.documentElement.lang = lang;
  langButtons.forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === lang));
  showSuggestions();
  input.placeholder = t.placeholder;
  note.textContent = t.note;
  button.textContent = t.send;
  welcome.textContent = t.welcome;
}

function showSuggestions() {
  suggestions.textContent = "";
  questions.forEach((q) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.textContent = q[lang];
    chip.addEventListener("click", () => {
      if (button.disabled) return;
      input.value = q[lang];
      form.requestSubmit();
    });
    suggestions.appendChild(chip);
  });
}

langButtons.forEach((b) => b.addEventListener("click", () => {
  lang = b.dataset.lang;
  try { localStorage.setItem("lang", lang); } catch (e) {}
  applyLanguage();
}));

async function loadFaqs() {
  try {
    const res = await fetch(`/faqs?language=${lang}`);
    if (!res.ok) throw new Error("FAQ loading failed");
    questions = await res.json();
    showSuggestions();
  } catch (e) {
    questions = [];
    showSuggestions();
  }
}

applyLanguage();

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message || button.disabled) return;
  input.value = "";
  button.disabled = true;
  show("user", message);
  const waiting = show("assistant", TEXT[lang].waiting);
  try {
    const res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: history.slice(-8), language: lang }),
    });
    if (!res.ok) throw new Error(res.status);
    const data = await res.json();
    waiting.textContent = data.reply;
    history.push({ role: "user", content: message },
                 { role: "assistant", content: data.reply.slice(0, 4000) });
  } catch (err) {
    waiting.textContent = TEXT[lang].error;
  } finally {
    button.disabled = false;
    input.focus();
  }
});
