/* =========================================================
   SENIOR CREATIVE CANVAS: Paralaks, Uchar yulduzlar,
   Konstellatsiya chiziqlari va Particle Burst fizikasi
   ========================================================= */
const canvas = document.getElementById("cosmosCanvas");
const ctx = canvas.getContext("2d");

let width = 0;
let height = 0;
let dpr = Math.min(window.devicePixelRatio || 1, 2);

const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
let bgStars = [];
let shootingStars = [];
let particles = [];
let connectedPoints = []; // Ochilgan yulduzlarning (x%, y%) koordinatalari

function resize() {
  width = window.innerWidth;
  height = window.innerHeight;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  // Turli chuqurlikdagi yulduzlar (paralaks uchun depth: 0.2..1.0)
  bgStars = Array.from({ length: 140 }, () => ({
    x: Math.random() * width,
    y: Math.random() * height,
    r: Math.random() * 1.4 + 0.25,
    alpha: Math.random() * 0.7 + 0.15,
    twinkleSpeed: Math.random() * 0.015 + 0.004,
    phase: Math.random() * Math.PI * 2,
    depth: Math.random() * 0.8 + 0.2,
  }));
}

window.addEventListener("resize", resize);
resize();

// Sichqoncha va barmoq harakatiga yumshoq ergashish (paralaks)
function updatePointer(clientX, clientY) {
  pointer.tx = (clientX / width - 0.5) * 28;
  pointer.ty = (clientY / height - 0.5) * 28;
}
window.addEventListener("mousemove", (e) => updatePointer(e.clientX, e.clientY));
window.addEventListener("touchmove", (e) => {
  if (e.touches[0]) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });

// Uchar yulduz yaratish
function spawnShootingStar() {
  const startX = Math.random() * width * 0.7;
  const startY = Math.random() * height * 0.35;
  shootingStars.push({
    x: startX,
    y: startY,
    vx: 6 + Math.random() * 4,
    vy: 2.5 + Math.random() * 2,
    life: 1,
    len: 90 + Math.random() * 70,
  });
}
setInterval(() => {
  if (Math.random() > 0.35) spawnShootingStar();
}, 3200);

// Yulduz bosilganda oltin uchqunlar sochilishi
function spawnBurst(x, y, count = 28) {
  for (let i = 0; i < count; i++) {
    const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.4;
    const speed = 1.2 + Math.random() * 3.4;
    particles.push({
      x,
      y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      r: Math.random() * 2.2 + 0.6,
      alpha: 1,
      decay: 0.014 + Math.random() * 0.018,
      color: Math.random() > 0.35 ? "246, 211, 139" : "125, 211, 252",
    });
  }
}

