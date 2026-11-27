// Lamma kit · motion. Phive's motion (ref/phive/SPEC.md) as one small module.
// Needs the four files in kit/lib loaded first as plain scripts: gsap, ScrollTrigger, SplitText, Lenis.
//
//   import { init } from "./lamma-motion.js";
//   init();                      // smooth scroll, curtain, bar, and every [data-lm] element on the page
//
// Markup hooks (all optional):
//   data-lm="split"   title whose letters drop in       data-lm="rolling"  .lm-rolling scrubbed by scroll
//   data-lm="hero"    the home ribbon                   data-lm="cards"    a .lm-cards grid (entrance + tilt)
//   data-lm="days"    .lm-days tabs                     data-lm="table"    a .lm-table
//   data-lm="choices" .lm-choices row                   data-lm="filter"   .lm-filter row
//   data-lm="team"    .lm-team circles                  data-lm="chead"    club header photo
//   data-lm="bold"    .lm-bold giant word               data-lm="fade"     anything: rise and fade in
//   data-lm-open="<drawer id>" on a button opens that .lm-drawer; .lm-burger opens the .lm-menu it aria-controls.
// With prefers-reduced-motion: no smooth scroll, no scrubs, no loops, no tilt; entrances become short fades.

const g = window.gsap, ST = window.ScrollTrigger, Split = window.SplitText;
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const canHover = matchMedia("(hover: hover) and (pointer: fine)").matches;
let lenis = null;

export function init(opts = {}) {
  const o = { smooth: true, curtain: true, pageTransitions: true, ...opts };
  g.registerPlugin(ST, Split);
  if (o.smooth && !reduce && window.Lenis) {
    lenis = new window.Lenis();
    lenis.on("scroll", ST.update);
    g.ticker.add((t) => lenis.raf(t * 1000));
    g.ticker.lagSmoothing(0);
  }
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  const ready = o.curtain ? curtain.enter() : Promise.resolve();
  ready.then(() => {
    barEntrance();
    for (const el of document.querySelectorAll("[data-lm]")) bind(el);
    bindMenus(); bindDrawers(); bindAnchors(); bindBarColour();
    if (o.pageTransitions) bindLinks();
    ST.refresh();
  });
  return { lenis, ready };
}

const once = (el, fn, start = "top 88%") => ST.create({ trigger: el, start, once: true, onEnter: fn });
const fade = (targets, extra = {}) => g.fromTo(targets, { autoAlpha: 0 }, { autoAlpha: 1, duration: .3, stagger: .03, ...extra });

function bind(el) {
  const kind = el.dataset.lm;
  if (reduce) { if (kind !== "hero") once(el, () => fade(el)); return; }
  ({ split, rolling, hero, cards, days, table, choices, filter, team, chead, bold, fade: rise }[kind] || (() => {}))(el);
}

// ---------- §2 split-text titles: letters from scale 3 and a small random turn ----------
function split(el) {
  const s = new Split(el, { type: "words,chars", charsClass: "char" }); // words too, so a line never breaks inside a word
  g.set(s.chars, { display: "inline-block", opacity: 0 });
  once(el, () => g.fromTo(s.chars, { opacity: 0, scale: 3, rotation: () => g.utils.random(-10, 10, 2) },
    { opacity: 1, scale: 1, rotation: 0, stagger: .025, duration: .5, ease: "expo.out" }));
}

// ---------- §4.2 rolling title: two stacked copies, letters swap, scrubbed ----------
function rolling(el) {
  const a = el.querySelector(".first"), b = el.querySelector(".last");
  if (!a || !b) return;
  const sa = new Split(a, { type: "chars", charsClass: "char" }), sb = new Split(b, { type: "chars", charsClass: "char" });
  el.classList.add("is-split");
  const tl = g.timeline({ paused: true });
  tl.fromTo(sa.chars, { scaleY: 1, transformOrigin: "bottom" }, { scaleY: 0, stagger: { from: "left", each: .1 }, ease: "power2.inOut", duration: 2 }, 0)
    .fromTo(sb.chars, { scaleY: 0, transformOrigin: "top" }, { scaleY: 1, stagger: { from: "left", each: .1 }, ease: "power2.inOut", duration: 2 }, 0);
  ST.create({ trigger: el, start: "top bottom", end: "bottom center", onUpdate: ({ progress }) => tl.progress(progress) });
}

