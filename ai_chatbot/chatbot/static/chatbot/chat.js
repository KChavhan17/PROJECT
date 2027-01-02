const form = document.getElementById("form");
const input = document.getElementById("text");
const photoInput = document.getElementById("photo");
const previewBar = document.getElementById("preview-bar");
const previewImg = document.getElementById("preview-img");
const previewName = document.getElementById("preview-name");
const removePhotoBtn = document.getElementById("remove-photo");
const log = document.getElementById("log");
const send = document.getElementById("send");
const themeBtn = document.getElementById("theme-toggle");
const clearBtn = document.getElementById("clear");
const ambient = document.getElementById("ambient");
const burst = document.getElementById("burst");
const chips = document.querySelector(".chips");
const tokenInput = document.querySelector("[name=csrfmiddlewaretoken]");

const COLORS = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6", "#ec4899", "#eab308"];
let selectedFileData = "";
let selectedFileName = "";
let selectedIsImage = false;
let activeSpeakBtn = null;

function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
  return match ? decodeURIComponent(match[2]) : "";
}

const token = (tokenInput && tokenInput.value) || getCookie("csrftoken") || "";

function spawnParticles() {
  if (!ambient) return;
  ambient.innerHTML = "";
  for (let i = 0; i < 18; i++) {
    const p = document.createElement("span");
    p.className = "particle";
    p.style.left = Math.random() * 100 + "vw";
    p.style.animationDuration = 6 + Math.random() * 8 + "s";
    p.style.animationDelay = Math.random() * 6 + "s";
    ambient.appendChild(p);
  }
}
spawnParticles();

function launchBirthdayFly() {
  if (!burst) return;
  burst.innerHTML = "";
  for (let i = 0; i < 48; i++) {
    const piece = document.createElement("span");
    piece.className = "confetti";
    piece.style.left = Math.random() * 100 + "vw";
    piece.style.background = COLORS[i % COLORS.length];
    piece.style.setProperty("--dx", (Math.random() - 0.5) * 280 + "px");
    piece.style.setProperty("--rot", (Math.random() > 0.5 ? 1 : -1) * (540 + Math.random() * 720) + "deg");
    piece.style.animationDuration = 1.1 + Math.random() * 0.9 + "s";
    piece.style.animationDelay = Math.random() * 0.25 + "s";
    burst.appendChild(piece);
  }
  setTimeout(() => { burst.innerHTML = ""; }, 2300);
}

function setState(state) {
  document.body.dataset.state = state;
}

function nowTime() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function createSpeakerIcon() {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("width", "14");
  svg.setAttribute("height", "14");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "2");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("aria-hidden", "true");

  const poly = document.createElementNS(ns, "polygon");
  poly.setAttribute("points", "11 5 6 9 2 9 2 15 6 15 11 19 11 5");
  const p1 = document.createElementNS(ns, "path");
  p1.setAttribute("d", "M15.54 8.46a5 5 0 0 1 0 7.07");
  const p2 = document.createElementNS(ns, "path");
  p2.setAttribute("d", "M19.07 4.93a10 10 0 0 1 0 14.14");

  svg.appendChild(poly);
  svg.appendChild(p1);
  svg.appendChild(p2);
  return svg;
}

function stopSpeaking() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  if (activeSpeakBtn) {
    activeSpeakBtn.classList.remove("active");
    activeSpeakBtn = null;
  }
  setState("idle");
}

function speakReply(text, btn) {
  if (!("speechSynthesis" in window) || !text) return;
  if (activeSpeakBtn === btn && window.speechSynthesis.speaking) {
    stopSpeaking();
    return;
  }
  stopSpeaking();
  const utter = new SpeechSynthesisUtterance(text);
  activeSpeakBtn = btn;
  btn.classList.add("active");
  utter.onstart = () => {
    setState("replying");
  };
  utter.onend = () => {
    stopSpeaking();
  };
  utter.onerror = () => {
    stopSpeaking();
  };
  window.speechSynthesis.speak(utter);
}

function appendFormatted(el, text) {
  const parts = String(text).split(/(\*\*.*?\*\*)/g);
  el.textContent = "";
  for (const part of parts) {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      const strong = document.createElement("strong");
      strong.textContent = part.slice(2, -2);
      el.appendChild(strong);
    } else {
      el.appendChild(document.createTextNode(part));
    }
  }
}