function render(time) {
  ctx.clearRect(0, 0, width, height);

  // Silliq paralaks interpolatsiya
  pointer.x += (pointer.tx - pointer.x) * 0.05;
  pointer.y += (pointer.ty - pointer.y) * 0.05;

  // 1. Nozik tumanlik (Nebula glow)
  const neb = ctx.createRadialGradient(
    width * 0.5 - pointer.x * 0.5,
    height * 0.45 - pointer.y * 0.5,
    20,
    width * 0.5,
    height * 0.45,
    Math.max(width, height) * 0.55
  );
  neb.addColorStop(0, "rgba(125, 211, 252, 0.045)");
  neb.addColorStop(0.5, "rgba(246, 211, 139, 0.018)");
  neb.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = neb;
  ctx.fillRect(0, 0, width, height);

  // 2. Orqa fon yulduzlari
  for (const s of bgStars) {
    const twinkle = 0.55 + Math.sin(time * s.twinkleSpeed * 0.06 + s.phase) * 0.45;
    const x = s.x - pointer.x * s.depth;
    const y = s.y - pointer.y * s.depth;
    ctx.beginPath();
    ctx.arc(x, y, s.r, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(244, 241, 234, ${s.alpha * twinkle})`;
    ctx.fill();
  }

  // 3. Ulangan konstellatsiya chiziqlari (nurli chiziqlar)
  if (connectedPoints.length > 1) {
    ctx.save();
    ctx.beginPath();
    connectedPoints.forEach((pt, idx) => {
      const px = (pt.x / 100) * width;
      const py = (pt.y / 100) * height;
      if (idx === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.strokeStyle = "rgba(246, 211, 139, 0.45)";
    ctx.lineWidth = 1.25;
    ctx.shadowColor = "rgba(246, 211, 139, 0.7)";
    ctx.shadowBlur = 12;
    ctx.stroke();
    ctx.restore();
  }

  // 4. Uchar yulduzlar
  for (let i = shootingStars.length - 1; i >= 0; i--) {
    const st = shootingStars[i];
    st.x += st.vx;
    st.y += st.vy;
    st.life -= 0.015;
    if (st.life <= 0) {
      shootingStars.splice(i, 1);
      continue;
    }
    const grad = ctx.createLinearGradient(
      st.x,
      st.y,
      st.x - st.vx * (st.len / 6),
      st.y - st.vy * (st.len / 6)
    );
    grad.addColorStop(0, `rgba(244, 241, 234, ${st.life})`);
    grad.addColorStop(1, "rgba(244, 241, 234, 0)");
    ctx.beginPath();
    ctx.moveTo(st.x, st.y);
    ctx.lineTo(st.x - st.vx * (st.len / 6), st.y - st.vy * (st.len / 6));
    ctx.strokeStyle = grad;
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  // 5. Uchqunlar (Particles)
  for (let i = particles.length - 1; i >= 0; i--) {
    const p = particles[i];
    p.x += p.vx;
    p.y += p.vy;
    p.vx *= 0.96;
    p.vy *= 0.96;
    p.alpha -= p.decay;
    if (p.alpha <= 0) {
      particles.splice(i, 1);
      continue;
    }
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(${p.color}, ${p.alpha})`;
    ctx.fill();
  }

  requestAnimationFrame(render);
}
requestAnimationFrame(render);

/* =========================================================
   Kirish Typewriter effekti
   ========================================================= */
const subtitleEl = document.getElementById("introSubtitle");
const fullText = subtitleEl.dataset.text || "";
let charIdx = 0;

function typeWriter() {
  if (charIdx < fullText.length) {
    subtitleEl.textContent += fullText.charAt(charIdx);
    charIdx++;
    setTimeout(typeWriter, 38);
  }
}
setTimeout(typeWriter, 500);

/* =========================================================
   Interaktiv oqim & Audio Fade-In
   ========================================================= */
const introScreen = document.getElementById("introScreen");
const universeScreen = document.getElementById("universeScreen");
const startBtn = document.getElementById("startBtn");
const bgMusic = document.getElementById("bgMusic");
const musicToggle = document.getElementById("musicToggle");
const starModal = document.getElementById("starModal");
const finalModal = document.getElementById("finalModal");
const progressCount = document.getElementById("progressCount");
const hudStatus = document.getElementById("hudStatus");

let visitId = null;
const openedIds = new Set();
const totalStars = window.TOTAL_STARS || 5;

function fadeInAudio(audio, target = 0.65) {
  audio.volume = 0;
  const step = setInterval(() => {
    if (audio.volume < target) {
      audio.volume = Math.min(target, audio.volume + 0.03);
    } else {
      clearInterval(step);
    }
  }, 80);
}

startBtn.addEventListener("click", async () => {
  spawnBurst(width / 2, height / 2, 42);
  introScreen.classList.remove("active");
  universeScreen.classList.add("active");

  try {
    await bgMusic.play();
    fadeInAudio(bgMusic);
  } catch (e) {
    musicToggle.classList.add("muted");
  }

  try {
    const res = await fetch("/api/visit", { method: "POST" });
    const data = await res.json();
    visitId = data.visit_id;
  } catch (e) {}
});

musicToggle.addEventListener("click", () => {
  if (bgMusic.paused) {
    bgMusic.play();
    musicToggle.classList.remove("muted");
  } else {
    bgMusic.pause();
    musicToggle.classList.add("muted");
  }
});

// Yulduz bosilganda konstellatsiya ulanishi
document.querySelectorAll(".celestial-node").forEach((node) => {
  node.addEventListener("click", async () => {
    const id = node.dataset.id;
    const xPct = parseFloat(node.dataset.x);
    const yPct = parseFloat(node.dataset.y);
    const rect = node.getBoundingClientRect();

    // Uchqun portlashi
    spawnBurst(rect.left + rect.width / 2, rect.top + rect.height / 2, 32);

    if (!openedIds.has(id)) {
      openedIds.add(id);
      connectedPoints.push({ x: xPct, y: yPct });
      node.classList.add("opened");

      const current = String(openedIds.size).padStart(2, "0");
      const total = String(totalStars).padStart(2, "0");
      progressCount.textContent = `${current} / ${total}`;
      hudStatus.textContent =
        openedIds.size >= totalStars
          ? "Barcha nurlar ulandi"
          : `${openedIds.size} ta nur ulandi`;
    }

    const res = await fetch(`/api/star/${id}/open`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ visit_id: visitId }),
    });
    const data = await res.json();

    document.getElementById("modalIndex").textContent = `0${parseInt(node.dataset.index, 10) + 1}`;
    document.getElementById("modalTitle").textContent = data.title;
    document.getElementById("modalMessage").textContent = data.message;
    starModal.classList.remove("hidden");
  });
});

document.getElementById("closeModalBtn").addEventListener("click", () => {
  starModal.classList.add("hidden");
  if (openedIds.size >= totalStars) {
    // Finalda markazda katta oltin uchqun
    spawnBurst(width / 2, height / 2, 60);
    setTimeout(() => finalModal.classList.remove("hidden"), 600);
  }
});

document.querySelectorAll(".reaction-btn").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const val = btn.dataset.value;
    await fetch("/api/reaction", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ visit_id: visitId, reaction: val }),
    });
    document.getElementById("reactionBtns").classList.add("hidden");
    document.getElementById("reactionThanks").classList.remove("hidden");
  });
});
