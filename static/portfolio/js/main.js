/* Dynamic portfolio — interactions (no dependencies). */
(() => {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = matchMedia("(pointer: fine)").matches;
  const root = document.documentElement;

  /* ---------- theme toggle (remembered per visitor) ---------- */
  $$("[data-theme-toggle]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("pf-theme", next); } catch (e) { /* private mode */ }
    })
  );

  /* ---------- nav: scrolled state, mobile menu, active link, progress ---------- */
  const nav = $("[data-nav]");
  const menu = $("[data-menu]");
  const burger = $("[data-menu-toggle]");
  const toTop = $(".to-top");
  const hireFab = $(".hire-fab");
  burger?.addEventListener("click", () => {
    const open = menu.classList.toggle("is-open");
    burger.setAttribute("aria-expanded", String(open));
  });
  $$("a, button", menu || document.createElement("div")).forEach((a) => a.addEventListener("click", () => {
    menu.classList.remove("is-open");
    burger?.setAttribute("aria-expanded", "false");
  }));

  const onScroll = () => {
    const y = scrollY;
    nav?.classList.toggle("is-scrolled", y > 20);
    toTop?.classList.toggle("is-shown", y > 600);
    if (hireFab) {
      const hireBox = $("#hire")?.getBoundingClientRect();
      const nearHire = hireBox && hireBox.top < innerHeight && hireBox.bottom > 0;
      hireFab.classList.toggle("is-shown", y > innerHeight * 0.8 && !nearHire);
    }
    const max = document.body.scrollHeight - innerHeight;
    root.style.setProperty("--progress", max > 0 ? (y / max).toFixed(4) : 0);
  };
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  toTop?.addEventListener("click", () => scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" }));

  const links = $$(".nav__links a[href^='#']");
  const sections = links.map((a) => $(a.getAttribute("href"))).filter(Boolean);
  if (sections.length) {
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) links.forEach((a) => a.classList.toggle("is-active", a.getAttribute("href") === "#" + e.target.id));
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    sections.forEach((s) => spy.observe(s));
  }

  /* ---------- reveal on scroll + counters ---------- */
  const countUp = (el) => {
    const target = Number(el.dataset.count) || 0;
    if (reduceMotion) { el.textContent = target; return; }
    const start = performance.now(), dur = 1600;
    const step = (t) => {
      const k = Math.min(1, (t - start) / dur);
      el.textContent = Math.round(target * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  const revealer = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add("is-visible");
      $$("[data-count]", e.target).forEach(countUp);
      revealer.unobserve(e.target);
    });
  }, { threshold: 0.12 });
  $$(".reveal").forEach((el, i) => {
    el.style.transitionDelay = `${Math.min((i % 6) * 70, 350)}ms`;
    revealer.observe(el);
  });

  /* ---------- typing effect ---------- */
  const typed = $(".typed");
  if (typed && !reduceMotion) {
    const roles = (typed.dataset.roles || "").split("|").filter(Boolean);
    if (roles.length > 1) {
      let r = 0, i = roles[0].length, deleting = true;
      const tick = () => {
        const word = roles[r];
        i += deleting ? -1 : 1;
        typed.textContent = word.slice(0, i);
        let delay = deleting ? 45 : 85;
        if (!deleting && i === word.length) { deleting = true; delay = 1800; }
        else if (deleting && i === 0) { deleting = false; r = (r + 1) % roles.length; delay = 350; }
        setTimeout(tick, delay);
      };
      setTimeout(tick, 2000);
    }
  }

  /* ---------- cursor glow, magnetic buttons, 3D tilt, spotlight ---------- */
  if (finePointer && !reduceMotion) {
    addEventListener("pointermove", (e) => {
      root.style.setProperty("--mx", e.clientX + "px");
      root.style.setProperty("--my", e.clientY + "px");
    }, { passive: true });

    $$(".magnetic").forEach((el) => {
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        el.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.18}px, ${(e.clientY - r.top - r.height / 2) * 0.25}px)`;
      });
      el.addEventListener("pointerleave", () => { el.style.transform = ""; });
    });

    $$("[data-tilt]").forEach((el) => {
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        const px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
        el.style.transform = `perspective(900px) rotateX(${(0.5 - py) * 6}deg) rotateY(${(px - 0.5) * 8}deg) translateY(-4px)`;
        el.style.setProperty("--x", px * 100 + "%");
        el.style.setProperty("--y", py * 100 + "%");
      });
      el.addEventListener("pointerleave", () => { el.style.transform = ""; });
    });
  }

  /* ---------- project filters ---------- */
  $$(".filter").forEach((btn) =>
    btn.addEventListener("click", () => {
      $$(".filter").forEach((b) => b.classList.toggle("is-active", b === btn));
      const f = btn.dataset.filter;
      $$(".project").forEach((card) => {
        const show = f === "*" || card.dataset.category === f;
        card.classList.toggle("is-hidden", !show);
        if (show) card.classList.add("is-visible");
      });
    })
  );

  /* ---------- project modals (native <dialog>) ---------- */
  $$("[data-modal-open]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const dlg = document.getElementById(btn.dataset.modalOpen);
      if (!dlg) return;
      const done = $(".hire-done", dlg);
      if (done && !done.hidden) { done.hidden = true; $("form", dlg).hidden = false; }
      dlg.showModal();
    })
  );
  $$("dialog.modal").forEach((dlg) => {
    dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });
    $$("[data-modal-close]", dlg).forEach((b) => b.addEventListener("click", () => dlg.close()));
  });

  /* ---------- testimonial slider ---------- */
  const slider = $("[data-slider]");
  if (slider) {
    const track = $(".slider__track", slider);
    const dots = $$(".slider__dots button", slider);
    let idx = 0, timer;
    const go = (n) => {
      idx = (n + dots.length) % dots.length;
      track.style.transform = `translateX(-${idx * 100}%)`;
      dots.forEach((d, i) => d.classList.toggle("is-active", i === idx));
    };
    const auto = () => { clearInterval(timer); if (!reduceMotion && dots.length > 1) timer = setInterval(() => go(idx + 1), 6000); };
    dots.forEach((d, i) => d.addEventListener("click", () => { go(i); auto(); }));
    if (dots.length) { go(0); auto(); }
    let sx = null;
    slider.addEventListener("pointerdown", (e) => { sx = e.clientX; });
    slider.addEventListener("pointerup", (e) => {
      if (sx === null || dots.length < 2) return;
      const dx = e.clientX - sx; sx = null;
      if (Math.abs(dx) > 40) { go(idx + (dx < 0 ? 1 : -1)); auto(); }
    });
  }

  /* ---------- contact form (AJAX) ---------- */
  const toast = $(".toast");
  const showToast = (msg, error = false) => {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.toggle("is-error", error);
    toast.classList.add("is-shown");
    clearTimeout(showToast.t);
    showToast.t = setTimeout(() => toast.classList.remove("is-shown"), 4200);
  };
  $$("[data-contact]").forEach((form) => form.addEventListener("submit", async (e) => {
    e.preventDefault();
    $$(".field, .choice", form).forEach((f) => f.classList.remove("has-error"));
    $$("[data-error]", form).forEach((s) => (s.textContent = ""));
    const btn = $("button[type=submit]", form);
    btn.disabled = true;
    try {
      const res = await fetch(form.action, {
        method: "POST", body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" }, credentials: "same-origin",
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        form.reset();
        const done = form.hasAttribute("data-hire") && $(".hire-done", form.parentElement);
        if (done) {
          $("[data-done-text]", done).textContent = data.message || "";
          form.hidden = true;
          done.hidden = false;
        } else {
          showToast(data.message || "Message sent!");
        }
      } else {
        Object.entries(data.errors || {}).forEach(([field, errs]) => {
          const slot = $(`[data-error="${field}"]`, form);
          if (slot) { slot.textContent = errs.join(" "); slot.parentElement.classList.add("has-error"); }
        });
        if (!form.hasAttribute("data-hire")) showToast("Please check the highlighted fields.", true);
        $(".has-error input, .has-error textarea", form)?.focus();
      }
    } catch (err) {
      showToast("Network error — please try again.", true);
    } finally {
      btn.disabled = false;
    }
  }));

  /* ---------- animated particle network background ---------- */
  const canvas = $("#bg-canvas");
  if (canvas && !reduceMotion) {
    const ctx = canvas.getContext("2d");
    const css = getComputedStyle(root);
    const rgb = (css.getPropertyValue("--primary-rgb").trim() || "124 92 255").split(/\s+/).join(",");
    let w, h, pts = [];
    const resize = () => {
      const dpr = Math.min(devicePixelRatio || 1, 2);
      w = innerWidth; h = innerHeight;
      canvas.width = w * dpr; canvas.height = h * dpr;
      canvas.style.width = w + "px"; canvas.style.height = h + "px";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const n = Math.round(Math.min(70, (w * h) / 22000));
      pts = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35 }));
    };
    resize();
    addEventListener("resize", resize);
    let running = true;
    document.addEventListener("visibilitychange", () => { running = !document.hidden; if (running) requestAnimationFrame(draw); });
    function draw() {
      if (!running) return;
      ctx.clearRect(0, 0, w, h);
      const alpha = root.dataset.theme === "light" ? 0.25 : 0.4;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i];
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > w) p.vx *= -1;
        if (p.y < 0 || p.y > h) p.vy *= -1;
        ctx.fillStyle = `rgba(${rgb},${alpha})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, 1.6, 0, Math.PI * 2); ctx.fill();
        for (let j = i + 1; j < pts.length; j++) {
          const q = pts[j], dx = p.x - q.x, dy = p.y - q.y, d = dx * dx + dy * dy;
          if (d < 16000) {
            ctx.strokeStyle = `rgba(${rgb},${alpha * (1 - d / 16000) * 0.6})`;
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
          }
        }
      }
      requestAnimationFrame(draw);
    }
    requestAnimationFrame(draw);
  }
})();
