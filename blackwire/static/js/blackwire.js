const baseUrl = ""; // same origin

/* ----------------- TOASTS ----------------- */

function showToast(message, type = "info") {
  const container = document.getElementById("toast");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = "toast";

  const iconSpan = document.createElement("span");
  iconSpan.className = "toast-icon";

  if (type === "error") iconSpan.textContent = "⚠️";
  else if (type === "success") iconSpan.textContent = "✅";
  else iconSpan.textContent = "ℹ️";

  const textSpan = document.createElement("span");
  textSpan.textContent = message;

  const closeBtn = document.createElement("button");
  closeBtn.className = "toast-close";
  closeBtn.textContent = "✕";
  closeBtn.onclick = () => container.removeChild(toast);

  toast.appendChild(iconSpan);
  toast.appendChild(textSpan);
  toast.appendChild(closeBtn);

  container.appendChild(toast);

  setTimeout(() => {
    if (container.contains(toast)) container.removeChild(toast);
  }, 2500);
}

/* ----------------- API ----------------- */

async function api(path, options = {}) {
  options.headers = options.headers || {};
  options.headers["Content-Type"] = "application/json";

  let res;
  let data = {};
  try {
    res = await fetch(baseUrl + path, options);
    try {
      data = await res.json();
    } catch (e) {
      data = {};
    }
  } catch (e) {
    showToast("Connection error", "error");
    throw e;
  }

  if (!res.ok) {
    const msg =
      (data && data.error) ||
      (data && data.message) ||
      "Request failed (" + res.status + ")";
    showToast(msg, "error");
    throw new Error(msg);
  }

  return data;
}

/* ----------------- MOUSE ----------------- */

function move(dx, dy) {
  api("/mouse/move", {
    method: "POST",
    body: JSON.stringify({ dx, dy }),
  }).catch(() => {});
}

function clickMouse(button) {
  api("/mouse/click", {
    method: "POST",
    body: JSON.stringify({ button }),
  }).catch(() => {});
}

/* ----------------- KEYBOARD ----------------- */

function pressKey(key) {
  api("/key/press", {
    method: "POST",
    body: JSON.stringify({ key }),
  }).catch(() => {});
}

/* ----------------- TOUCHPAD ----------------- */

let lastX = null;
let lastY = null;
let startX = null;
let startY = null;
let startTime = null;

const SPEED = parseFloat(
  document.body.dataset.touchpadSpeed || "1.2"
);

function setupTouchpad() {
  const touchpad = document.getElementById("touchpad");
  if (!touchpad) return;

  touchpad.addEventListener("touchstart", (e) => {
    const t = e.touches[0];
    lastX = t.clientX;
    lastY = t.clientY;
    startX = t.clientX;
    startY = t.clientY;
    startTime = Date.now();
  });

  touchpad.addEventListener("touchmove", (e) => {
    e.preventDefault();
    const t = e.touches[0];
    const dx = (t.clientX - lastX) * SPEED;
    const dy = (t.clientY - lastY) * SPEED;
    lastX = t.clientX;
    lastY = t.clientY;
    move(dx, dy);
  });

  touchpad.addEventListener("touchend", () => {
    const endTime = Date.now();
    const duration = endTime - startTime;

    const movedDistance = Math.hypot(
      (lastX || startX) - startX,
      (lastY || startY) - startY
    );

    if (duration < 200 && movedDistance < 10) {
      clickMouse("left");
    }

    lastX = lastY = startX = startY = startTime = null;
  });
}

/* ----------------- RIPPLE EFFECT ----------------- */

function createRipple(e, el) {
  const rect = el.getBoundingClientRect();
  const circle = document.createElement("span");
  circle.classList.add("ripple-circle");

  const size = Math.max(rect.width, rect.height);
  circle.style.width = circle.style.height = size + "px";

  const x = (e.touches ? e.touches[0].clientX : e.clientX) - rect.left;
  const y = (e.touches ? e.touches[0].clientY : e.clientY) - rect.top;

  circle.style.left = x - size / 2 + "px";
  circle.style.top = y - size / 2 + "px";

  el.appendChild(circle);

  circle.addEventListener("animationend", () => {
    if (el.contains(circle)) el.removeChild(circle);
  });
}

/* ----------------- KEYBOARD BINDINGS ----------------- */

function setupKeyboard() {
  const keys = document.querySelectorAll(".key");
  keys.forEach((btn) => {
    const key = btn.getAttribute("data-key");
    const handler = (e) => {
      e.preventDefault();
      createRipple(e, btn);
      pressKey(key);
    };
    btn.addEventListener("touchstart", handler);
    btn.addEventListener("click", handler);
  });
}

/* ----------------- MOUSE BUTTON BINDINGS ----------------- */

function setupMouseButtons() {
  const mouseButtons = document.querySelectorAll("[data-mouse]");
  mouseButtons.forEach((btn) => {
    const button = btn.getAttribute("data-mouse");
    const handler = (e) => {
      e.preventDefault();
      createRipple(e, btn);
      clickMouse(button);
    };
    btn.addEventListener("touchstart", handler);
    btn.addEventListener("click", handler);
  });
}

/* ----------------- THEME TOGGLE ----------------- */

function applyTheme(theme) {
  document.body.dataset.theme = theme;
  const toggle = document.getElementById("themeToggle");
  if (!toggle) return;
  toggle.textContent = theme === "dark" ? "🌙" : "☀️";
}

function setupThemeToggle() {
  const toggle = document.getElementById("themeToggle");
  if (!toggle) return;

  const saved =
    window.localStorage && localStorage.getItem("blackwire-theme");
  const initial = saved === "light" || saved === "dark" ? saved : "dark";
  applyTheme(initial);

  toggle.addEventListener("click", () => {
    const current = document.body.dataset.theme || "dark";
    const next = current === "dark" ? "light" : "dark";
    applyTheme(next);
    if (window.localStorage) {
      localStorage.setItem("blackwire-theme", next);
    }
  });
}

/* ----------------- INIT ----------------- */

window.addEventListener("load", () => {
  setupTouchpad();
  setupKeyboard();
  setupMouseButtons();
  setupThemeToggle();
});
