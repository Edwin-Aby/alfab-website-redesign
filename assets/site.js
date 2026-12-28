// Alfab: shared behaviour. Every page works without this file; it adds motion and shortcuts.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

// Contact details for each branch. Change numbers here and in the page text.
const BRANCH = {
  creations: { phones: ["+919447146469", "+919995892760"], show: ["+91 94471 46469", "+91 99958 92760"], wa: "919447146469", mail: "kmeinfra@gmail.com", name: "Alfab Creations",
    topics: ["A new building", "Fabrication", "A facade", "Interior work", "Something else"], hint: "Type of building, size, timeline" },
  marketing: { phones: ["+919497212345", "+919446006469"], show: ["+91 94972 12345", "+91 94460 06469"], wa: "919497212345", mail: "aby.alfab@gmail.com", name: "Alfab Marketing & Sales",
    topics: ["ACP panels", "Other facade cladding", "Interior walls", "Ceilings", "Flooring or decking", "Roofing or insulation", "Something else"], hint: "Product, area in sq ft, timeline" },
};

// Run a function once, when an element scrolls into view
function onSee(els, fn, margin = "0px 0px -18% 0px") {
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); } }), { rootMargin: margin });
  els.forEach((el) => io.observe(el));
}
onSee($$(".wipe, .sky, .wallp"), (el) => el.classList.add("in"));
// Moving parts pause while they are off screen
{ const io = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle("rest", !e.isIntersecting)), { rootMargin: "120px" }); $$("#art-tower, #building, .run").forEach((el) => io.observe(el)); }
// Mark the chosen and focused option in a two-way switch
$$(".pick, .side-pick").forEach((f) => { const mark = () => $$("label", f).forEach((l) => { const i = $("input", l); l.classList.toggle("sel", i.checked); l.classList.toggle("foc", i === document.activeElement && (!CSS.supports("selector(:focus-visible)") || i.matches(":focus-visible"))); }); ["change", "focusin", "focusout"].forEach((t) => f.addEventListener(t, () => setTimeout(mark))); mark(); });

