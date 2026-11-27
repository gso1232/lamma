// Lamma app · the behaviour of the pages. The server renders every page and decides every rule;
// this file only opens drawers, filters what is already on the page, and shows messages.
import { init, drawer, fitTitle } from "./kit/js/lamma-motion.js";

const page = document.body.dataset.page;
const csrf = document.querySelector("meta[name=csrf]").content;
const motion = init();

// ---------- messages ----------
const queue = JSON.parse(document.getElementById("messages").textContent);
const box = document.getElementById("toast");
let busy = false;
function toast(text) {
  queue.push(text);
  if (!busy) nextToast();
}
function nextToast() {
  const text = queue.shift();
  if (text === undefined) { busy = false; return; }
  busy = true;
  box.innerHTML = "";
  const pill = document.createElement("span");
  pill.className = "lm-toast l1";
  pill.textContent = text;
  box.append(pill);
  box.classList.add("is-on");
  setTimeout(() => { box.classList.remove("is-on"); setTimeout(nextToast, 500); }, 3800);
}
motion.ready.then(() => { if (queue.length) nextToast(); });

// ---------- groups of toggles: filters, day tabs, room and role cards ----------
function pick(group, chosen) {
  const attr = group.getAttribute("role") === "radiogroup" ? "aria-checked" : "aria-pressed";
  group.querySelectorAll(`[${attr}]`).forEach((x) => x.setAttribute(attr, String(x === chosen)));
}

// cards: hide the ones that do not match the chosen club or category
function filterCards(key, value) {
  for (const card of document.querySelectorAll(".lm-cards .lm-card")) card.hidden = value !== "all" && card.dataset[key] !== value;
}

// timetable rows: the day tab and (on My events) the Going / Waiting choice work together
const rowFilter = { date: "all", state: "all" };
function filterRows() {
  const body = document.querySelector("[data-rows] .lm-table-body");
  if (!body) return;
  let shown = 0;
  for (const row of body.querySelectorAll(".lm-row")) {
    const show = (rowFilter.date === "all" || row.dataset.date === rowFilter.date)
      && (rowFilter.state === "all" || row.dataset.state === rowFilter.state);
    row.hidden = !show;
    if (show) shown += 1;
  }
  const empty = body.querySelector("[data-empty]");
  if (empty) { empty.hidden = shown > 0; empty.textContent = rowFilter.date === "all" ? "Nothing here yet" : "Nothing on this day"; }
}

document.addEventListener("click", (e) => {
  const filter = e.target.closest("[data-filter] button[data-value]");
  if (filter) {
    const group = filter.closest("[data-filter]");
    pick(group, filter);
    if (group.dataset.filter === "state") { rowFilter.state = filter.dataset.value; filterRows(); } else filterCards(group.dataset.filter, filter.dataset.value);
    return;
  }
  const day = e.target.closest(".lm-day");
  if (day) { pick(day.parentElement, day); rowFilter.date = day.dataset.day; filterRows(); return; }

  const choice = e.target.closest("[role=radiogroup] .lm-choice");
  if (choice) {
    pick(choice.parentElement, choice);
    if (choice.dataset.email) { document.querySelector("[name=email]").value = choice.dataset.email; document.querySelector("[name=password]").focus(); }
    if (choice.dataset.room) document.querySelector("[name=room]").value = choice.dataset.room;
    return;
  }

  // events page: a card opens the drawer in place (its address still works as a normal link)
  const card = page === "events_page" && e.target.closest(".lm-card[data-event]");
  if (card && !e.metaKey && !e.ctrlKey) { e.preventDefault(); openEvent(card.dataset.event, true); return; }

  const reject = e.target.closest("[data-reject]");
  if (reject) { e.preventDefault(); openReject(reject.dataset.reject); }
});

// ---------- the event drawer (S10 to S14) ----------
const eventDrawer = document.getElementById("drawer");
async function openEvent(id, push) {
  const answer = await fetch(`/events/${id}/panel`);
  if (!answer.ok) return;
  eventDrawer.querySelector(".lm-drawer-panel").innerHTML = await answer.text();
  if (push) history.pushState({ e: id }, "", `/events?e=${id}`);
  if (eventDrawer.hidden) drawer.open(eventDrawer); else fitTitle(eventDrawer.querySelector(".lm-drawer-title"));
}
if (eventDrawer) {
  // Reserve / Cancel: send the form in the background, then show what the server decided
  eventDrawer.addEventListener("submit", async (e) => {
    const form = e.target.closest("[data-seat-form]");
    if (!form) return;
    e.preventDefault();
    const answer = await fetch(form.action, { method: "POST", headers: { "X-Requested-With": "fetch", "X-CSRF-Token": csrf } });
    if (!answer.ok) { toast("That did not work. Reload the page and try again."); return; }
    const result = await answer.json();
    result.messages.forEach(toast);
    eventDrawer.querySelector(".lm-drawer-panel").innerHTML = result.panel;
    fitTitle(eventDrawer.querySelector(".lm-drawer-title"));
    const id = new URL(form.action).pathname.split("/")[2];
    const old = document.querySelector(`.lm-card[data-event="${id}"]`);
    if (old) { const fresh = document.createElement("div"); fresh.innerHTML = result.card; fresh.firstElementChild.hidden = old.hidden; old.replaceWith(fresh.firstElementChild); }
  });
  eventDrawer.addEventListener("click", (e) => {
    if (e.target.closest(".lm-drawer-close, .lm-drawer-scrim") && location.search.includes("e=")) history.pushState({}, "", "/events");
  });
  addEventListener("popstate", () => {
    const id = new URLSearchParams(location.search).get("e");
    if (id) openEvent(id, false); else if (!eventDrawer.hidden) drawer.close(eventDrawer);
  });
  if (eventDrawer.dataset.open) motion.ready.then(() => drawer.open(eventDrawer));
}

// ---------- approvals: the reject drawer (S7) ----------
const rejectDrawer = document.getElementById("reject");
function openReject(id) {
  for (const panel of rejectDrawer.querySelectorAll("[data-reject-panel]")) panel.hidden = panel.dataset.rejectPanel !== String(id);
  drawer.open(rejectDrawer);
  const panel = rejectDrawer.querySelector(`[data-reject-panel="${id}"]`);
  fitTitle(panel.querySelector(".lm-drawer-title"));
  panel.querySelector("textarea").focus({ preventScroll: true });
}
if (rejectDrawer) {
  // show "A reason is required" at once; the server checks it again
  rejectDrawer.addEventListener("submit", (e) => {
    const area = e.target.querySelector("textarea");
    if (area.value.trim()) return;
    e.preventDefault();
    area.closest(".lm-field").classList.add("is-error");
    area.setAttribute("aria-invalid", "true");
    e.target.querySelector(".lm-field-msg").hidden = false;
    area.focus();
  });
  if (rejectDrawer.dataset.open) motion.ready.then(() => openReject(rejectDrawer.dataset.open));
}