// ---------- §4.1 home ribbon: opens from the centre line, splits to the edges, then runs ----------
function hero(el) {
  const halves = [...el.querySelectorAll(".lm-ribbon-half")], card = el.querySelector(".lm-hero-card");
  for (const h of halves) { // duplicate the words so the marquee can loop at -50%
    const track = h.querySelector(".lm-ribbon-track"); track.innerHTML += track.innerHTML;
  }
  if (reduce) return;
  const H = el.clientHeight, half = halves[0].offsetHeight, toMiddle = H / 2 - half;
  const tl = g.timeline({ delay: .1 });
  tl.set(halves[0], { y: toMiddle }).set(halves[1], { y: -toMiddle })
    .fromTo(halves[0], { scaleY: 0, transformOrigin: "bottom" }, { scaleY: 1, duration: .75, ease: "power4.out" }, 0)
    .fromTo(halves[1], { scaleY: 0, transformOrigin: "top" }, { scaleY: 1, duration: .75, ease: "power4.out" }, 0);
  if (card) tl.fromTo(card, { xPercent: -5, scale: 1.4, clipPath: "inset(50% 0 50% 0)" },
    { xPercent: 0, scale: 1, clipPath: "inset(0% 0 0% 0)", duration: .75, ease: "power4.out", clearProps: "clipPath,scale" }, 0);
  tl.to(halves, { y: 0, duration: 1, ease: "expo.inOut" }, .75);
  // marquee 12 s, and the letter flip loop (top copy folds down while the second unfolds)
  for (const h of halves) g.fromTo(h.querySelector(".lm-ribbon-track"), { xPercent: 0 }, { xPercent: -50, duration: 24, ease: "none", repeat: -1 });
  for (const h of halves) { // one timeline per half, so the two halves of each letter flip together
    const firsts = h.querySelectorAll(".lm-ribbon-word .first"), lasts = h.querySelectorAll(".lm-ribbon-word .last");
    if (!firsts.length) continue;
    const fa = new Split(firsts, { type: "chars", charsClass: "char" }).chars, fb = new Split(lasts, { type: "chars", charsClass: "char" }).chars;
    g.set(fb, { scaleY: 0, transformOrigin: "top" });
    g.timeline({ repeat: -1, yoyo: true, repeatDelay: 2, delay: 2.5 })
      .fromTo(fa, { scaleY: 1, transformOrigin: "bottom" }, { scaleY: 0, stagger: .1, ease: "expo.inOut", duration: 2 }, 0)
      .fromTo(fb, { scaleY: 0, transformOrigin: "top" }, { scaleY: 1, stagger: .1, ease: "expo.inOut", duration: 2 }, 0);
  }
}

// ---------- §4.3 event cards: stretch-in entrance, tilt towards the pointer ----------
function cards(el) {
  const list = [...el.querySelectorAll(".lm-card")];
  g.set(list, { opacity: 0 });
  ST.batch(list, { start: "top 92%", once: true, onEnter: (batch) => g.fromTo(batch, { scaleY: 1.5, y: 100, transformOrigin: "top" },
    { scaleY: 1, y: 0, opacity: 1, duration: 1, ease: "power4.out", stagger: .1 }) });
  if (!canHover) return;
  for (const c of list) {
    const m = c.querySelector(".lm-card-media");
    c.addEventListener("pointermove", (e) => {
      const r = c.getBoundingClientRect();
      g.to(m, { rotationX: ((e.clientY - r.top - r.height / 2) / r.height) * 4, rotationY: -((e.clientX - r.left - r.width / 2) / r.width) * 8,
        transformPerspective: 800, duration: .5, overwrite: "auto" });
    });
    c.addEventListener("pointerleave", () => g.to(m, { rotationX: 0, rotationY: 0, duration: .5, overwrite: "auto" }));
  }
}

// ---------- §4.5 day tabs, table, choices; §4.3 filter ----------
function days(el) { const it = el.children; g.set(it, { opacity: 0, y: 40 });
  once(el, () => g.to(it, { opacity: 1, y: 0, stagger: { from: "center", each: .1 }, ease: "power4.out", duration: 1 })); }