function countTo(el, to, dec = 0, from = 0) {
  if (calm) { el.textContent = to.toLocaleString("en-IN", { minimumFractionDigits: dec }); return; }
  const t0 = performance.now(), run = (el._run = {});
  (function step(t) {
    if (el._run !== run) return;
    const k = Math.min(1, Math.max(0, (t - t0) / 1100)), v = from + (to - from) * (1 - Math.pow(1 - k, 4));
    el.textContent = v.toLocaleString("en-IN", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    if (k < 1) requestAnimationFrame(step);
  })(t0);
}
onSee($$("[data-count]"), (el) => countTo(el, +el.dataset.count, +(el.dataset.dec || 0)));

// ---------- Header, menu, thumb bar ----------
const bar = $(".bar"), menuBtn = $(".menu-btn"), nav = $("#nav"), dock = $(".dock"), contact = $("#contact");
const rest = $$("main, .foot, .dock");
function setMenu(open) {
  document.documentElement.classList.toggle("menu-open", open);
  menuBtn.setAttribute("aria-expanded", String(open));
  menuBtn.firstChild.textContent = open ? "Close" : "Menu";
  rest.forEach((el) => (el.inert = open));
}
menuBtn.addEventListener("click", () => setMenu(menuBtn.getAttribute("aria-expanded") !== "true"));
nav.addEventListener("click", (e) => e.target.closest("a") && setMenu(false));
addEventListener("keydown", (e) => { if (e.key === "Escape" && document.documentElement.classList.contains("menu-open")) { setMenu(false); menuBtn.focus(); } });
matchMedia("(min-width: 960px)").addEventListener?.("change", (e) => e.matches && setMenu(false));

let atContact = false;
new IntersectionObserver((es) => { atContact = es[0].isIntersecting; dockState(); }, { rootMargin: "0px 0px -25% 0px" }).observe(contact);
function dockState() {
  bar.classList.toggle("stuck", scrollY > 8);
  dock.classList.toggle("show", scrollY > innerHeight * 0.55 && !atContact);
}
addEventListener("scroll", dockState, { passive: true });
dockState();

// ---------- Swipe rows: progress line, and drag with a mouse ----------
function swipe(row) {
  const track = row.nextElementSibling?.matches(".track") ? row.nextElementSibling : null, line = track && $("i", track);
  const go = (d) => row.scrollBy({ left: d * row.clientWidth * 0.7, behavior: calm ? "auto" : "smooth" });
  const btns = track && ["prev", "next"].map((c) => { const b = document.createElement("button"); b.type = "button"; b.className = c; b.setAttribute("aria-label", c === "prev" ? "Scroll back" : "Scroll on"); b.addEventListener("click", () => go(c === "prev" ? -1 : 1)); return b; });
  if (track) { const w = document.createElement("div"); w.className = "arrows"; w.append(...btns); track.append(w); track.removeAttribute("aria-hidden"); }
  const upd = () => {
    const w = row.scrollWidth, v = row.clientWidth;
    line?.style.setProperty("--p", Math.min(1, (row.scrollLeft + v) / w).toFixed(3));
    if (btns) { btns[0].disabled = row.scrollLeft < 4; btns[1].disabled = row.scrollLeft + v > w - 4; }
  };
  row.addEventListener("scroll", upd, { passive: true });
  // This watcher goes away with the row, so a closed pop-up lets go of its photos
  if (window.ResizeObserver) new ResizeObserver(upd).observe(row); else addEventListener("resize", upd);
  upd();
  let x0 = 0, s0 = 0, moved = false;
  const pull = (e) => { if (Math.abs(e.clientX - x0) > 4) { moved = true; row.classList.add("drag"); } row.scrollLeft = s0 - (e.clientX - x0); };
  const drop = () => { row.classList.remove("drag"); removeEventListener("pointermove", pull); ["pointerup", "pointercancel", "blur"].forEach((t) => removeEventListener(t, drop)); setTimeout(() => (moved = false)); };
  row.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse" || e.button) return; x0 = e.clientX; s0 = row.scrollLeft; moved = false; addEventListener("pointermove", pull); ["pointerup", "pointercancel", "blur"].forEach((t) => addEventListener(t, drop)); });
  row.addEventListener("click", (e) => { if (moved) { e.preventDefault(); e.stopPropagation(); } }, true);
  row.addEventListener("dragstart", (e) => e.preventDefault());
}
$$(".swipe").forEach(swipe);

// ---------- Line art in the home doors ----------
const NS = "http://www.w3.org/2000/svg";
function add(parent, tag, attrs) { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); parent.append(n); return n; }
const tower = $("#art-tower");
if (tower) {
  const L = (x1, y1, x2, y2, t, p = tower) => add(p, "path", { d: `M${x1} ${y1}L${x2} ${y2}`, class: "ln", pathLength: 1, style: `--t:${t}` });
  const base = 0.9;
  for (let f = 0; f <= 9; f++) L(50, 300 - f * 22, 170, 300 - f * 22, base + f * 0.12);
  for (let c = 0; c < 5; c++) L(50 + c * 30, 300, 50 + c * 30, 102 - (c % 2 ? 10 : 0), base + 0.15 + c * 0.08);
  L(22, 300, 22, 40, base + 0.5); L(30, 300, 30, 40, base + 0.5);
  for (let i = 0; i < 13; i++) L(i % 2 ? 22 : 30, 300 - i * 20, i % 2 ? 30 : 22, 280 - i * 20, base + 0.6 + i * 0.05);
  const jib = add(tower, "g", { class: "jib" }); jib.style.transformOrigin = "26px 40px";
  L(2, 40, 176, 40, base + 1.3, jib); L(26, 18, 176, 40, base + 1.4, jib); L(26, 18, 2, 40, base + 1.4, jib); L(26, 18, 26, 40, base + 1.3, jib);
  const load = add(jib, "g", { class: "load" }); L(140, 40, 140, 62, base + 1.6, load); L(126, 62, 154, 62, base + 1.7, load);
}
const facade = $("#art-facade");
if (facade) {
  const ps = [];
  for (let r = 0; r < 8; r++) for (let c = 0; c < 5; c++) ps.push(add(facade, "rect", { x: 8 + c * 36, y: 8 + r * 36, width: 33, height: 33, class: "pn" }));
  let live = true;
  new IntersectionObserver((e) => (live = e[0].isIntersecting)).observe(facade);
  const flip = (p) => { p.classList.add("turn"); setTimeout(() => { p.classList.toggle("on"); p.classList.remove("turn"); }, 420); };
  if (calm) ps.forEach((p, i) => i % 3 && p.classList.add("on"));
  else {
    ps.forEach((p, i) => setTimeout(() => i % 3 && flip(p), 1200 + ((i % 5) + Math.floor(i / 5)) * 110));
    setInterval(() => live && !document.hidden && flip(ps[Math.floor(Math.random() * ps.length)]), 900);
  }
}

// ---------- Our story: the full list of years ----------
$(".all")?.addEventListener("click", (e) => { const open = $("#tl-c").classList.toggle("open"); e.target.setAttribute("aria-expanded", String(open)); e.target.textContent = open ? "Show key years" : "Show every year"; });

