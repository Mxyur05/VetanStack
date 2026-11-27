(() => {
  const canvas = document.getElementById("liveWallpaper");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");

  const SCENES = [
    { id: "misty_lake", label: "Misty Lake" },
    { id: "aurora_pines", label: "Nordic Aurora" },
    { id: "calm_ocean", label: "Serene Coast" }
  ];

  const MODES = [
    { value: "auto", label: "Auto" },
    { value: "misty_lake", label: "Misty Lake" },
    { value: "aurora_pines", label: "Nordic Aurora" },
    { value: "calm_ocean", label: "Serene Coast" }
  ];

  const isLoginScreen = document.body.dataset.wallpaperControls === "off";
  const SWITCH_INTERVAL_MS = isLoginScreen ? 7000 : 15000;
  const FADE_DURATION_MS = isLoginScreen ? 1800 : 2400;

  let mode = isLoginScreen ? "auto" : (localStorage.getItem("payroll_wp_mode") || "auto");
  if (!["auto", "misty_lake", "aurora_pines", "calm_ocean"].includes(mode)) {
    mode = "auto";
  }

  let currentIndex = mode === "auto"
    ? 0
    : Math.max(0, SCENES.findIndex(s => s.id === mode));
  let prevIndex = null;
  let fadeStart = 0;
  let lastSwitchTime = performance.now();

  let w = 0, h = 0, dpr = 1, animId = null;

  const stars = Array.from({ length: 65 }, () => ({
    x: Math.random(),
    y: Math.random() * 0.52,
    r: Math.random() * 1.4 + 0.4,
    phase: Math.random() * Math.PI * 2,
    speed: Math.random() * 0.015 + 0.005
  }));

  const motes = Array.from({ length: 28 }, () => ({
    x: Math.random(),
    y: Math.random() * 0.85 + 0.1,
    r: Math.random() * 2.2 + 1.0,
    vx: (Math.random() - 0.5) * 0.00025,
    vy: -(Math.random() * 0.0003 + 0.0001),
    phase: Math.random() * Math.PI * 2
  }));

  const clouds = Array.from({ length: 5 }, (_, i) => ({
    x: i * 0.24,
    y: 0.44 + (i % 3) * 0.055,
    width: 0.38 + (i % 2) * 0.14,
    height: 0.055 + (i % 3) * 0.015,
    speed: 0.00008 + i * 0.00002
  }));

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function drawRidge(baseY, amp1, amp2, freq1, freq2, offset, color) {
    ctx.beginPath();
    ctx.moveTo(0, h);
    for (let x = 0; x <= w + 20; x += 16) {
      const nx = x / w;
      const y =
        baseY * h -
        Math.sin(nx * freq1 + offset) * (amp1 * h) -
        Math.cos(nx * freq2 + offset * 1.4) * (amp2 * h);
      ctx.lineTo(x, y);
    }
    ctx.lineTo(w, h);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
  }

  function drawMistyLake(t) {
    const sky = ctx.createLinearGradient(0, 0, 0, h * 0.68);
    sky.addColorStop(0, "#19323c");
    sky.addColorStop(0.45, "#2f5761");
    sky.addColorStop(0.82, "#639696");
    sky.addColorStop(1, "#a8cbb7");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, w, h);

    const glow = ctx.createRadialGradient(w * 0.72, h * 0.26, 8, w * 0.72, h * 0.26, h * 0.28);
    glow.addColorStop(0, "rgba(235, 248, 240, 0.55)");
    glow.addColorStop(0.4, "rgba(182, 222, 207, 0.18)");
    glow.addColorStop(1, "rgba(182, 222, 207, 0)");
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, w, h);

    for (const s of stars) {
      const alpha = 0.2 + 0.35 * Math.sin(t * s.speed * 60 + s.phase);
      ctx.fillStyle = `rgba(240, 252, 248, ${Math.max(0.05, alpha)})`;
      ctx.beginPath();
      ctx.arc(s.x * w, s.y * h * 0.65, s.r, 0, Math.PI * 2);
      ctx.fill();
    }

    drawRidge(0.56, 0.085, 0.04, 4.2, 9.5, 0.6, "rgba(38, 72, 80, 0.72)");
    drawRidge(0.61, 0.065, 0.032, 5.4, 12.0, 2.1, "rgba(28, 56, 64, 0.86)");
    drawRidge(0.66, 0.042, 0.02, 7.0, 15.0, 3.8, "#1b3a44");

    for (const c of clouds) {
      c.x = (c.x + c.speed) % 1.4;
      const cx = (c.x - 0.2) * w;
      const cy = c.y * h;
      const grad = ctx.createRadialGradient(cx, cy, 10, cx, cy, c.width * w * 0.5);
      grad.addColorStop(0, "rgba(215, 238, 230, 0.22)");
      grad.addColorStop(1, "rgba(215, 238, 230, 0)");
      ctx.fillStyle = grad;
      ctx.fillRect(cx - c.width * w * 0.5, cy - c.height * h, c.width * w, c.height * h * 2);
    }

    const waterY = h * 0.66;
    const water = ctx.createLinearGradient(0, waterY, 0, h);
    water.addColorStop(0, "#244852");
    water.addColorStop(0.5, "#1b3842");
    water.addColorStop(1, "#12262e");
    ctx.fillStyle = water;
    ctx.fillRect(0, waterY, w, h - waterY);

    for (let i = 0; i < 18; i++) {
      const ratio = i / 18;
      const y = waterY + ratio * (h - waterY) + Math.sin(t * 1.2 + i) * 2;
      const width = (60 + ratio * 160) * (0.85 + 0.15 * Math.sin(t * 1.5 + i * 2));
      const x = w * 0.72 - width * 0.5 + Math.sin(t * 0.8 + i) * 18;
      ctx.fillStyle = `rgba(195, 232, 222, ${0.14 * (1 - ratio * 0.6)})`;
      ctx.fillRect(x, y, width, 1.5);
    }

    for (const m of motes) {
      m.x = (m.x + m.vx + 1) % 1;
      m.y += m.vy;
      if (m.y < 0.15) m.y = 0.92;
      const pulse = 0.35 + 0.45 * Math.sin(t * 2.2 + m.phase);
      ctx.fillStyle = `rgba(210, 250, 225, ${pulse})`;
      ctx.beginPath();
      ctx.arc(m.x * w, m.y * h, m.r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawAuroraPines(t) {
    const sky = ctx.createLinearGradient(0, 0, 0, h);
    sky.addColorStop(0, "#0b1926");
    sky.addColorStop(0.55, "#132e3d");
    sky.addColorStop(1, "#1c434d");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, w, h);

    for (const s of stars) {
      const alpha = 0.3 + 0.6 * Math.sin(t * s.speed * 70 + s.phase);
      ctx.fillStyle = `rgba(235, 248, 255, ${Math.max(0.1, alpha)})`;
      ctx.beginPath();
      ctx.arc(s.x * w, s.y * h, s.r, 0, Math.PI * 2);
      ctx.fill();
    }

    for (let band = 0; band < 3; band++) {
      ctx.beginPath();
      const base = h * (0.24 + band * 0.08);
      ctx.moveTo(0, base);
      for (let x = 0; x <= w + 20; x += 18) {
        const nx = x / w;
        const y =
          base +
          Math.sin(nx * 5 + t * (0.55 + band * 0.15) + band) * 34 +
          Math.cos(nx * 9 - t * 0.4) * 18;
        ctx.lineTo(x, y);
      }
      ctx.lineTo(w, base + 130);
      ctx.lineTo(0, base + 130);
      ctx.closePath();

      const aur = ctx.createLinearGradient(0, base - 30, 0, base + 120);
      aur.addColorStop(0, "rgba(72, 229, 178, 0)");
      aur.addColorStop(0.45, band === 1 ? "rgba(86, 204, 242, 0.22)" : "rgba(72, 229, 178, 0.24)");
      aur.addColorStop(1, "rgba(72, 229, 178, 0)");
      ctx.fillStyle = aur;
      ctx.fill();
    }

    drawRidge(0.74, 0.075, 0.03, 4.5, 11.0, 1.3, "#0e222c");
    drawRidge(0.82, 0.045, 0.025, 6.2, 16.0, 2.9, "#09171f");
  }

  function drawCalmOcean(t) {
    const sky = ctx.createLinearGradient(0, 0, 0, h * 0.62);
    sky.addColorStop(0, "#243b55");
    sky.addColorStop(0.55, "#486b82");
    sky.addColorStop(1, "#a3c6c4");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, w, h);

    const sun = ctx.createRadialGradient(w * 0.5, h * 0.56, 12, w * 0.5, h * 0.56, h * 0.32);
    sun.addColorStop(0, "rgba(255, 244, 222, 0.75)");
    sun.addColorStop(0.35, "rgba(232, 213, 183, 0.25)");
    sun.addColorStop(1, "rgba(232, 213, 183, 0)");
    ctx.fillStyle = sun;
    ctx.fillRect(0, 0, w, h);

    const waveColors = ["#335c6e", "#284b5c", "#1e3c4b", "#162f3c"];
    for (let layer = 0; layer < 4; layer++) {
      const baseY = h * (0.58 + layer * 0.1);
      ctx.beginPath();
      ctx.moveTo(0, h);
      for (let x = 0; x <= w + 20; x += 16) {
        const nx = x / w;
        const y =
          baseY +
          Math.sin(nx * (6 + layer * 1.5) + t * (0.7 + layer * 0.18) + layer) * (8 + layer * 2) +
          Math.cos(nx * 11 - t * 0.5) * 4;
        ctx.lineTo(x, y);
      }
      ctx.lineTo(w, h);
      ctx.closePath();
      ctx.fillStyle = waveColors[layer];
      ctx.fill();
    }
  }

  function drawSceneById(id, t) {
    if (id === "aurora_pines") drawAuroraPines(t);
    else if (id === "calm_ocean") drawCalmOcean(t);
    else drawMistyLake(t);
  }

  function transitionToIndex(nextIdx, now) {
    if (nextIdx === currentIndex) return;
    prevIndex = currentIndex;
    currentIndex = nextIdx;
    fadeStart = now;
    lastSwitchTime = now;
  }

  // Click-to-cycle single button (no drawer/menu) on post-login pages
  if (!isLoginScreen) {
    const wrap = document.createElement("div");
    wrap.className = "wp-control-wrap no-print";

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "wallpaper-btn";
    btn.title = "Click to switch background (Auto / Misty Lake / Nordic Aurora / Serene Coast)";

    function syncUI() {
      const activeLabel = mode === "auto" ? `Auto - ${SCENES[currentIndex].label}` : SCENES[currentIndex].label;
      btn.innerHTML = `<span class="wp-dot ${mode === "auto" ? "auto" : ""}"></span><span>${activeLabel}</span>`;
    }

    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const idxInModes = MODES.findIndex(m => m.value === mode);
      const nextMode = MODES[(idxInModes + 1) % MODES.length].value;
      mode = nextMode;
      localStorage.setItem("payroll_wp_mode", mode);

      const now = performance.now();
      if (mode === "auto") {
        lastSwitchTime = now;
        transitionToIndex((currentIndex + 1) % SCENES.length, now);
      } else {
        const sceneIdx = SCENES.findIndex(s => s.id === mode);
        if (sceneIdx !== -1) transitionToIndex(sceneIdx, now);
      }
      syncUI();
    });

    wrap.appendChild(btn);
    document.body.appendChild(wrap);

    window.__syncWallpaperUI = syncUI;
    syncUI();
  }

  function render(now) {
    if (mode === "auto" && now - lastSwitchTime >= SWITCH_INTERVAL_MS) {
      transitionToIndex((currentIndex + 1) % SCENES.length, now);
      if (window.__syncWallpaperUI) window.__syncWallpaperUI();
    }

    const t = now * 0.001;
    ctx.save();
    ctx.globalAlpha = 1;

    if (prevIndex !== null) {
      const elapsed = now - fadeStart;
      const progress = Math.min(1, elapsed / FADE_DURATION_MS);
      const alpha = -(Math.cos(Math.PI * progress) - 1) / 2;

      drawSceneById(SCENES[prevIndex].id, t);
      ctx.globalAlpha = alpha;
      drawSceneById(SCENES[currentIndex].id, t);

      if (progress >= 1) {
        prevIndex = null;
      }
    } else {
      drawSceneById(SCENES[currentIndex].id, t);
    }

    ctx.restore();
    animId = requestAnimationFrame(render);
  }

  document.addEventListener("visibilitychange", () => {
    if (document.hidden && animId) {
      cancelAnimationFrame(animId);
      animId = null;
    } else if (!document.hidden && !animId) {
      lastSwitchTime = performance.now();
      animId = requestAnimationFrame(render);
    }
  });

  window.addEventListener("resize", resize);
  resize();
  animId = requestAnimationFrame(render);
})();