function table(el) { g.set(el, { opacity: 0, y: 60 }); once(el, () => g.to(el, { opacity: 1, y: 0, duration: 2, ease: "power4.out" }));
  dragScroll(el.querySelector(".lm-table-scroll")); }
function choices(el) { const it = el.children; g.set(it, { opacity: 0, y: 20 });
  once(el, () => g.to(it, { opacity: 1, y: 0, stagger: .1, ease: "expo.out", duration: .75 })); }
function filter(el) { const it = el.children; g.set(it, { opacity: 0, y: 40 });
  once(el, () => g.to(it, { opacity: 1, y: 0, stagger: { from: "center", each: .1 }, ease: "power4.out", duration: 1 })); }
function rise(el) { g.set(el, { autoAlpha: 0, y: 20 }); once(el, () => g.to(el, { autoAlpha: 1, y: 0, duration: 1, ease: "power2.out" })); }

// ---------- §4.9 team circles: pop in, labels tilt in, then take turns ----------
function team(el) {
  const items = [...el.children], labels = el.querySelectorAll(".lm-member > *");
  g.set(items, { scale: 0 }); g.set(labels, { opacity: 0 });
  once(el, () => {
    g.to(items, { scale: 1, stagger: .25, ease: "expo.out", duration: 1 });
    g.fromTo(labels, { rotation: () => 20 * (Math.random() < .5 ? -1 : 1) }, { rotation: 0, opacity: 1, stagger: .1, ease: "expo.out", duration: .75, delay: .7,
      onComplete: () => {
        const loop = g.timeline({ repeat: -1 });
        items.forEach((it) => loop.to(items, { scale: .94, duration: .25, ease: "power4.out" }).to(it, { scale: 1.1, duration: .25, ease: "power4.out" }, "<").to({}, { duration: 1.2 }));
        loop.to(items, { scale: 1, duration: .25, ease: "power4.out" });
      } });
  }, "top 80%");
}

// ---------- §4.6 club header photo, §4.10 giant word ----------
function chead(el) { const m = el.querySelector(":scope > .lm-ph"); if (m) g.fromTo(m, { scale: 1.4, opacity: .5 }, { scale: 1, opacity: 1, duration: 1, ease: "power4.inOut" }); }
function bold(el) {
  const w = el.querySelector(".lm-bold-word"); if (!w) return;
  fitWidth(w);
  g.fromTo(w, { scaleY: 0 }, { scaleY: 1, ease: "none", scrollTrigger: { trigger: el, start: "top bottom", end: "top top", scrub: true } });
}
export function fitWidth(w) {
  w.style.fontSize = "100px"; w.style.display = "inline-block";
  const width = w.getBoundingClientRect().width; w.style.display = "block";
  const pad = parseFloat(getComputedStyle(w.parentElement).paddingLeft) * 2 || 0;
  w.style.fontSize = (100 * (w.parentElement.clientWidth - pad - 2) / width) + "px";
}

// ---------- §2 curtain: line draws, then the halves open from the middle ----------
export const curtain = {
  el: () => document.querySelector(".lm-curtain"),
  enter() {
    const c = this.el(); if (!c) return Promise.resolve();
    if (reduce) { c.classList.add("is-done"); return Promise.resolve(); }
    return new Promise((done) => {
      g.timeline({ onComplete: () => { c.classList.add("is-done"); done(); } })
        .fromTo(c.querySelector(".line .inner"), { scaleX: 0 }, { scaleX: 1, ease: "expo.inOut", duration: 1 })
        .set(c.querySelector(".line"), { opacity: 0 })
        .to(c.querySelector(".top"), { scaleY: 0, ease: "expo.inOut", duration: 1 }, 1)
        .to(c.querySelector(".bottom"), { scaleY: 0, ease: "expo.inOut", duration: 1 }, 1);
      setTimeout(done, 1800); // the page is usable even if the timeline stalls in a background tab
    });
  },
  leave() {
    const c = this.el(); if (!c || reduce) return Promise.resolve();
    c.classList.remove("is-done");
    return new Promise((done) => g.timeline({ onComplete: done })
      .set(c.querySelector(".line"), { opacity: 1 })
      .fromTo([c.querySelector(".top"), c.querySelector(".bottom")], { scaleY: 0 }, { scaleY: 1, ease: "expo.inOut", duration: 1 }, 0)
      .fromTo(c.querySelector(".line .inner"), { scaleX: 0 }, { scaleX: 1, ease: "expo.inOut", duration: 1 }, 0));
  },
};
function bindLinks() {
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || a.target || a.hasAttribute("download") || a.dataset.noCurtain !== undefined) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || (url.pathname === location.pathname && url.search === location.search)) return;
    e.preventDefault(); curtain.leave().then(() => { location.href = url.href; });
  });
}