// ---------- Office map: Google's map loads on tap, and is let go once it is well off screen ----------
$$(".map").forEach((box) => {
  const link = $("a", box);
  link.addEventListener("click", (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;   // let people open it in a new tab
    e.preventDefault();
    const f = document.createElement("iframe");
    f.title = "Map showing the Alfab office in Kakkanad, Kochi"; f.allowFullscreen = true;
    f.src = "https://www.google.com/maps?q=" + encodeURIComponent(box.dataset.q) + "&z=16&output=embed";
    link.hidden = true; box.append(f); f.focus({ preventScroll: true });
    const io = new IntersectionObserver((es) => { if (es[es.length - 1].isIntersecting) return; io.disconnect(); f.remove(); link.hidden = false; }, { rootMargin: "1200px" });
    io.observe(box);
  });
});

// With a mouse, start loading the next page as the pointer reaches its link
if (matchMedia("(hover: hover)").matches && HTMLScriptElement.supports?.("speculationrules")) {
  const own = $('script[type="speculationrules"]'), r = document.createElement("script");
  if (own) { r.type = "speculationrules"; r.textContent = own.textContent.replace("conservative", "moderate"); document.head.append(r); }
}

// ---------- Enquiries: WhatsApp or email, addressed to the right branch ----------
const form = $("#enquiry");
let branch = document.body.classList.contains("creations") ? "creations" : "marketing";
function setBranch(b) {
  branch = b; const d = BRANCH[b];
  $(".contact")?.classList.toggle("mk", b === "marketing");
  // Home: the form's choices and hint follow the chosen team
  if (form && $(".pick")) { const s = form.elements.topic, keep = s.value; s.length = 0; d.topics.forEach((t) => s.add(new Option(t, t))); if (d.topics.includes(keep)) s.value = keep; form.elements.message.placeholder = d.hint; }
  $$("[data-ph]").forEach((a) => { const i = +a.dataset.ph; a.href = "tel:" + d.phones[i]; const t = $("span", a); if (t) t.textContent = d.show[i]; });
  $$("[data-wa]").forEach((a) => (a.href = "https://wa.me/" + d.wa));
  $$("[data-mail]").forEach((a) => { a.href = "mailto:" + d.mail; $("span", a).textContent = d.mail; });
}
$$(".pick input").forEach((r) => r.addEventListener("change", () => setBranch(r.value)));
if ($(".pick")) setBranch($(".pick input:checked").value);

let pressed = "wa";   // older iPhones do not say which button was pressed
form?.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) pressed = b.value; });
form?.addEventListener("input", (e) => { if (e.target.getAttribute("aria-invalid") === "true") { e.target.setAttribute("aria-invalid", "false"); $(".note", form).textContent = ""; } });
form?.addEventListener("submit", (e) => {
  e.preventDefault();
  const f = new FormData(form), note = $(".note", form), how = e.submitter?.value || pressed, d = BRANCH[branch];
  let bad = null;
  [["name", "Add your name so we know who to ask for."], ["phone", "Add a phone number so we can call you back."]].forEach(([k, msg]) => {
    const el = form.elements[k], val = String(f.get(k) || "").trim(), short = k === "phone" && val && val.replace(/\D/g, "").length < 7, miss = !val || short;
    el.setAttribute("aria-invalid", String(miss));
    if (miss && !bad) bad = [el, short ? "Check the phone number. It looks too short." : msg];
  });
  if (bad) { note.textContent = bad[1]; bad[0].focus(); return; }
  const text = [`Enquiry for ${d.name}`, `Name: ${f.get("name")}`, `Phone: ${f.get("phone")}`, `About: ${f.get("topic")}`, f.get("location") && `Location: ${f.get("location")}`, f.get("message") && `\n${f.get("message")}`].filter(Boolean).join("\n");
  if (how === "wa") { note.textContent = "Opening WhatsApp with your enquiry. Press send there to finish."; open(`https://wa.me/${d.wa}?text=${encodeURIComponent(text)}`, "_blank", "noopener"); }
  else { note.textContent = "Opening your email app with your enquiry. Press send there to finish."; location.href = `mailto:${d.mail}?subject=${encodeURIComponent("Website enquiry: " + f.get("topic"))}&body=${encodeURIComponent(text)}`; }
});
// Links such as <a data-topic="Flooring"> open the form with that choice made
document.addEventListener("click", (e) => {
  const a = e.target.closest("[data-topic]"); if (!a || !form) return;
  const s = form.elements.topic, want = a.dataset.topic;
  if (![...s.options].some((o) => o.value === want)) s.add(new Option(want, want));
  s.value = want;
});
$$("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