function add(role, text, attachment = null) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  if (attachment && attachment.data) {
    if (attachment.isImage) {
      const img = document.createElement("img");
      img.src = attachment.data;
      img.alt = attachment.name || "Uploaded photo";
      div.appendChild(img);
    } else {
      const doc = document.createElement("span");
      doc.className = "doc-tag";
      doc.textContent = attachment.name || "Document";
      div.appendChild(doc);
    }
  }
  const body = document.createElement("span");
  appendFormatted(body, text);

  const footer = document.createElement("div");
  footer.className = "msg-footer";

  let speakBtn = null;
  if (role === "model") {
    speakBtn = document.createElement("button");
    speakBtn.type = "button";
    speakBtn.className = "msg-speak-btn";
    speakBtn.title = "Listen to this reply";
    speakBtn.setAttribute("aria-label", "Listen to this reply");
    speakBtn.appendChild(createSpeakerIcon());
    speakBtn.onclick = () => speakReply(body.textContent || "", speakBtn);
    footer.appendChild(speakBtn);
  }

  const ts = document.createElement("span");
  ts.className = "time";
  ts.textContent = nowTime();
  footer.appendChild(ts);

  div.appendChild(body);
  div.appendChild(footer);
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return { body, speakBtn };
}

function post(url, data) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": token },
    body: JSON.stringify(data),
  });
}

function clearPhoto() {
  selectedFileData = "";
  selectedFileName = "";
  selectedIsImage = false;
  if (photoInput) photoInput.value = "";
  if (previewImg) {
    previewImg.src = "";
    previewImg.hidden = true;
  }
  if (previewName) previewName.textContent = "";
  if (previewBar) previewBar.hidden = true;
}

if (photoInput) {
  photoInput.addEventListener("change", () => {
    const file = photoInput.files && photoInput.files[0];
    if (!file) return;
    selectedFileName = file.name;
    selectedIsImage = file.type.startsWith("image/");
    const reader = new FileReader();
    reader.onload = () => {
      const raw = String(reader.result || "");
      if (!selectedIsImage) {
        selectedFileData = raw;
        previewImg.src = "";
        previewImg.hidden = true;
        previewName.textContent = selectedFileName;
        previewBar.hidden = false;
        return;
      }
      const img = new Image();
      img.onload = () => {
        const maxSide = 1024;
        const scale = Math.min(1, maxSide / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1, Math.round(img.width * scale));
        canvas.height = Math.max(1, Math.round(img.height * scale));
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        selectedFileData = canvas.toDataURL("image/jpeg", 0.82);
        previewImg.src = selectedFileData;
        previewImg.hidden = false;
        previewName.textContent = selectedFileName;
        previewBar.hidden = false;
      };
      img.src = raw;
    };
    reader.readAsDataURL(file);
  });
}

if (removePhotoBtn) {
  removePhotoBtn.onclick = clearPhoto;
}

async function sendMessage(text) {
  const attachment = selectedFileData
    ? { data: selectedFileData, name: selectedFileName, isImage: selectedIsImage }
    : null;
  if (!text && !attachment) return;
  add("user", text || (attachment.isImage ? "" : attachment.name), attachment);
  input.value = "";
  clearPhoto();
  send.disabled = true;
  setState("sending");
  const { body: bubble } = add("model", "Typing...");
  try {
    const res = await post("/chat/", {
      message: text,
      image: attachment && attachment.isImage ? attachment.data : "",
      file_name: attachment ? attachment.name : "",
    });
    const data = await res.json();
    const reply = data.reply || data.error || "No reply.";
    appendFormatted(bubble, reply);
    launchBirthdayFly();
    if (!window.speechSynthesis || !window.speechSynthesis.speaking) {
      setState("idle");
    }
  } catch (err) {
    bubble.textContent = "Network error. Try again.";
    setState("idle");
  }
  send.disabled = false;
}

let typingTimer;
if (input) {
  input.addEventListener("input", () => {
    if (input.value.trim()) {
      setState("typing");
      clearTimeout(typingTimer);
      typingTimer = setTimeout(() => {
        if (document.body.dataset.state === "typing") setState("idle");
      }, 1400);
    } else {
      setState("idle");
    }
  });
}

if (chips) {
  chips.addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-prompt]");
    if (btn) sendMessage(btn.dataset.prompt);
  });
}

if (themeBtn) {
  themeBtn.onclick = () => {
    const next = document.body.dataset.theme === "night" ? "day" : "night";
    const apply = () => {
      document.body.dataset.theme = next;
    };
    if (document.startViewTransition) {
      document.startViewTransition(apply);
    } else {
      apply();
    }
    themeBtn.textContent = next === "night" ? "Light Theme" : "Dark Theme";
  };
}

if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    await sendMessage(input.value.trim());
  });
}

if (clearBtn) {
  clearBtn.onclick = async () => {
    stopSpeaking();
    setState("clearing");
    try {
      await post("/clear/", {});
    } finally {
      [...log.querySelectorAll(".msg")].forEach((m) => m.remove());
      launchBirthdayFly();
      setTimeout(() => setState("idle"), 1100);
    }
  };
}