// ---------- §3 bar entrance, menu ----------
function barEntrance() { const b = document.querySelector(".lm-bar"); if (b && !reduce) g.fromTo(b, { rotationX: 120 }, { rotationX: 0, duration: 1, ease: "expo.out", delay: .4 }); }
export const menu = {
  open(m, btn) {
    m.hidden = false; btn?.setAttribute("aria-expanded", "true"); lenis?.stop();
    const p = m.querySelector(".lm-menu-panel");
    if (!reduce) {
      g.fromTo(m.querySelector(".lm-menu-scrim"), { opacity: 0 }, { opacity: 1, duration: .5 });
      g.fromTo(p, { rotationX: 90, transformPerspective: 800 }, { rotationX: 0, duration: 1, ease: "expo.out" });
      g.fromTo(p.children, { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: "expo.out", stagger: .03 });
    }
    p.querySelector("a")?.focus({ preventScroll: true });
  },
  close(m, btn) {
    btn?.setAttribute("aria-expanded", "false"); lenis?.start();
    if (reduce) { m.hidden = true; btn?.focus(); return; }
    g.to(m.querySelector(".lm-menu-panel"), { rotationX: 90, duration: .5, ease: "expo.in" });
    g.to(m.querySelector(".lm-menu-scrim"), { opacity: 0, duration: .5, onComplete: () => { m.hidden = true; btn?.focus(); } });
  },
};
function bindMenus() {
  for (const btn of document.querySelectorAll(".lm-burger[aria-controls]")) {
    const m = document.getElementById(btn.getAttribute("aria-controls")); if (!m) continue;
    btn.addEventListener("click", () => (m.hidden ? menu.open(m, btn) : menu.close(m, btn)));
    m.querySelector(".lm-menu-scrim")?.addEventListener("click", () => menu.close(m, btn));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !m.hidden) menu.close(m, btn); });
  }
}

// ---------- §4.4 drawer: 10% from the right with a fade, 1 s expo.out ----------
let lastFocus = null;
export const drawer = {
  open(d) {
    lastFocus = document.activeElement; d.hidden = false; lenis?.stop(); document.documentElement.style.overflow = "hidden";
    document.querySelector(".lm-bar")?.classList.add("is-over-drawer");
    if (!reduce) {
      g.fromTo(d.querySelector(".lm-drawer-scrim"), { opacity: 0 }, { opacity: 1, duration: .6 });
      g.fromTo(d.querySelector(".lm-drawer-panel"), { xPercent: 10, opacity: 0 }, { xPercent: 0, opacity: 1, ease: "expo.out", duration: 1 });
    }
    const t = d.querySelector(".lm-drawer-title"); if (t) fitTitle(t);
    d.querySelector(".lm-drawer-close")?.focus({ preventScroll: true });
  },
  close(d) {
    const end = () => { d.hidden = true; lenis?.start(); document.documentElement.style.overflow = ""; lastFocus?.focus?.(); };
    document.querySelector(".lm-bar")?.classList.remove("is-over-drawer");
    if (reduce) return end();
    g.to(d.querySelector(".lm-drawer-panel"), { xPercent: 10, opacity: 0, ease: "expo.in", duration: .45 });
    g.to(d.querySelector(".lm-drawer-scrim"), { opacity: 0, duration: .45, onComplete: end });
  },
};
// a drawer title keeps Phive's size until it would need more than two lines or overflow, then shrinks
export function fitTitle(el) {
  el.style.fontSize = "";
  let fs = parseFloat(getComputedStyle(el).fontSize);
  const big = () => el.getBoundingClientRect().height > fs * .87 * 2.1 + 80 || el.scrollWidth > el.clientWidth + 1;
  for (let i = 0; i < 40 && big(); i++) { fs *= .95; el.style.fontSize = fs + "px"; }
}
function bindDrawers() {
  document.addEventListener("click", (e) => {
    const opener = e.target.closest("[data-lm-open]");
    if (opener) { const d = document.getElementById(opener.dataset.lmOpen); if (d) { e.preventDefault(); drawer.open(d); } return; }
    const close = e.target.closest(".lm-drawer-close, .lm-drawer-scrim");
    if (close) { e.preventDefault(); drawer.close(close.closest(".lm-drawer")); }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    const open = [...document.querySelectorAll(".lm-drawer")].find((d) => !d.hidden); if (open) drawer.close(open);
  });
}

