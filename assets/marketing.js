// Clad a building. Each material is one ready-made picture (build/facade3d.py). A single canvas reveals the new
// picture panel by panel, then hands back to a plain image and frees its memory.
(() => {
  const house = $("#house"), img = $("img", house), cv = $("canvas", house), g = cv.getContext("2d"), dir = matchMedia("(max-width: 699px)").matches ? "assets/facade/s/" : "assets/facade/";
  let now = "", job = 0;
  // The camera used for the pictures, so each panel on screen matches a panel on the building
  const PANELS = (() => {
    const cam = [25.5, -29, 3.3], aim = [8.6, 0], k = 1 / (2 * Math.tan((39 * Math.PI) / 360)), asp = 0.86, sky = 0.735;   // same numbers as facade3d.py
    const fx = aim[0] - cam[0], fy = aim[1] - cam[1], n = Math.hypot(fx, fy), f = [fx / n, fy / n];
    const at = (side, u, z, d) => { const x = (side ? 16 + d : u) - cam[0], y = (side ? u : -d) - cam[1], far = x * f[0] + y * f[1]; return [0.5 + ((x * f[1] - y * f[0]) / far) * k, (sky * asp - ((z - cam[2]) / far) * k) / asp]; };
    const face = (side, [u0, u1, z0, z1], d) => [at(side, u0, z0, d), at(side, u1, z0, d), at(side, u1, z1, d), at(side, u0, z1, d)].flat();
    const rows = [0.3, 2.15, 4, 5.7, 7.4, 9.1, 10.8, 12.5, 14.2, 15.2], out = [];
    [0, 1].forEach((side) => {
      const wins = side ? [[0.4, 2.8, 1, 3.1], [3.6, 6, 1, 3.1]] : [[3.6, 12.4, 0, 3.35], [13.2, 15.6, 1, 3.1]];
      for (let b = side ? 0 : 1; b < (side ? 2 : 5); b++) for (let i = 0; i < 3; i++) wins.push([b * 3.2 + 0.4, b * 3.2 + 2.8, 4.75 + i * 3.4, 6.85 + i * 3.4]);
      for (let c = 0; c < (side ? 6 : 10); c++) for (let r = 0; r < rows.length - 1; r++) {
        const a = [c * 1.6, c * 1.6 + 1.6, rows[r], rows[r + 1]], q = face(side, a, 0.08), xs = q.filter((_, i) => i % 2 === 0), ys = q.filter((_, i) => i % 2), x = Math.min(...xs), y = Math.min(...ys);
        const near = wins.filter((w) => w[0] < a[1] && w[1] > a[0] && w[2] < a[3] && w[3] > a[2]);
        out.push({ q, b: [x, y, Math.max(...xs) - x, Math.max(...ys) - y], t: c + r * 0.9 + (side ? 10 : 0), hole: near.length ? near.map((w) => face(side, w, 0.1)) : null });
      }
    });
    return out;
  })();
  const quad = (q, w, h, k = 1) => { const p = (i) => [q[i] * w, q[i + 1] * h], a = p(0), b = p(2), c = p(4), d = p(6), up = (l, t) => [l[0] + (t[0] - l[0]) * k, l[1] + (t[1] - l[1]) * k]; const c2 = up(b, c), d2 = up(a, d); g.moveTo(...a); g.lineTo(...b); g.lineTo(...c2); g.lineTo(...d2); g.closePath(); };
  const load = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => ok(i), () => ok(i)) : ok(i)); i.onerror = no; i.src = src; });
  const still = (id, src) => { const s = $("source", house); if (s) s.remove(); img.src = src; const free = () => { if (id === job) { cv.hidden = true; cv.width = cv.height = 0; } }; (img.decode ? img.decode() : Promise.resolve()).then(free, free); };
  async function clad(to) {
    if (to === now) return;
    now = to; const id = ++job, src = dir + to + ".webp"; let pic;
    try { pic = await load(src); if (!img.complete) await new Promise((r) => { img.addEventListener("load", r, { once: true }); img.addEventListener("error", r, { once: true }); }); } catch { if (id === job) now = ""; return; }
    if (id !== job) return;
    if (calm) return still(id, src);
    if (cv.hidden) { cv.width = pic.naturalWidth; cv.height = pic.naturalHeight; if (img.naturalWidth) g.drawImage(img, 0, 0, cv.width, cv.height); cv.hidden = false; }
    const w = cv.width, h = cv.height, t0 = performance.now(), STEP = 62, GROW = 380, end = Math.max(...PANELS.map((p) => p.t)) * STEP + GROW, left = new Set(PANELS);
    (function frame(t) {
      if (id !== job) return;
      const e = Math.max(0, t - t0);
      left.forEach((p) => {
        const k = Math.min(1, (e - p.t * STEP) / GROW); if (k <= 0) return;
        const r = 1 - Math.pow(1 - k, 3);
        g.save(); g.beginPath(); quad(p.q, w, h, r); g.clip();
        if (p.hole) { g.beginPath(); g.rect(0, 0, w, h); p.hole.forEach((o) => quad(o, w, h)); g.clip("evenodd"); }
        const x = Math.floor(p.b[0] * w), y = Math.floor(p.b[1] * h), bw = Math.min(w - x, Math.ceil(p.b[2] * w) + 1), bh = Math.min(h - y, Math.ceil(p.b[3] * h) + 1);
        g.drawImage(pic, x, y, bw, bh, x, y, bw, bh);
        if (k < 1) { g.fillStyle = `rgba(255,255,255,${0.45 * (1 - k)})`; g.fillRect(x, y, bw, bh); } else left.delete(p);
        g.restore();
      });
      if (e < end) return requestAnimationFrame(frame);
      const f = Math.min(1, (e - end) / 260); g.globalAlpha = f < 1 ? 0.22 : 1; g.drawImage(pic, 0, 0); g.globalAlpha = 1;   // settle light and reflections
      if (f < 1) requestAnimationFrame(frame); else still(id, src);
    })(t0);
  }
  // ---- the room: every surface keeps its material until another one replaces it
  const room = $("#room"), sign = $(".sign2 b"), SURF = { walls: "walls", ceiling: "ceiling", floor: "floor" };
  function lay(key, where) {
    $$(".pl", room).filter((p) => where.includes(p.dataset.s)).forEach((p) => {
      const old = $$(".skin", p), s = document.createElement("div");
      s.className = "skin in-" + key; p.append(s);
      setTimeout(() => old.forEach((o) => o.remove()), calm ? 0 : 1600);
    });
  }
  function tell(r) {
    $("#fin-b").textContent = r.dataset.b; $("#fin-t").textContent = r.dataset.t;
    const w = r.dataset.w?.split(" ").map((k) => SURF[k]);
    $("#fin-w").textContent = w ? "Goes on the " + (w.length > 1 ? w.slice(0, -1).join(", ") + " and " + w[w.length - 1] : w[0]) + "." : "";
    $("#fin-a").dataset.topic = r.value.startsWith("acp") ? "ACP panels" : r.dataset.b; $("#fin-p").dataset.open = r.dataset.p;
  }
  if (!(window.CSS && CSS.supports("width: 1cqw"))) { const fit = () => { const w = room.parentNode.clientWidth; room.parentNode.style.setProperty("--q", w / 100 + "px"); room.style.height = w * 0.86 + "px"; }; addEventListener("resize", fit); fit(); }
  let tone = "acp-silver";
  const tones = $(".tones");
  function pickOut(r) { const acp = r.value.startsWith("acp"); tones.hidden = !acp; clad(acp ? tone : r.value); tell(r); }
  function pickIn(r) { lay(r.value, r.dataset.w.split(" ")); sign.textContent = r.dataset.b; tell(r); }
  const centre = (r) => r.parentNode.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "nearest", inline: "center" });
  $$("[name=fin]").forEach((r) => r.addEventListener("change", () => { pickOut(r); centre(r); }));
  // "click" rather than "change", so tapping the same material again works after "Start again"
  $$("[name=fin2]").forEach((r) => r.addEventListener("click", () => { pickIn(r); centre(r); }));
  $$("button", tones).forEach((b) => b.addEventListener("click", () => { tone = b.dataset.c; $$("button", tones).forEach((x) => x.setAttribute("aria-pressed", String(x === b))); clad(tone); }));
  $("#bare").addEventListener("click", () => { $$(".skin", room).forEach((s) => s.remove()); sign.textContent = "Your room"; });
  let seen = false;
  $$("[name=side]").forEach((r) => r.addEventListener("change", () => {
    const inside = r.value === "in"; house.hidden = inside; room.hidden = !inside; $("#fin-out").hidden = inside; $("#fin-in").hidden = !inside;
    const cur = $(inside ? "[name=fin2]:checked" : "[name=fin]:checked");
    if (inside && !seen) { seen = true; pickIn(cur); } else tell(cur);
  }));
  onSee([house], () => pickOut($("[name=fin]:checked")), "0px 0px -35% 0px");
})();
onSee($$(".fan"), (el) => el.classList.add("in"));

