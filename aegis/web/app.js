// AEGIS 오브 애니메이션 + 대화 로직 (의존성 없는 순수 JS)

const canvas = document.getElementById("orb");
const ctx = canvas.getContext("2d");
const statusEl = document.getElementById("status");
const messagesEl = document.getElementById("messages");
const form = document.getElementById("composer");
const input = document.getElementById("input");
const sendBtn = document.getElementById("send");

// --- 오브 애니메이션 ---
// level: 현재 활성도(0=대기, 1=응답 중). target으로 부드럽게 수렴한다.
let level = 0;
let target = 0;
let t = 0;
let cssSize = 0;

function resize() {
  const dpr = window.devicePixelRatio || 1;
  const size = Math.max(220, Math.min(window.innerWidth * 0.7, window.innerHeight * 0.42));
  canvas.width = size * dpr;
  canvas.height = size * dpr;
  canvas.style.width = size + "px";
  canvas.style.height = size + "px";
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  cssSize = size;
}
window.addEventListener("resize", resize);
resize();

// 궤도를 도는 입자들 ("은하수" 느낌)
const particles = [];
for (let i = 0; i < 110; i++) {
  particles.push({
    angle: Math.random() * Math.PI * 2,
    radius: 0.5 + Math.random() * 0.46, // 반지름의 비율
    speed: (0.2 + Math.random() * 0.9) * (Math.random() < 0.5 ? 1 : -1),
    size: 0.5 + Math.random() * 1.9,
  });
}

const rings = [
  { r: 0.30, w: 1.5, sp: 0.30, dash: [] },
  { r: 0.41, w: 1.0, sp: -0.50, dash: [4, 10] },
  { r: 0.53, w: 2.0, sp: 0.20, dash: [2, 7] },
  { r: 0.67, w: 1.0, sp: -0.15, dash: [30, 16] },
  { r: 0.82, w: 1.5, sp: 0.10, dash: [2, 14] },
];

function draw() {
  t += 0.016;
  level += (target - level) * 0.05;

  const w = cssSize;
  const cx = w / 2;
  const cy = w / 2;
  const R = w * 0.5;
  const glow = 0.35 + level * 0.65;

  ctx.clearRect(0, 0, w, w);
  ctx.globalCompositeOperation = "lighter";

  // 중심 코어 (맥동)
  const coreR = R * (0.16 + 0.03 * Math.sin(t * (2 + level * 4)) + level * 0.05);
  const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, coreR * 2.6);
  grad.addColorStop(0, `rgba(225,250,255,${0.9 * glow})`);
  grad.addColorStop(0.3, `rgba(95,210,255,${0.55 * glow})`);
  grad.addColorStop(1, "rgba(95,210,255,0)");
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(cx, cy, coreR * 2.6, 0, Math.PI * 2);
  ctx.fill();

  // 회전 링
  for (const ring of rings) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(t * ring.sp * (1 + level * 2));
    ctx.beginPath();
    ctx.strokeStyle = `rgba(95,210,255,${0.22 + level * 0.5})`;
    ctx.lineWidth = ring.w;
    ctx.setLineDash(ring.dash);
    ctx.arc(0, 0, R * ring.r, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  // 궤도 입자
  for (const p of particles) {
    p.angle += p.speed * 0.01 * (1 + level * 2.5);
    const pr = R * p.radius;
    const x = cx + Math.cos(p.angle) * pr;
    const y = cy + Math.sin(p.angle) * pr;
    const s = p.size * (1 + level);
    ctx.beginPath();
    ctx.fillStyle = `rgba(150,230,255,${0.25 + level * 0.6})`;
    ctx.arc(x, y, s, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.globalCompositeOperation = "source-over";
  requestAnimationFrame(draw);
}
draw();

// --- 대화 ---
function addMessage(role, text) {
  const el = document.createElement("div");
  el.className = "msg " + role;
  el.textContent = text;
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return el;
}

function setStatus(text, lvl) {
  statusEl.textContent = text;
  target = lvl;
}

let busy = false;

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text || busy) return;

  busy = true;
  sendBtn.disabled = true;
  input.value = "";
  addMessage("user", text);

  setStatus("응답 중…", 1);
  const aegisEl = addMessage("aegis", "");

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      aegisEl.textContent += decoder.decode(value, { stream: true });
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }
  } catch (err) {
    aegisEl.textContent += "\n[연결 오류] " + err;
  } finally {
    setStatus("대기 중", 0);
    busy = false;
    sendBtn.disabled = false;
    input.focus();
  }
});

input.focus();
