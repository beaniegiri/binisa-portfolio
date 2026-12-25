(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  const CATEGORY_LABELS = {
    mlops: "MLOps & Cloud",
    "ml-research": "ML & Research",
    software: "Software Eng.",
  };

  let state = {
    projects: [],
    inboxFilter: "all",
  };

  function esc(v) {
    return String(v ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  let toastTimer = null;
  function toast(message, isError = false) {
    const el = $("#toast");
    el.textContent = message;
    el.className = isError ? "toast error show" : "toast show";
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
  }

  function applyTheme() {
    try {
      const saved = localStorage.getItem("bg_theme_v3") || "light";
      document.documentElement.setAttribute("data-theme", saved);
    } catch (_) {
      /* ignore */
    }
  }

  async function checkAuth() {
    const res = await fetch("/api/auth/me");
    const data = await res.json();
    if (data.authenticated) {
      $("#login-section").style.display = "none";
      $("#dashboard-section").style.display = "block";
      $("#logout-btn").style.display = "inline-flex";
      $("#admin-user-label").textContent = data.username || "admin";
      await refreshAll();
    } else {
      $("#login-section").style.display = "grid";
      $("#dashboard-section").style.display = "none";
      $("#logout-btn").style.display = "none";
    }
  }

  async function refreshAll() {
    await Promise.all([loadOverview(), loadProjects(), loadInbox(), loadProfileForm()]);
  }

  async function loadOverview() {
    const res = await fetch("/api/admin/stats");
    if (!res.ok) return;
    const data = await res.json();
    const s = data.stats;
    $("#kpi-projects").textContent = s.projects;
    $("#kpi-featured").textContent = s.featured_projects;
    $("#kpi-unread").textContent = s.messages_unread;
    $("#kpi-messages").textContent = s.messages_total;
    $("#kpi-views").textContent = s.page_views;
    $("#kpi-pubs").textContent = s.publications;
    $("#unread-badge").textContent = s.messages_unread > 0 ? `(${s.messages_unread})` : "";

    const list = $("#recent-messages-list");
    const recent = data.recent_messages || [];
    if (!recent.length) {
      list.innerHTML = '<div class="empty-state">No messages yet.</div>';
      return;
    }
    list.innerHTML = recent
      .map(
        (m) => `
        <div class="msg-card ${m.status === "unread" ? "unread" : ""}">
          <div class="msg-header">
            <div>
              <strong>${esc(m.subject)}</strong>
              <div style="font-size: 0.8rem; color: var(--text-muted);">${esc(m.name)} (${esc(m.email)}) · ${esc(m.inquiry_type)}</div>
            </div>
            <span class="cat-badge ${m.status === "unread" ? "cat-mlops" : "cat-ml-research"}">${esc(m.status)}</span>
          </div>
          <p class="msg-body" style="margin-bottom: 0;">${esc(m.message)}</p>
        </div>`
      )
      .join("");
  }

  async function loadProjects() {
    const res = await fetch("/api/projects");
    if (!res.ok) return;
    const data = await res.json();
    state.projects = data.projects || [];
    const body = $("#projects-table-body");
    body.innerHTML = state.projects
      .map(
        (p) => `
        <tr>
          <td>
            <strong>${esc(p.title)}</strong>
            <div style="font-size: 0.78rem; color: var(--text-muted);">${esc(p.subtitle)}</div>
          </td>
          <td><span class="cat-badge cat-${esc(p.category)}">${esc(CATEGORY_LABELS[p.category] || p.category)}</span></td>
          <td style="font-family: var(--font-mono); font-size: 0.78rem; color: var(--accent);">${esc(p.impact_metric || "—")}</td>
          <td>
            <button class="pill-btn ${p.featured ? "active" : ""}" type="button" data-toggle-featured="${p.id}">
              ${p.featured ? "Featured" : "Standard"}
            </button>
          </td>
          <td>
            <div style="display: flex; gap: 6px; flex-wrap: wrap;">
              <button class="btn btn-secondary btn-sm" type="button" data-edit-project="${p.id}">Edit</button>
              <button class="btn btn-danger btn-sm" type="button" data-delete-project="${p.id}">Delete</button>
            </div>
          </td>
        </tr>`
      )
      .join("");

    $$("[data-toggle-featured]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = Number(btn.getAttribute("data-toggle-featured"));
        const proj = state.projects.find((x) => x.id === id);
        if (!proj) return;
        const r = await fetch(`/api/projects/${id}`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ featured: !proj.featured }),
        });
        if (r.ok) {
          toast("Updated featured status.");
          await Promise.all([loadProjects(), loadOverview()]);
        }
      });
    });

    $$("[data-edit-project]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = Number(btn.getAttribute("data-edit-project"));
        const proj = state.projects.find((x) => x.id === id);
        if (proj) openEditor(proj);
      });
    });

    $$("[data-delete-project]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = Number(btn.getAttribute("data-delete-project"));
        const proj = state.projects.find((x) => x.id === id);
        if (!proj || !window.confirm(`Delete "${proj.title}" from the database?`)) return;
        const r = await fetch(`/api/projects/${id}`, { method: "DELETE" });
        if (r.ok) {
          toast("Project deleted.");
          await Promise.all([loadProjects(), loadOverview()]);
        }
      });
    });
  }

  async function loadInbox() {
    const res = await fetch(`/api/messages?status=${encodeURIComponent(state.inboxFilter)}`);
    if (!res.ok) return;
    const data = await res.json();
    const msgs = data.messages || [];
    const container = $("#inbox-list");
    if (!msgs.length) {
      container.innerHTML = '<div class="empty-state">No messages in this view.</div>';
      return;
    }
    container.innerHTML = msgs
      .map(
        (m) => `
        <article class="msg-card ${m.status === "unread" ? "unread" : ""}">
          <div class="msg-header">
            <div>
              <strong style="font-size: 1.02rem;">${esc(m.subject)}</strong>
              <div style="font-size: 0.82rem; color: var(--text-muted); margin-top: 2px;">
                ${esc(m.name)} · <a href="mailto:${esc(m.email)}" style="color: var(--accent);">${esc(m.email)}</a> · ${esc(m.inquiry_type)}
              </div>
              <div style="font-family: var(--font-mono); font-size: 0.72rem; color: var(--text-muted); margin-top: 2px;">
                ${esc(m.reference_code)} · ${esc(m.created_at)}
              </div>
            </div>
            <span class="cat-badge ${m.status === "unread" ? "cat-mlops" : m.status === "archived" ? "cat-software" : "cat-ml-research"}">${esc(m.status)}</span>
          </div>
          <p class="msg-body">${esc(m.message)}</p>
          <div class="msg-actions">
            ${
              m.status !== "read"
                ? `<button class="btn btn-secondary btn-sm" type="button" data-msg-status="read" data-msg-id="${m.id}">Mark Read</button>`
                : `<button class="btn btn-secondary btn-sm" type="button" data-msg-status="unread" data-msg-id="${m.id}">Mark Unread</button>`
            }
            ${
              m.status !== "archived"
                ? `<button class="btn btn-secondary btn-sm" type="button" data-msg-status="archived" data-msg-id="${m.id}">Archive</button>`
                : ""
            }
            <button class="btn btn-danger btn-sm" type="button" data-msg-delete="${m.id}">Delete</button>
          </div>
        </article>`
      )
      .join("");

    $$("[data-msg-status]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = Number(btn.getAttribute("data-msg-id"));
        const status = btn.getAttribute("data-msg-status");
        const r = await fetch(`/api/messages/${id}`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status }),
        });
        if (r.ok) {
          toast(`Message marked ${status}.`);
          await Promise.all([loadInbox(), loadOverview()]);
        }
      });
    });

    $$("[data-msg-delete]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = Number(btn.getAttribute("data-msg-delete"));
        if (!window.confirm("Delete this message permanently?")) return;
        const r = await fetch(`/api/messages/${id}`, { method: "DELETE" });
        if (r.ok) {
          toast("Message deleted.");
          await Promise.all([loadInbox(), loadOverview()]);
        }
      });
    });
  }

  async function loadProfileForm() {
    const res = await fetch("/api/profile");
    if (!res.ok) return;
    const { profile } = await res.json();
    if (!profile) return;
    $("#p-name").value = profile.full_name || "";
    $("#p-location").value = profile.location || "";
    $("#p-headline").value = profile.headline || "";
    $("#p-availability").value = profile.availability || "";
    $("#p-tagline").value = profile.tagline || "";
    $("#p-bio").value = profile.bio || "";
    $("#p-email").value = profile.email || "";
    $("#p-github").value = profile.github_url || "";
    $("#p-linkedin").value = profile.linkedin_url || "";
  }

  function openEditor(project = null) {
    $("#editor-title").textContent = project ? `Edit: ${project.title}` : "New Project";
    $("#ep-id").value = project ? String(project.id) : "";
    $("#ep-title").value = project?.title || "";
    $("#ep-category").value = project?.category || "mlops";
    $("#ep-subtitle").value = project?.subtitle || "";
    $("#ep-summary").value = project?.summary || "";
    $("#ep-highlights").value = (project?.highlights || []).join("\n");
    $("#ep-tech").value = (project?.tech_stack || []).join(", ");
    $("#ep-impact").value = project?.impact_metric || "";
    $("#ep-award").value = project?.award_badge || "";
    $("#ep-repo").value = project?.repo_url || "";
    $("#ep-demo").value = project?.demo_url || "";
    $("#ep-order").value = project?.sort_order ?? 10;
    $("#ep-featured").checked = Boolean(project?.featured);
    $("#project-editor-modal").classList.add("open");
  }

  function closeEditor() {
    $("#project-editor-modal").classList.remove("open");
  }

  function initEvents() {
    // Login
    $("#login-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errBox = $("#login-error");
      errBox.className = "form-alert";
      errBox.style.display = "none";
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: $("#login-user").value.trim(),
          password: $("#login-pass").value,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        errBox.textContent = data.error || "Sign in failed.";
        errBox.className = "form-alert error";
        errBox.style.display = "block";
        return;
      }
      toast("Signed in.");
      await checkAuth();
    });

    // Logout
    $("#logout-btn").addEventListener("click", async () => {
      await fetch("/api/auth/logout", { method: "POST" });
      $("#login-pass").value = "";
      toast("Signed out.");
      await checkAuth();
    });

    // Tabs
    $$(".admin-tabs .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tab = btn.getAttribute("data-tab");
        $$(".admin-tabs .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        $$(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tab}`));
      });
    });

    // Inbox filter
    $$("#inbox-filter-buttons .pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.inboxFilter = btn.getAttribute("data-status");
        $$("#inbox-filter-buttons .pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
        loadInbox();
      });
    });

    // New/edit project modal
    $("#new-project-btn").addEventListener("click", () => openEditor(null));
    $("#editor-close").addEventListener("click", closeEditor);
    $("#editor-cancel").addEventListener("click", closeEditor);
    $("#project-editor-modal").addEventListener("click", (e) => {
      if (e.target.id === "project-editor-modal") closeEditor();
    });

    $("#project-editor-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = $("#ep-id").value;
      const payload = {
        title: $("#ep-title").value.trim(),
        category: $("#ep-category").value,
        subtitle: $("#ep-subtitle").value.trim(),
        summary: $("#ep-summary").value.trim(),
        highlights: $("#ep-highlights").value
          .split("\n")
          .map((s) => s.trim())
          .filter(Boolean),
        tech_stack: $("#ep-tech").value
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        impact_metric: $("#ep-impact").value.trim(),
        award_badge: $("#ep-award").value.trim(),
        repo_url: $("#ep-repo").value.trim(),
        demo_url: $("#ep-demo").value.trim(),
        sort_order: Number($("#ep-order").value || 10),
        featured: $("#ep-featured").checked,
      };
      const url = id ? `/api/projects/${id}` : "/api/projects";
      const method = id ? "PATCH" : "POST";
      const res = await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        toast(data.error || "Failed to save project.", true);
        return;
      }
      closeEditor();
      toast(id ? "Project updated." : "Project created.");
      await Promise.all([loadProjects(), loadOverview()]);
    });

    // Profile save
    $("#profile-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        full_name: $("#p-name").value.trim(),
        location: $("#p-location").value.trim(),
        headline: $("#p-headline").value.trim(),
        availability: $("#p-availability").value.trim(),
        tagline: $("#p-tagline").value.trim(),
        bio: $("#p-bio").value.trim(),
        email: $("#p-email").value.trim(),
        github_url: $("#p-github").value.trim(),
        linkedin_url: $("#p-linkedin").value.trim(),
      };
      const res = await fetch("/api/profile", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        toast("Failed to update profile.", true);
        return;
      }
      toast("Profile saved to SQLite.");
    });
  }

  applyTheme();
  initEvents();
  checkAuth();
})();
