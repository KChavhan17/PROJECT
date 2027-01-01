const form = document.getElementById("form");
const input = document.getElementById("text");
const log = document.getElementById("log");
const send = document.getElementById("send");
const token = document.querySelector("[name=csrfmiddlewaretoken]").value;

function add(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return div;
}

function post(url, data) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": token },
    body: JSON.stringify(data),
  });
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  add("user", text);
  input.value = "";
  send.disabled = true;
  const bubble = add("model", "Typing...");
  try {
    const res = await post("/chat/", { message: text });
    const data = await res.json();
    bubble.textContent = data.reply || data.error;
  } catch (err) {
    bubble.textContent = "Network error. Try again.";
  }
  send.disabled = false;
});

document.getElementById("clear").onclick = async () => {
  await post("/clear/", {});
  log.innerHTML = "";
};