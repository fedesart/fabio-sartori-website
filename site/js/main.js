/* Fabio Sartori — site behaviour (no dependencies) */
(function () {
  "use strict";

  var PHOTOS = window.PHOTOS || [];
  var byId = {};
  PHOTOS.forEach(function (p) { byId[p.id] = p; });

  var LANG = document.documentElement.lang === "it" ? "it" : "en";
  var BASE = document.documentElement.getAttribute("data-base") || "";
  var IT = LANG === "it";
  // localise photo fields
  PHOTOS.forEach(function (p) { if (IT) { p.s = p.si || ""; p.n = p.ni || ""; } });

  var CATS = IT ? {
    macro: { name: "Macro e natura", intro: "Insetti, fiori e piccoli drammi scoperti a pochi passi da casa, nella Maremma toscana: il micromondo, fotografato con pazienza e con l'occhio di un pittore per la luce." },
    night: { name: "Boschi di notte", intro: "\u201cNel bosco di notte\u201d e \u201cAurore boreali\u201d: foreste in miniatura costruite e illuminate a mano, dove i funghi brillano come lanterne. La serie premiata come Foto dell'Anno FIAF 2024." },
    geo: { name: "Geotermia", intro: "Le terre del vapore: torri di raffreddamento, vapordotti, fumarole e le persone che ci lavorano, fotografate in 35 anni dall'interno delle centrali di Larderello e delle Colline Metallifere." },
    land: { name: "Paesaggio", intro: "Crete Senesi, Val d'Orcia e la costa toscana, tra nebbie, temporali e la luce radente della sera." },
    street: { name: "Street e urban", intro: "Persone, architetture e incontri casuali, da Livorno a Londra e Valencia." }
  } : {
    macro: { name: "Macro & Nature", intro: "Insects, flowers and tiny dramas found a few steps from home in the Tuscan Maremma \u2014 the micro-world, photographed with patience and a painter's eye for light." },
    night: { name: "Night Woods", intro: "\u201cNel bosco di notte\u201d and \u201cAurore boreali\u201d: miniature forests built and lit by hand, where mushrooms glow like lanterns. The series that won FIAF Photo of the Year 2024." },
    geo: { name: "Geothermal", intro: "The lands of steam: cooling towers, steam pipes, fumaroles and the people who work among them, photographed over 35 years inside the geothermal plants of Larderello and the Colline Metallifere." },
    land: { name: "Landscape", intro: "Crete Senesi, Val d'Orcia and the Tuscan coast, in mist, storm and low evening light." },
    street: { name: "Street & Urban", intro: "People, architecture and chance encounters \u2014 from Livorno to London and Valencia." }
  };
  var T = IT ? {
    all: "Tutte", awarded: "Premiata", close: "Chiudi", prev: "Precedente", next: "Successiva", show: "Mostra foto ",
    allIntro: "Una selezione da tutte le serie. La fotografia macro e naturalistica viene per prima: \u00e8 da qui che arriva la maggior parte dei premi recenti.",
    filter: "Filtra per serie"
  } : {
    all: "All", awarded: "Awarded", close: "Close", prev: "Previous", next: "Next", show: "Show photo ",
    allIntro: "A selection across all series. Macro and nature photography comes first \u2014 it is where most of the recent awards come from.",
    filter: "Filter by series"
  };

  /* remember the language the visitor picked */
  document.querySelectorAll("[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("lang", a.getAttribute("data-lang")); } catch (e) {} });
  });
  /* first visit to the English home page with an Italian browser: go to the Italian site */
  if (!IT && document.body.classList.contains("has-hero")) {
    var saved = null;
    try { saved = localStorage.getItem("lang"); } catch (e) {}
    if (!saved && /^it\b/i.test(navigator.language || "")) { location.replace("it/index.html"); return; }
  }

  var ORDER = ["macro", "night", "geo", "land", "street"];

  function src(id, size) { return BASE + "img/" + id + "-" + (size || "s") + ".webp"; }
  function esc(s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  /* ---------- Header ---------- */
  var header = document.querySelector(".site-header");
  function onScroll() { if (header) header.classList.toggle("solid", window.scrollY > 40); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  var toggle = document.querySelector(".nav-toggle");
  if (toggle) toggle.addEventListener("click", function () {
    var open = document.body.classList.toggle("nav-open");
    toggle.setAttribute("aria-expanded", open);
  });
  document.querySelectorAll(".nav a").forEach(function (a) {
    a.addEventListener("click", function () { document.body.classList.remove("nav-open"); });
  });

  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  /* ---------- Reveal on scroll ---------- */
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".reveal").forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll(".reveal").forEach(function (el) { el.classList.add("in"); });
  }

  /* ---------- Lightbox ---------- */
  var lb, lbImg, lbMeta, lbCount, list = [], idx = 0;
  function buildLightbox() {
    lb = document.createElement("div");
    lb.className = "lightbox";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.innerHTML =
      '<div class="lb-count"></div>' +
      '<button class="lb-btn lb-close" aria-label="' + T.close + '">&times;</button>' +
      '<div class="stage"><button class="lb-btn lb-prev" aria-label="' + T.prev + '">&#8249;</button>' +
      '<img alt=""><button class="lb-btn lb-next" aria-label="' + T.next + '">&#8250;</button></div>' +
      '<div class="meta"></div>';
    document.body.appendChild(lb);
    lbImg = lb.querySelector("img");
    lbMeta = lb.querySelector(".meta");
    lbCount = lb.querySelector(".lb-count");
    lb.querySelector(".lb-close").onclick = close;
    lb.querySelector(".lb-prev").onclick = function (e) { e.stopPropagation(); step(-1); };
    lb.querySelector(".lb-next").onclick = function (e) { e.stopPropagation(); step(1); };
    lb.querySelector(".stage").addEventListener("click", function (e) { if (e.target === this) close(); });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") step(-1);
      if (e.key === "ArrowRight") step(1);
    });
    var x0 = null;
    lb.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
      x0 = null;
    });
  }
  function show() {
    var p = list[idx];
    lbImg.src = src(p.id, "l");
    lbImg.alt = p.t + (p.s ? " — " + p.s : "");
    lbMeta.innerHTML = "<strong>" + esc(p.t) + "</strong><span>" +
      esc([p.s, CATS[p.c] && CATS[p.c].name, p.y].filter(Boolean).join(" · ")) + "</span>" +
      (p.n ? "<em>" + esc(p.n) + "</em>" : "");
    lbCount.textContent = (idx + 1) + " / " + list.length;
    // preload neighbours
    [1, -1].forEach(function (d) { var n = list[(idx + d + list.length) % list.length]; if (n) new Image().src = src(n.id, "l"); });
  }
  function open(arr, i) {
    if (!lb) buildLightbox();
    list = arr; idx = i;
    show();
    lb.classList.add("open");
    document.body.style.overflow = "hidden";
  }
  function close() { lb.classList.remove("open"); document.body.style.overflow = ""; }
  function step(d) { idx = (idx + d + list.length) % list.length; show(); }
  window.openPhoto = function (id) { var p = byId[id]; if (p) open([p], 0); };

  // any element with data-photo opens the lightbox
  document.addEventListener("click", function (e) {
    var el = e.target.closest("[data-photo]");
    if (!el || el.closest(".grid")) return;
    e.preventDefault();
    var group = el.getAttribute("data-group");
    if (group) {
      var els = Array.prototype.slice.call(document.querySelectorAll('[data-group="' + group + '"]'));
      var arr = els.map(function (x) { return byId[x.getAttribute("data-photo")]; }).filter(Boolean);
      open(arr, Math.max(0, els.indexOf(el)));
    } else {
      window.openPhoto(el.getAttribute("data-photo"));
    }
  });

  /* ---------- Hero slideshow ---------- */
  var hero = document.querySelector(".hero");
  if (hero) {
    var ids = hero.getAttribute("data-slides").split(",");
    var cap = hero.querySelector(".hero-caption");
    var dots = hero.querySelector(".hero-dots");
    var slides = ids.map(function (id, i) {
      var d = document.createElement("div");
      d.className = "hero-slide" + (i === 0 ? " on" : "");
      var img = document.createElement("img");
      img.src = src(id, "l");
      img.alt = byId[id] ? byId[id].t : "";
      if (i > 0) img.loading = "lazy";
      d.appendChild(img);
      hero.insertBefore(d, hero.querySelector(".hero-content"));
      var b = document.createElement("button");
      b.setAttribute("aria-label", T.show + (i + 1));
      b.onclick = function () { go(i); restart(); };
      dots.appendChild(b);
      return d;
    });
    var cur = 0, timer;
    function go(i) {
      slides[cur].classList.remove("on");
      dots.children[cur].classList.remove("on");
      cur = i;
      slides[cur].classList.add("on");
      dots.children[cur].classList.add("on");
      var p = byId[ids[cur]];
      if (cap && p) cap.innerHTML = "<strong>" + esc(p.t) + "</strong>" + esc(p.n || p.s || "");
    }
    function restart() { clearInterval(timer); timer = setInterval(function () { go((cur + 1) % slides.length); }, 6500); }
    go(0);
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) restart();
  }

  /* ---------- Home: series covers & counts ---------- */
  document.querySelectorAll("[data-count]").forEach(function (el) {
    var c = el.getAttribute("data-count");
    el.textContent = PHOTOS.filter(function (p) { return c === "all" || p.c === c; }).length;
  });

  /* ---------- Portfolio grid ---------- */
  var grid = document.querySelector(".grid");
  if (grid) {
    var filterBar = document.querySelector(".filters");
    var introEl = document.querySelector(".series-intro");
    var current = [];

    var btns = [{ k: "all", name: T.all }].concat(ORDER.map(function (k) { return { k: k, name: CATS[k].name }; }));
    btns.forEach(function (b) {
      var n = PHOTOS.filter(function (p) { return b.k === "all" || p.c === b.k; }).length;
      var el = document.createElement("button");
      el.type = "button";
      el.dataset.k = b.k;
      el.innerHTML = esc(b.name) + '<span class="n">' + n + "</span>";
      el.onclick = function () { history.replaceState(null, "", b.k === "all" ? location.pathname : "#" + b.k); render(b.k); };
      filterBar.appendChild(el);
    });

    function render(k) {
      if (!CATS[k]) k = "all";
      filterBar.querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b.dataset.k === k); });
      introEl.textContent = k === "all" ? T.allIntro : CATS[k].intro;
      if (k === "all") {
        // featured first in category order, then the rest
        current = [];
        ORDER.forEach(function (c) { PHOTOS.forEach(function (p) { if (p.c === c && p.f) current.push(p); }); });
        ORDER.forEach(function (c) { PHOTOS.forEach(function (p) { if (p.c === c && !p.f) current.push(p); }); });
      } else {
        current = PHOTOS.filter(function (p) { return p.c === k; });
      }
      grid.innerHTML = current.map(function (p, i) {
        var h = Math.round(900 / Math.max(p.r, 1));
        var w = Math.round(h * p.r);
        return '<figure class="item" tabindex="0" data-i="' + i + '" style="animation-delay:' + Math.min(i * 30, 600) + 'ms">' +
          (p.n ? '<span class="ribbon">' + T.awarded + '</span>' : "") +
          '<img src="' + src(p.id) + '" width="' + w + '" height="' + h + '" loading="' + (i < 6 ? "eager" : "lazy") + '" alt="' + esc(p.t + (p.s ? " — " + p.s : "")) + '">' +
          "<figcaption><strong>" + esc(p.t) + "</strong><span>" + esc(p.n || p.s || CATS[p.c].name) + "</span></figcaption></figure>";
      }).join("");
    }
    grid.addEventListener("click", function (e) {
      var it = e.target.closest(".item");
      if (it) open(current, +it.dataset.i);
    });
    grid.addEventListener("keydown", function (e) {
      var it = e.target.closest(".item");
      if (it && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); open(current, +it.dataset.i); }
    });
    window.addEventListener("hashchange", function () { render(location.hash.slice(1)); });
    render(location.hash.slice(1));
  }

  /* ---------- Contact form → opens the visitor's mail app ---------- */
  var form = document.querySelector("form.contact");
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = new FormData(form);
    var subject = (f.get("topic") || "Contact") + " — " + (f.get("name") || "");
    var body = (f.get("message") || "") + "\n\n" + (f.get("name") || "") + "\n" + (f.get("email") || "");
    location.href = "mailto:" + form.getAttribute("data-to") + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  });
})();