// Brand filter, and the sheet that opens when a brand is tapped
(() => {
  const chips = $$(".chips button"), items = $$("#brands .tiles:not(.extra) > li"), sheet = $("#sheet");
  chips.forEach((c) => c.addEventListener("click", () => {
    const go = () => { chips.forEach((x) => x.setAttribute("aria-pressed", String(x === c))); items.forEach((li) => (li.hidden = c.dataset.k !== "all" && !li.dataset.k.split(" ").includes(c.dataset.k))); };
    if (calm || !document.startViewTransition) return go();
    items.forEach((li, i) => (li.style.viewTransitionName = "b" + i));
    document.documentElement.classList.add("sorting");
    const t = document.startViewTransition(go);
    t.finished.finally(() => { items.forEach((li) => (li.style.viewTransitionName = "")); document.documentElement.classList.remove("sorting"); });
  }));
  function show(li) {
    const full = $(".full", li).cloneNode(true), pics = $(".pics", full), n = $("b", li).textContent, box = $("#sh-pics");
    $$("img", pics).forEach((i) => { i.loading = "lazy"; i.decoding = "async"; i.src = i.dataset.src; });
    pics.remove(); box.replaceChildren(pics);
    if (pics.children.length > 1) { const t = document.createElement("div"); t.className = "track"; t.innerHTML = '<div class="rail"><i></i></div>'; box.append(t); swipe(pics); }
    $("#sh-n").textContent = n; $("#sh-t").textContent = $(".ty", li).textContent; $("#sh-b").replaceChildren(...full.childNodes);
    const topic = li.id === "p-acp" ? "ACP panels" : n; $("#sh-a").dataset.topic = topic; $("#sh-a").textContent = "Get a quote for " + n;
    if (sheet.showModal) sheet.showModal(); else sheet.setAttribute("open", ""); sheet.scrollTop = 0; pics.dispatchEvent(new Event("scroll"));
  }
  $$(".tile").forEach((b) => b.addEventListener("click", () => show(b.closest("li"))));
  $$("[data-open]").forEach((b) => b.addEventListener("click", () => show($("#p-" + b.dataset.open))));
  const free = () => setTimeout(() => sheet.open || sheet.hasAttribute("open") || $("#sh-pics").replaceChildren(), 600);   // let go of the photos
  const shut = () => { if (sheet.close) sheet.close(); else { sheet.removeAttribute("open"); free(); } };
  sheet.addEventListener("close", free);
  $("#sh-x").addEventListener("click", shut); $("#sh-a").addEventListener("click", shut);
  sheet.addEventListener("click", (e) => e.target === sheet && shut());
})();

// Phones skip drawing the long sections until they are near the screen (saves memory). Their real height is measured first, so menu jumps land exactly.
if (window.CSS && CSS.supports("content-visibility: auto") && matchMedia("(max-width: 699px)").matches) {
  const parts = $$("#brands, #customers, .dealers, .foot"); let w = 0;
  const fit = () => { if (innerWidth === w) return; w = innerWidth; parts.forEach((p) => (p.style.contentVisibility = "")); const h = parts.map((p) => { const c = getComputedStyle(p); return p.getBoundingClientRect().height - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom) - parseFloat(c.borderTopWidth) - parseFloat(c.borderBottomWidth); }); parts.forEach((p, i) => { p.style.containIntrinsicSize = "auto " + h[i] + "px"; p.style.contentVisibility = "auto"; }); };
  const go = () => (document.fonts ? document.fonts.ready.then(fit) : fit());
  if (document.readyState === "complete") go(); else addEventListener("load", go);
  addEventListener("resize", fit);
}
