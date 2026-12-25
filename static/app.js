(() => {
  "use strict";

  const CATEGORY_LABELS = {
    mlops: "MLOps & Cloud",
    "ml-research": "ML & Research",
    software: "Software Eng.",
  };

  const IS_STATIC = document.querySelector('meta[name="portfolio-mode"]')?.content === "static";
  const FORMSPREE_URL = document.querySelector('meta[name="formspree-url"]')?.content?.trim() || "";

  const state = {
    lens: "all",
    projectFilter: "all",
    projectQuery: "",
    courseTab: "completed",
    courses: [],
    skills: [],
    experiences: [],
    projects: [],
    allExperiences: [],
    allProjects: [],
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function esc(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  // ---------- Theme Toggle ----------
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("bg_theme_v3", theme);
    } catch (_) {
      /* ignore */
    }
    const icon = $("#theme-icon");
    if (!icon) return;
    if (theme === "light") {
      icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>';
    } else {
      icon.innerHTML =
        '<circle cx="12" cy="12" r="4"></circle>' +
        '<path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32l1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>';
    }
  }

  function initTheme() {
    let saved = "light";
    try {
      saved = localStorage.getItem("bg_theme_v3") || "light";
    } catch (_) {
      /* ignore */
    }
    applyTheme(saved);
    const btn = $("#theme-toggle");
    if (btn) {
      btn.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
        applyTheme(next);
      });
    }
  }

  // ---------- Optional Portrait Photo Slot ----------
  function initAvatar() {
    const img = $("#hero-avatar");
    const fallback = $("#hero-avatar-fallback");
    if (!img || !fallback) return;
    img.addEventListener("load", () => {
      img.classList.add("loaded");
      fallback.style.display = "none";
    });
    img.addEventListener("error", () => {
      img.classList.remove("loaded");
      fallback.style.display = "inline";
    });
  }

  // ---------- Subtle Interactive Neural / Cluster Canvas ----------
  function initNeuralCanvas() {
    const canvas = $("#neural-canvas");
    if (!canvas) return;
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let width = 0;
    let height = 0;
    let nodes = [];
    const pointer = { x: -9999, y: -9999 };
    const hero = canvas.parentElement;

    function resize() {
      const rect = hero.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.max(1, Math.floor(width * dpr));
      canvas.height = Math.max(1, Math.floor(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.min(44, Math.max(20, Math.floor((width * height) / 21000)));
      nodes = Array.from({ length: count }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.38,
        vy: (Math.random() - 0.5) * 0.38,
        r: Math.random() * 1.6 + 1.5,
      }));
    }

    function draw() {
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      const nodeColor = dark ? "rgba(108, 140, 255, 0.42)" : "rgba(49, 84, 232, 0.28)";
      const lineBase = dark ? "148, 163, 184" : "100, 116, 139";
      const activeRgb = dark ? "108, 140, 255" : "49, 84, 232";

      ctx.clearRect(0, 0, width, height);

      for (let i = 0; i < nodes.length; i += 1) {
        const a = nodes[i];
        if (!prefersReduced) {
          a.x += a.vx;
          a.y += a.vy;
          if (a.x < 0 || a.x > width) a.vx *= -1;
          if (a.y < 0 || a.y > height) a.vy *= -1;
        }
        for (let j = i + 1; j < nodes.length; j += 1) {
          const b = nodes[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const dist = Math.hypot(dx, dy);
          if (dist < 135) {
            const alpha = (1 - dist / 135) * (dark ? 0.16 : 0.14);
            ctx.strokeStyle = `rgba(${lineBase}, ${alpha.toFixed(3)})`;
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }
        const pd = Math.hypot(a.x - pointer.x, a.y - pointer.y);
        if (pd < 150) {
          const alpha = (1 - pd / 150) * 0.34;
          ctx.strokeStyle = `rgba(${activeRgb}, ${alpha.toFixed(3)})`;
          ctx.lineWidth = 1.1;
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(pointer.x, pointer.y);
          ctx.stroke();
        }

        ctx.fillStyle = nodeColor;
        ctx.beginPath();
        ctx.arc(a.x, a.y, a.r, 0, Math.PI * 2);
        ctx.fill();
      }

      if (!prefersReduced) {
        window.requestAnimationFrame(draw);
      }
    }

    hero.addEventListener("mousemove", (e) => {
      const rect = hero.getBoundingClientRect();
      pointer.x = e.clientX - rect.left;
      pointer.y = e.clientY - rect.top;
    });
    hero.addEventListener("mouseleave", () => {
      pointer.x = -9999;
      pointer.y = -9999;
    });

    window.addEventListener("resize", resize);
    resize();
    draw();
  }

  // ---------- Live Streaming MLOps Console ----------
  function initConsole() {
    const lines = $$("#cpanel-deploy .log-line");
    const bar = $("#console-progress-bar");
    let timers = [];

    function runDeploySequence() {
      timers.forEach((t) => clearTimeout(t));
      timers = [];
      lines.forEach((line) => line.classList.remove("visible"));
      if (bar) bar.style.width = "100%";
      lines.forEach((line, idx) => {
        timers.push(
          setTimeout(() => {
            line.classList.add("visible");
            if (idx === 1 && bar) bar.style.width = "16.2%";
          }, 180 + idx * 420)
        );
      });
    }

    $$(".console-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        const key = tab.getAttribute("data-ctab");
        $$(".console-tab").forEach((t) => {
          const active = t === tab;
          t.classList.toggle("active", active);
          t.setAttribute("aria-selected", String(active));
        });
        $$(".console-panel").forEach((panel) => {
          panel.classList.toggle("active", panel.id === `cpanel-${key}`);
        });
        if (key === "deploy") runDeploySequence();
      });
    });

    const replay = $("#replay-console");
    if (replay) {
      replay.addEventListener("click", () => {
        const deployTab = document.querySelector('.console-tab[data-ctab="deploy"]');
        if (deployTab) deployTab.click();
        else runDeploySequence();
      });
    }

    runDeploySequence();
  }

  // ---------- Interactive Cardiac ECG Waveform ----------
  function initEcgVisualizer() {
    const canvas = $("#ecg-canvas");
    const readout = $("#ecg-readout");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const MODES = {
      normal: { label: "72 bpm · Sinus rhythm · 1.04 GB container", speed: 1.4, color: "#4ade80" },
      af: { label: "Irregular rhythm · AF model · US/EU endpoints", speed: 1.75, color: "#facc15" },
      at: { label: "Elevated rate · AT model · SageMaker SDK v3", speed: 2.3, color: "#8ab0ff" },
      asystole: { label: "Flatline pause alert · Asystole monitor", speed: 1.2, color: "#f87171" },
    };

    let mode = "normal";
    let width = 0;
    let height = 0;
    let phase = 0;

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.max(1, Math.floor(width * dpr));
      canvas.height = Math.max(1, Math.floor(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function sampleEcg(t, m) {
      // Normalized wave value roughly in [-1, 1.35]
      if (m === "asystole") {
        const cycle = t % 4.0;
        if (cycle < 0.7) {
          const x = cycle / 0.7;
          return 0.9 * Math.exp(-Math.pow((x - 0.45) / 0.05, 2)) - 0.35 * Math.exp(-Math.pow((x - 0.38) / 0.03, 2));
        }
        return (Math.sin(t * 9) * 0.02);
      }
      if (m === "af") {
        const beat = Math.sin(t * 2.1) * 0.12 + t * 1.45;
        const x = ((beat % 1) + 1) % 1;
        const fib = 0.09 * Math.sin(t * 28) + 0.06 * Math.sin(t * 19 + 1.3);
        const qrs =
          1.15 * Math.exp(-Math.pow((x - 0.36) / 0.024, 2)) -
          0.34 * Math.exp(-Math.pow((x - 0.31) / 0.018, 2)) -
          0.26 * Math.exp(-Math.pow((x - 0.40) / 0.018, 2));
        const tWave = 0.24 * Math.exp(-Math.pow((x - 0.64) / 0.065, 2));
        return fib + qrs + tWave;
      }
      const rate = m === "at" ? 1.85 : 1.0;
      const x = ((t * rate) % 1 + 1) % 1;
      const pWave = 0.18 * Math.exp(-Math.pow((x - 0.18) / 0.038, 2));
      const qWave = -0.22 * Math.exp(-Math.pow((x - 0.31) / 0.016, 2));
      const rWave = 1.2 * Math.exp(-Math.pow((x - 0.35) / 0.02, 2));
      const sWave = -0.36 * Math.exp(-Math.pow((x - 0.39) / 0.019, 2));
      const tWave = 0.28 * Math.exp(-Math.pow((x - 0.62) / 0.06, 2));
      return pWave + qWave + rWave + sWave + tWave;
    }

    function draw() {
      ctx.clearRect(0, 0, width, height);

      // Subtle medical monitor grid
      ctx.strokeStyle = "rgba(130, 148, 176, 0.13)";
      ctx.lineWidth = 1;
      const step = 28;
      for (let x = 0; x < width; x += step) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, height);
        ctx.stroke();
      }
      for (let y = 0; y < height; y += step) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }

      const cfg = MODES[mode];
      const baseline = height * 0.58;
      const amp = Math.min(height * 0.34, 68);

      // Trace curve
      ctx.strokeStyle = cfg.color;
      ctx.lineWidth = 2.2;
      ctx.lineJoin = "round";
      ctx.beginPath();
      const samples = Math.max(120, Math.floor(width / 2));
      for (let i = 0; i <= samples; i += 1) {
        const px = (i / samples) * width;
        const t = phase + (i / samples) * 3.1;
        const py = baseline - sampleEcg(t, mode) * amp;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();

      // Subtle leading dot on right edge
      const lastT = phase + 3.1;
      const lastY = baseline - sampleEcg(lastT, mode) * amp;
      ctx.fillStyle = cfg.color;
      ctx.beginPath();
      ctx.arc(width - 4, lastY, 4, 0, Math.PI * 2);
      ctx.fill();

      if (!prefersReduced) {
        phase += 0.0085 * cfg.speed;
        window.requestAnimationFrame(draw);
      }
    }

    $$("#ecg-modes .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.getAttribute("data-ecg");
        $$("#ecg-modes .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        if (readout) readout.textContent = MODES[mode].label;
        if (prefersReduced) draw();
      });
    });

    window.addEventListener("resize", resize);
    resize();
    draw();
  }

  // ---------- Interactive CyberShield Thread Interaction Graph ----------
  function initThreadGraph() {
    const canvas = $("#thread-graph-canvas");
    const readout = $("#graph-readout");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    const rawNodes = [
      { id: "Root OP", kind: "author", nx: 0.5, ny: 0.48, score: "0.18", note: "Original thread post" },
      { id: "Reply #12", kind: "neutral", nx: 0.28, ny: 0.28, score: "0.11", note: "On-topic discussion reply" },
      { id: "Reply #18", kind: "flagged", nx: 0.72, ny: 0.26, score: "0.84", note: "Escalating context-aware abuse" },
      { id: "Reply #24", kind: "neutral", nx: 0.2, ny: 0.62, score: "0.14", note: "Clarifying question" },
      { id: "Reply #31", kind: "flagged", nx: 0.78, ny: 0.62, score: "0.79", note: "Targeted harassment in reply chain" },
      { id: "Reply #37", kind: "neutral", nx: 0.44, ny: 0.78, score: "0.09", note: "Supportive moderation note" },
      { id: "Reply #41", kind: "flagged", nx: 0.59, ny: 0.17, score: "0.73", note: "Quoted reply flagged by MLP" },
      { id: "Reply #46", kind: "neutral", nx: 0.34, ny: 0.54, score: "0.21", note: "Neutral demographic reference" },
      { id: "Reply #52", kind: "neutral", nx: 0.65, ny: 0.75, score: "0.19", note: "Thread wrap-up comment" },
    ];
    const edges = [
      [0, 1], [0, 2], [0, 3], [0, 4], [0, 5], [1, 6], [2, 6], [2, 4], [1, 7], [4, 8], [3, 7],
    ];

    let width = 0;
    let height = 0;
    let filterMode = "all";
    let selectedIdx = 2;
    let hoveredIdx = -1;

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.max(1, Math.floor(width * dpr));
      canvas.height = Math.max(1, Math.floor(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw();
    }

    function nodePos(n) {
      return { x: n.nx * width, y: n.ny * height };
    }

    function colorFor(kind) {
      if (kind === "author") return "#2748d8";
      if (kind === "flagged") return "#c2410c";
      return "#0f766e";
    }

    function draw() {
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      ctx.clearRect(0, 0, width, height);

      // Edges
      edges.forEach(([i, j]) => {
        const a = rawNodes[i];
        const b = rawNodes[j];
        const pa = nodePos(a);
        const pb = nodePos(b);
        const isFlaggedEdge = a.kind === "flagged" || b.kind === "flagged";
        if (filterMode === "flagged" && !isFlaggedEdge) {
          ctx.strokeStyle = dark ? "rgba(148,163,184,0.08)" : "rgba(100,116,139,0.1)";
          ctx.lineWidth = 1;
        } else {
          ctx.strokeStyle = isFlaggedEdge
            ? "rgba(194, 65, 12, 0.45)"
            : dark ? "rgba(148,163,184,0.28)" : "rgba(100,116,139,0.28)";
          ctx.lineWidth = isFlaggedEdge ? 1.8 : 1.2;
        }
        ctx.beginPath();
        ctx.moveTo(pa.x, pa.y);
        ctx.lineTo(pb.x, pb.y);
        ctx.stroke();
      });

      // Nodes
      rawNodes.forEach((n, idx) => {
        const p = nodePos(n);
        const dimmed = filterMode === "flagged" && n.kind === "neutral";
        const isSelected = idx === selectedIdx || idx === hoveredIdx;
        const r = n.kind === "author" ? 13 : 9.5;

        ctx.globalAlpha = dimmed ? 0.26 : 1;
        if (isSelected) {
          ctx.beginPath();
          ctx.arc(p.x, p.y, r + 6, 0, Math.PI * 2);
          ctx.fillStyle = n.kind === "flagged" ? "rgba(194,65,12,0.16)" : "rgba(39,72,216,0.15)";
          ctx.fill();
        }
        ctx.beginPath();
        ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
        ctx.fillStyle = colorFor(n.kind);
        ctx.fill();
        ctx.strokeStyle = dark ? "#161d27" : "#ffffff";
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.font = "500 11px -apple-system, BlinkMacSystemFont, sans-serif";
        ctx.fillStyle = dark ? "#dce6f5" : "#2d3748";
        ctx.textAlign = "center";
        ctx.fillText(n.id, p.x, p.y - r - 6);
        ctx.globalAlpha = 1;
      });
    }

    function pickNode(clientX, clientY) {
      const rect = canvas.getBoundingClientRect();
      const x = clientX - rect.left;
      const y = clientY - rect.top;
      return rawNodes.findIndex((n) => Math.hypot(n.nx * width - x, n.ny * height - y) <= 18);
    }

    function updateReadout(idx) {
      if (!readout || idx < 0) return;
      const n = rawNodes[idx];
      readout.textContent = `${n.id} · score ${n.score} · ${n.note}`;
    }

    canvas.style.cursor = "pointer";
    canvas.addEventListener("mousemove", (e) => {
      const idx = pickNode(e.clientX, e.clientY);
      if (idx !== hoveredIdx) {
        hoveredIdx = idx;
        if (idx >= 0) updateReadout(idx);
        draw();
      }
    });
    canvas.addEventListener("click", (e) => {
      const idx = pickNode(e.clientX, e.clientY);
      if (idx >= 0) {
        selectedIdx = idx;
        updateReadout(idx);
        draw();
      }
    });

    $$("#graph-modes .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        filterMode = btn.getAttribute("data-gmode");
        $$("#graph-modes .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        draw();
      });
    });

    window.addEventListener("resize", resize);
    resize();
    updateReadout(selectedIdx);
  }

  // ---------- Interactive Comparison Bar Chart ----------
  function renderInteractiveChart(key) {
    const titleEl = $("#chart-title");
    const subEl = $("#chart-sub");
    const body = $("#interactive-bar-chart");
    if (!body) return;

    const CHARTS = {
      cybershield: {
        title: "CyberShield Abuse Detection — Macro-F1",
        sub: "Preliminary comparison across 27,494 records and 1,395 conversation threads",
        rows: [
          { name: "Text-Embedding MLP", pct: 91, value: "0.455 F1", color: "#2748d8" },
          { name: "RoBERTa", pct: 89.2, value: "0.446 F1", color: "#0f766e" },
          { name: "GraphSAGE", pct: 86.2, value: "0.431 F1", color: "#64748b" },
        ],
      },
      docker: {
        title: "Medtronic SageMaker Container Footprint",
        sub: "Custom Docker optimization cut image size 84% and deployment time 20%",
        rows: [
          { name: "Baseline Image", pct: 100, value: "6.43 GB", color: "#94a3b8" },
          { name: "Custom Container", pct: 16.2, value: "1.04 GB", color: "#0f766e" },
          { name: "Deployment Speedup", pct: 80, value: "−20% time", color: "#2748d8" },
        ],
      },
      knn: {
        title: "KNN Text Classification Accuracy",
        sub: "Validation split of 6,942 records (from 49,582 total) at k = 23",
        rows: [
          { name: "Unigrams + Bigrams", pct: 79.27, value: "79.27%", color: "#2748d8" },
          { name: "Unigrams only", pct: 78.87, value: "78.87%", color: "#64748b" },
        ],
      },
    };

    let cfg = CHARTS[key];
    if (key === "coursework") {
      const counts = {};
      state.courses.forEach((c) => {
        counts[c.area] = (counts[c.area] || 0) + Number(c.credits || 0);
      });
      const entries = Object.entries(counts).sort((a, b) => b[1] - a[1]);
      const maxVal = entries.length ? Math.max(...entries.map((x) => x[1]), 1) : 1;
      cfg = {
        title: "Morgan State Coursework by Area (Live from SQLite)",
        sub: "Credit hours across completed, in-progress, and planned technical courses",
        rows: entries.map(([area, cr], idx) => ({
          name: area,
          pct: (cr / maxVal) * 100,
          value: `${cr} cr`,
          color: idx % 2 === 0 ? "#2748d8" : "#0f766e",
        })),
      };
    }

    titleEl.textContent = cfg.title;
    subEl.textContent = cfg.sub;
    body.innerHTML = cfg.rows
      .map(
        (r) => `
        <div class="svg-bar-item">
          <div class="svg-bar-name">${esc(r.name)}</div>
          <div class="svg-bar-track">
            <div class="svg-bar-fill" style="width:${r.pct}%; background:${r.color};"></div>
          </div>
          <div class="svg-bar-val">${esc(r.value)}</div>
        </div>`
      )
      .join("");
  }

  function initChartTabs() {
    $$("#chart-tabs .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-chart");
        $$("#chart-tabs .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        renderInteractiveChart(key);
      });
    });
    renderInteractiveChart("cybershield");
  }

  // ---------- Rendering ----------
  function renderProfile(profile, stats) {
    if (!profile) return;
    $("#nav-initials").textContent = profile.initials || "BG";
    $("#nav-name").textContent = profile.full_name;
    $("#hero-name").textContent = profile.full_name;
    $("#hero-headline").textContent = profile.headline;
    $("#hero-tagline").textContent = profile.tagline;
    $("#hero-availability").textContent = profile.availability;
    $("#hero-location").textContent = profile.location;
    $("#about-bio").textContent = profile.bio;
    $("#about-university").textContent = profile.university;
    $("#about-degree").textContent = `${profile.degree} · ${profile.graduation}`;
    $("#about-gpa-line").textContent =
      `GPA ${profile.gpa} / 4.0 · ${profile.credits_earned} credits earned · Dean's List (Fall 2024, Fall 2025, Spring 2026)`;
    $("#stat-gpa").textContent = profile.gpa;
    $("#stat-projects").textContent = String(stats?.projects ?? 0);

    const mailHref = `mailto:${profile.email}`;
    $("#social-email").href = mailHref;
    $("#social-email").lastChild.textContent = ` ${profile.email}`;
    $("#contact-email-card").href = mailHref;
    $("#contact-email-text").textContent = profile.email;

    $("#social-github").href = profile.github_url;
    $("#contact-github-card").href = profile.github_url;
    $("#social-linkedin").href = profile.linkedin_url;
    $("#contact-linkedin-card").href = profile.linkedin_url;
    $("#contact-location-text").textContent = profile.location;
  }

  function renderSkills(skills, lens) {
    const grid = $("#skills-grid");
    grid.innerHTML = skills
      .map(
        (group) => `
        <div class="skill-group">
          <div class="skill-group-title">${esc(group.group)}</div>
          <div class="chip-list">
            ${group.items
              .map((item) => {
                const match = lens === "all" || item.category === "all" || item.category === lens;
                const cls = lens === "all" ? "chip" : match ? "chip highlighted" : "chip dimmed";
                return `<span class="${cls}">${esc(item.name)}</span>`;
              })
              .join("")}
          </div>
        </div>`
      )
      .join("");
  }

  function renderExperiences(experiences) {
    const container = $("#experience-list");
    if (!experiences.length) {
      container.innerHTML = '<div class="empty-state">No experience items match this lens.</div>';
      return;
    }
    container.innerHTML = experiences
      .map(
        (exp) => `
        <article class="exp-card">
          <div class="exp-top">
            <div>
              <div class="exp-org">${esc(exp.organization)}</div>
              <div class="exp-role">${esc(exp.role)}</div>
              ${exp.subtitle ? `<div class="exp-subtitle">${esc(exp.subtitle)}</div>` : ""}
            </div>
            <div class="exp-meta">
              <div>${esc(exp.date_range)}</div>
              <div>${esc(exp.location)}</div>
            </div>
          </div>
          ${
            exp.metrics && exp.metrics.length
              ? `<div class="exp-metrics">
                  ${exp.metrics
                    .map((m) => `<span class="metric-badge">${esc(m.label)}: <strong>${esc(m.value)}</strong></span>`)
                    .join("")}
                </div>`
              : ""
          }
          <ul class="exp-list">
            ${exp.highlights.map((h) => `<li>${esc(h)}</li>`).join("")}
          </ul>
        </article>`
      )
      .join("");
  }

  function renderProjects(projects) {
    const grid = $("#projects-grid");
    state.projects = projects;
    if (!projects.length) {
      grid.innerHTML = '<div class="empty-state">No projects found matching your filter. Try clearing the search box.</div>';
      return;
    }
    grid.innerHTML = projects
      .map(
        (p) => `
        <article class="project-card" tabindex="0" role="button" data-project-id="${p.id}" aria-label="View details for ${esc(p.title)}">
          <div class="project-top">
            <span class="cat-badge cat-${esc(p.category)}">${esc(CATEGORY_LABELS[p.category] || p.category)}</span>
            ${p.award_badge ? `<span class="award-pill">${esc(p.award_badge)}</span>` : ""}
          </div>
          <h3 class="project-title">${esc(p.title)}</h3>
          <div class="project-subtitle">${esc(p.subtitle)}</div>
          <p class="project-summary">${esc(p.summary)}</p>
          <div class="chip-list">
            ${p.tech_stack
              .slice(0, 5)
              .map((t) => `<span class="chip">${esc(t)}</span>`)
              .join("")}
          </div>
          <div class="project-footer">
            <span class="project-impact">${esc(p.impact_metric || "Case study")}</span>
            <span class="project-more">View details →</span>
          </div>
        </article>`
      )
      .join("");

    $$(".project-card").forEach((card) => {
      const open = () => {
        const id = Number(card.getAttribute("data-project-id"));
        const proj = state.projects.find((x) => x.id === id);
        if (proj) openProjectModal(proj);
      };
      card.addEventListener("click", open);
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
  }

  function renderPublications(pubs) {
    $("#publications-list").innerHTML = pubs
      .map(
        (pub) => `
        <article class="pub-card">
          <div class="pub-meta">
            <span>${esc(pub.kind)}</span>
            <span>${esc(pub.year)}</span>
          </div>
          <h4 class="pub-title">${esc(pub.title)}</h4>
          <p class="pub-note">${esc(pub.venue_or_note)}</p>
          <div class="chip-list">
            ${pub.tags.map((t) => `<span class="chip">${esc(t)}</span>`).join("")}
          </div>
        </article>`
      )
      .join("");
  }

  function renderHonors(honors) {
    $("#honors-list").innerHTML = honors
      .map(
        (h) => `
        <article class="honor-card">
          <div class="honor-top">
            <div class="honor-title">${esc(h.title)}</div>
            <div class="honor-year">${esc(h.year)}</div>
          </div>
          <div class="honor-issuer">${esc(h.issuer)} · ${esc(h.kind === "award" ? "Award / Honor" : "Certification")}</div>
          <p class="honor-desc">${esc(h.description)}</p>
        </article>`
      )
      .join("");
  }

  function renderCourses() {
    const filtered = state.courses.filter((c) => c.status === state.courseTab);
    const grid = $("#courses-grid");
    if (!filtered.length) {
      grid.innerHTML = '<div class="empty-state">No courses listed for this term.</div>';
      return;
    }
    grid.innerHTML = filtered
      .map(
        (c) => `
        <div class="course-card">
          <div class="course-top">
            <span class="course-code">${esc(c.code)}</span>
            <span class="course-area">${esc(c.area)}</span>
          </div>
          <div class="course-title">${esc(c.title)}</div>
          <div class="course-meta">${esc(c.term)} · ${c.credits} cr</div>
        </div>`
      )
      .join("");
  }

  // ---------- Modal ----------
  function openProjectModal(project) {
    $("#modal-badges").innerHTML = `
      <span class="cat-badge cat-${esc(project.category)}">${esc(CATEGORY_LABELS[project.category] || project.category)}</span>
      ${project.award_badge ? `<span class="award-pill">${esc(project.award_badge)}</span>` : ""}
      ${project.impact_metric ? `<span class="metric-badge">${esc(project.impact_metric)}</span>` : ""}
    `;
    $("#modal-title").textContent = project.title;
    $("#modal-subtitle").textContent = project.subtitle || "";
    $("#modal-summary").textContent = project.summary;
    $("#modal-highlights").innerHTML = (project.highlights || [])
      .map((h) => `<li>${esc(h)}</li>`)
      .join("");
    $("#modal-tech").innerHTML = (project.tech_stack || [])
      .map((t) => `<span class="chip highlighted">${esc(t)}</span>`)
      .join("");

    const links = [];
    if (project.repo_url) {
      links.push(
        `<a class="btn btn-secondary btn-sm" href="${esc(project.repo_url)}" target="_blank" rel="noopener noreferrer">View GitHub ↗</a>`
      );
    }
    if (project.demo_url) {
      links.push(
        `<a class="btn btn-primary btn-sm" href="${esc(project.demo_url)}" target="_blank" rel="noopener noreferrer">Live Demo ↗</a>`
      );
    }
    $("#modal-links").innerHTML = links.join("");

    $("#project-modal").classList.add("open");
    document.body.style.overflow = "hidden";
    $("#modal-close").focus();
  }

  function closeProjectModal() {
    $("#project-modal").classList.remove("open");
    document.body.style.overflow = "";
  }

  // ---------- API calls (with automatic static JSON fallback for GitHub Pages) ----------
  async function loadPortfolio() {
    try {
      const endpoint = IS_STATIC ? "./data/portfolio.json" : "/api/portfolio";
      const res = await fetch(endpoint);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      state.skills = data.skills || [];
      state.courses = data.courses || [];
      state.allExperiences = data.experiences || [];
      state.allProjects = data.projects || [];
      renderProfile(data.profile, data.stats);
      renderSkills(state.skills, state.lens);
      renderExperiences(state.allExperiences);
      renderProjects(state.allProjects);
      renderPublications(data.publications || []);
      renderHonors(data.honors || []);
      renderCourses();
      if (data.has_photo && data.photo_url) {
        const img = $("#hero-avatar");
        if (img) img.src = data.photo_url;
      }
      updateApiStatus(data.stats, true);
    } catch (err) {
      console.error("Failed to load portfolio:", err);
      updateApiStatus(null, false);
    }
  }

  async function fetchFilteredProjects() {
    if (IS_STATIC) {
      const q = state.projectQuery.trim().toLowerCase();
      const filtered = state.allProjects.filter((p) => {
        const catOk = state.projectFilter === "all" || p.category === state.projectFilter;
        const qOk =
          !q ||
          p.title.toLowerCase().includes(q) ||
          (p.subtitle || "").toLowerCase().includes(q) ||
          p.summary.toLowerCase().includes(q) ||
          (p.tech_stack || []).join(" ").toLowerCase().includes(q);
        return catOk && qOk;
      });
      renderProjects(filtered);
      return;
    }
    const params = new URLSearchParams();
    if (state.projectFilter && state.projectFilter !== "all") {
      params.set("category", state.projectFilter);
    }
    if (state.projectQuery.trim()) {
      params.set("q", state.projectQuery.trim());
    }
    const res = await fetch(`/api/projects?${params.toString()}`);
    if (!res.ok) return;
    const data = await res.json();
    renderProjects(data.projects || []);
  }

  async function fetchFilteredExperience(category) {
    if (IS_STATIC) {
      const filtered =
        category === "all"
          ? state.allExperiences
          : state.allExperiences.filter((e) => e.category === category || e.category === "all");
      renderExperiences(filtered);
      return;
    }
    const params = new URLSearchParams({ category });
    const res = await fetch(`/api/experience?${params.toString()}`);
    if (!res.ok) return;
    const data = await res.json();
    renderExperiences(data.experiences || []);
  }

  function updateApiStatus(stats, online) {
    const dot = $("#api-dot");
    const txt = $("#api-status-text");
    if (IS_STATIC) {
      dot.classList.remove("offline");
      txt.textContent = `Hosted on GitHub Pages · ${stats?.projects ?? state.allProjects.length} projects`;
      return;
    }
    if (online && stats) {
      dot.classList.remove("offline");
      txt.textContent = `API Online · SQLite · ${stats.projects} projects · ${stats.page_views} views`;
    } else {
      dot.classList.add("offline");
      txt.textContent = "API Offline";
    }
  }

  async function recordPageView() {
    if (IS_STATIC) return;
    try {
      const res = await fetch("/api/views", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: window.location.pathname || "/" }),
      });
      if (res.ok) {
        const health = await fetch("/api/health").then((r) => r.json());
        updateApiStatus(health.stats, true);
      }
    } catch (_) {
      /* non-fatal */
    }
  }

  // ---------- Contact Form ----------
  function clearFormErrors() {
    $$("[data-error-for]").forEach((el) => {
      el.textContent = "";
    });
    const alert = $("#contact-alert");
    alert.className = "form-alert";
    alert.textContent = "";
  }

  function initContactForm() {
    const form = $("#contact-form");
    const submitBtn = $("#contact-submit");
    const alert = $("#contact-alert");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      clearFormErrors();

      const payload = {
        name: $("#c-name").value.trim(),
        email: $("#c-email").value.trim(),
        inquiry_type: $("#c-type").value,
        subject: $("#c-subject").value.trim(),
        message: $("#c-message").value.trim(),
      };

      submitBtn.disabled = true;
      submitBtn.textContent = "Sending…";

      try {
        if (IS_STATIC && FORMSPREE_URL) {
          const res = await fetch(FORMSPREE_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json", Accept: "application/json" },
            body: JSON.stringify(payload),
          });
          if (!res.ok) {
            alert.className = "form-alert error";
            alert.textContent = "Could not send message via Formspree. Please email binisagiri0@gmail.com directly.";
            return;
          }
          alert.className = "form-alert success";
          alert.textContent = "Thanks for reaching out! Your message has been sent.";
          form.reset();
          return;
        }
        if (IS_STATIC && !FORMSPREE_URL) {
          const body = encodeURIComponent(
            `From: ${payload.name} (${payload.email})\nType: ${payload.inquiry_type}\n\n${payload.message}`
          );
          const subj = encodeURIComponent(`[Portfolio] ${payload.subject}`);
          const targetEmail = ($("#contact-email-text")?.textContent || "binisagiri0@gmail.com").trim();
          window.location.href = `mailto:${targetEmail}?subject=${subj}&body=${body}`;
          alert.className = "form-alert success";
          alert.textContent = `Opening your email client to send to ${targetEmail}.`;
          return;
        }
        const res = await fetch("/api/contact", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          if (Array.isArray(data.details)) {
            data.details.forEach((d) => {
              const slot = document.querySelector(`[data-error-for="${d.field}"]`);
              if (slot) slot.textContent = d.message;
            });
          }
          alert.className = "form-alert error";
          alert.textContent = data.error || "Unable to send message. Please check your input.";
          return;
        }
        alert.className = "form-alert success";
        alert.textContent = `${data.message} Reference ID: ${data.reference_code}`;
        form.reset();
      } catch (err) {
        alert.className = "form-alert error";
        alert.textContent = "Network error while sending message. Please try again.";
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Send Message";
      }
    });
  }

  // ---------- Event Wiring ----------
  function initInteractions() {
    // Role lens buttons
    $$("#lens-buttons .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const lens = btn.getAttribute("data-lens");
        state.lens = lens;
        state.projectFilter = lens;
        $$("#lens-buttons .pill-btn").forEach((b) => {
          const active = b === btn;
          b.classList.toggle("active", active);
          b.setAttribute("aria-selected", String(active));
        });
        $$("#project-filter-buttons .pill-btn").forEach((b) => {
          b.classList.toggle("active", b.getAttribute("data-filter") === lens);
        });
        renderSkills(state.skills, lens);
        fetchFilteredExperience(lens);
        fetchFilteredProjects();
      });
    });

    // Project filter pills
    $$("#project-filter-buttons .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.projectFilter = btn.getAttribute("data-filter");
        $$("#project-filter-buttons .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        fetchFilteredProjects();
      });
    });

    // Search input (debounced)
    let searchTimer = null;
    $("#project-search").addEventListener("input", (e) => {
      state.projectQuery = e.target.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(fetchFilteredProjects, 180);
    });

    // Course tabs
    $$("#course-tabs .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.courseTab = btn.getAttribute("data-status");
        $$("#course-tabs .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        renderCourses();
      });
    });

    // Modal controls
    $("#modal-close").addEventListener("click", closeProjectModal);
    $("#project-modal").addEventListener("click", (e) => {
      if (e.target.id === "project-modal") closeProjectModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && $("#project-modal").classList.contains("open")) {
        closeProjectModal();
      }
    });
  }

  initTheme();
  initAvatar();
  initNeuralCanvas();
  initConsole();
  initEcgVisualizer();
  initThreadGraph();
  initChartTabs();
  initInteractions();
  initContactForm();
  loadPortfolio().then(recordPageView);
})();