// ---------- §1 the bar turns dark while a yellow section sits under it ----------
function bindBarColour() {
  const b = document.querySelector(".lm-bar"); if (!b) return;
  const light = new Set();
  for (const s of document.querySelectorAll(".lm-yellow, .lm-form, .lm-footer, .lm-bold, .lm-ribbon-half.bottom, [data-bar='light']")) {
    ST.create({ trigger: s, start: "top bottom-=42", end: "bottom bottom-=42",
      onToggle: ({ isActive }) => { isActive ? light.add(s) : light.delete(s); b.classList.toggle("is-on-light", light.size > 0); } });
  }
}

// ---------- §3 anchors strip: reveal, current section, scroll progress ----------
function bindAnchors() {
  const a = document.querySelector(".lm-anchors"); if (!a) return;
  const links = [...a.querySelectorAll("a[href^='#']")], prog = a.querySelector(".lm-anchors-progress");
  if (!reduce) { g.fromTo(a, { width: 0 }, { width: "auto", duration: 1, ease: "expo.inOut", delay: .6 });
    g.fromTo(links, { y: 5, opacity: 0 }, { y: 0, opacity: 1, duration: .75, stagger: .1, delay: 1.6, ease: "expo.out" }); }
  if (prog) ST.create({ start: 0, end: "max", onUpdate: ({ progress }) => g.set(prog, { scaleX: progress }) });
  for (const l of links) {
    const t = document.querySelector(l.getAttribute("href")); if (!t) continue;
    ST.create({ trigger: t, start: "top center", end: "bottom center", onToggle: ({ isActive }) => isActive && links.forEach((x) => x.setAttribute("aria-current", String(x === l))) });
    l.addEventListener("click", (e) => { e.preventDefault(); lenis ? lenis.scrollTo(t, { duration: 1.2 }) : t.scrollIntoView({ behavior: reduce ? "auto" : "smooth" }); });
  }
}

// ---------- the timetable drags sideways with the mouse too (Phive uses Draggable; native scroll here) ----------
function dragScroll(s) {
  if (!s) return;
  let x0 = 0, left0 = 0, down = false;
  s.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse" || e.target.closest("a, button, input")) return; down = true; x0 = e.clientX; left0 = s.scrollLeft; s.classList.add("is-dragging"); });
  addEventListener("pointermove", (e) => { if (down) s.scrollLeft = left0 - (e.clientX - x0); });
  addEventListener("pointerup", () => { down = false; s.classList.remove("is-dragging"); });
}

// ---------- §4.8 form sent: the form fades, the message drops in letter by letter ----------
export function sent(form, message) {
  const box = document.createElement("div");
  box.className = "lm-sent"; box.setAttribute("role", "status");
  box.innerHTML = `<p class="t4">${message.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]))}</p>`;
  const show = () => { form.hidden = true; form.after(box); if (!reduce) { const s = new Split(box.firstChild, { type: "chars", charsClass: "char" });
    g.fromTo(s.chars, { opacity: 0, scale: 3, rotation: () => g.utils.random(-10, 10, 2) }, { opacity: 1, scale: 1, rotation: 0, stagger: .025, duration: .5, ease: "expo.out" }); } };
  reduce ? show() : g.to(form, { autoAlpha: 0, duration: .5, ease: "power4.out", onComplete: show });
  return box;
}
