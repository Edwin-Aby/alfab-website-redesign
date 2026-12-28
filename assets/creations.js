// The building: floors rise (construction), steel goes on (fabrication), panels clad it (facade), lights come on (interiors).
// Four ready-made pictures (build/tower.py) sit on top of each other and are uncovered floor by floor. The crane is a light drawing through the same 3D camera.
(() => {
  const box = $("#building"), rise = $(".rise"), steps = $(".steps"), svg = $("svg", box);
  // Where each floor's top edge sits in the picture (left end, near corner, right end), out of 320 x 340
  const FLOORS = [[[122.2,316.7],[221.1,320.7],[246.7,316.4]],[[122.2,295.6],[221.1,297.5],[246.7,295.4]],[[122.2,274.5],[221.1,274.2],[246.7,274.5]],[[122.2,253.4],[221.1,250.9],[246.7,253.5]],[[122.2,232.3],[221.1,227.7],[246.7,232.6]],[[122.2,211.2],[221.1,204.4],[246.7,211.6]],[[122.2,190.1],[221.1,181.1],[246.7,190.7]],[[122.2,169.0],[221.1,157.9],[246.7,169.7]],[[122.2,147.9],[221.1,134.6],[246.7,148.8]],[[122.2,126.8],[221.1,111.4],[246.7,127.8]],[[122.2,105.7],[221.1,88.1],[246.7,106.9]]];
  const RAIL = [[136, 48.3], [205, 32]];   // the trolley's run under the jib
  const crane = add(svg, "g", { class: "cr" }), path = (d, stroke, w, fill = "none") => add(crane, "path", { d, stroke, "stroke-width": w, fill });
  path("M111.5 319.4L111.5 59.5M114.6 320.6L121.1 306.7L114.6 293.9L121.1 280.5L114.6 267.2L121.1 254.2L114.6 240.4L121.1 228.0L114.6 213.7L121.1 201.7L114.6 187.0L121.1 175.5L114.6 160.2L121.1 149.2L114.6 133.5L121.1 123.0L114.6 106.8L121.1 96.7L114.6 80.1L121.1 70.5L114.6 53.3M72.8 68.4L279.0 21.3", "#a8721c", 0.7);
  path("M104.8 320.2L114.6 307.2L104.8 293.7L114.6 280.5L104.8 267.3L114.6 253.8L104.8 240.8L114.6 227.1L104.8 214.3L114.6 200.3L104.8 187.9L114.6 173.6L104.8 161.4L114.6 146.9L104.8 135.0L114.6 120.2L104.8 108.5L114.6 93.4L104.8 82.1L114.6 66.7L104.8 55.6M114.6 53.3L127.7 40.4L134.6 48.7L148.0 36.0L155.4 43.8L169.2 31.4L177.2 38.7L191.3 26.5L200.0 33.4L214.4 21.5L223.8 27.8L238.5 16.2L248.7 22.0L263.8 10.7L274.8 15.9", "#c98a22", 0.7);
  path("M113.0 56.5L113.0 19.7M113.0 19.7L223.7 19.3M113.0 19.7L74.0 65.5", "#7a6a50", 0.7);
  path("M104.8 320.2L104.8 55.6M114.6 320.6L114.6 53.3M121.1 319.8L121.1 57.3M65.8 64.7L274.8 15.9M113.0 43.6L270.0 9.5", "#e3a02c", 1.3);
  path("M66.7 77.5L79.9 74.6L79.9 59.6L66.7 62.8Z", "none", 0, "#8f9497");
  path("M114.6 67.6L124.5 65.5L124.5 52.3L114.6 54.6Z", "none", 0, "#e3a02c");
  const trolley = add(crane, "g", { class: "trolley" });
  add(trolley, "rect", { x: 132.5, y: 47.6, width: 7, height: 2.6, class: "lift" });
  const cable = add(trolley, "rect", { x: 135.6, y: 49, width: 0.8, height: 1, class: "cable" }), load = add(trolley, "g", { class: "load" });
  add(load, "path", { d: "M136 49L128.5 54.5H143.5Z", class: "sling" }); add(load, "rect", { x: 126, y: 54.5, width: 20, height: 4.2, class: "slab" }); add(load, "rect", { x: 126, y: 54.5, width: 20, height: 1.1, class: "slab-top" });
  // Uncover a picture up to a floor. The last step shows all of it, roof included.
  const pc = (x, y) => (x / 3.2).toFixed(2) + "% " + (y / 3.4).toFixed(2) + "%";
  const cut = (n) => { const [a, b, c] = n > 10 ? [[122, 0], [221, 0], [247, 0]] : FLOORS[n], l = Math.min(a[1], 285), r = Math.min(c[1], 285); return `polygon(0 100%, 0 ${pc(0, l).split(" ")[1]}, ${pc(a[0] - 4, l)}, ${pc(a[0], a[1])}, ${pc(b[0], b[1])}, ${pc(c[0], c[1])}, ${pc(c[0] + 5, r)}, 100% ${pc(0, r).split(" ")[1]}, 100% 100%)`; };
  const layers = [["frame", 0.1, 0.075, 0], ["steel", 1.08, 0.058, -1], ["done", 2.08, 0.068, -1], ["night", 3, 0, -1]].map(([k, from, step, low], i) => { const el = document.createElement("div"); el.className = "ly " + k; box.insertBefore(el, svg); return { k, from, step, low, el, at: null }; });
  // The first picture loads when the section is near, the others once the visitor scrolls
  const get = ({ k, el }) => { const f = "assets/tower/", q = 'media="(max-width: 699px)"'; el.innerHTML = `<picture><source ${q} type="image/avif" srcset="${f}s/${k}.avif"><source type="image/avif" srcset="${f}${k}.avif"><source ${q} srcset="${f}s/${k}.webp"><img src="${f}${k}.webp" alt="" decoding="async"></picture>`; };
  const near = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { near.disconnect(); get(layers[0]); const rest = () => layers.slice(1).forEach(get); if (scrollY > 40) rest(); else addEventListener("scroll", rest, { passive: true, once: true }); } }, { rootMargin: "900px" }); near.observe(rise);
  function draw() {
    const r = steps.getBoundingClientRect(), wide = innerWidth >= 960;
    const now = Math.max(0, Math.min(4, ((innerHeight * (wide ? 0.62 : 0.86) - r.top) / r.height) * 4));
    layers.forEach((l, i) => {
      const n = !l.step ? (now >= l.from + 0.05 ? 11 : -1) : now < l.from ? l.low : Math.min(11, Math.floor((now - l.from) / l.step) + 1);
      if (n === l.at) return;
      l.at = n; l.el.classList.toggle("on", n >= 0);
      if (l.step) l.el.style.clipPath = n > 10 ? cut(11) : cut(Math.max(0, n));
      for (let j = 0; j < i; j++) layers[j].el.classList.toggle("off", layers.slice(j + 1).some((u) => u.at === 11));   // a covered picture is not drawn
    });
    // The load hangs just above the highest finished floor, and clear of the roof steel
    const top = layers[0].at, drop = layers[1].at > 6 || layers[2].at >= 0 ? 6 : top > 10 ? 18 : Math.min(150, FLOORS[top][1][1] - RAIL[1][1] - 34);
    cable.style.transform = `scaleY(${drop + 1})`; load.style.transform = `translateY(${drop}px)`;
    crane.classList.toggle("gone", now >= 2.05); rise.classList.toggle("night", now >= 3);
  }
  let tick = false;
  const ask = () => { if (!tick) { tick = true; requestAnimationFrame(() => { tick = false; draw(); }); } };
  addEventListener("scroll", ask, { passive: true }); addEventListener("resize", ask); draw();
})();

// Project finder
(() => {
  const all = $$(".pj"), q = $("#q"), chips = $$(".chips button"), more = $(".more"), found = $(".found"), FIRST = 8;
  let kind = "all", open = false;
  const text = new Map(all.map((d) => [d, d.textContent.toLowerCase()]));
  function show(animate) {
    const words = q.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const hits = all.filter((d) => (kind === "all" || d.dataset.k === kind) && words.every((w) => text.get(d).includes(w)));
    const cut = open || words.length ? hits.length : Math.min(FIRST, hits.length);
    all.forEach((d) => { d.hidden = true; d.classList.remove("in"); });
    if (animate) void $(".list").offsetWidth;
    hits.slice(0, cut).forEach((d, i) => { d.hidden = false; if (animate) { d.style.setProperty("--n", Math.min(i, 14)); d.classList.add("in"); } });
    more.hidden = cut >= hits.length; more.textContent = `Show all ${hits.length} projects`;
    found.textContent = !hits.length ? "No project matches that. Try a place such as Thrissur or Kakkanad." : cut < hits.length ? `Newest ${cut} of ${hits.length}` : `${hits.length} ${hits.length === 1 ? "project" : "projects"}, newest first`;
  }
  q.addEventListener("input", () => show(false));
  chips.forEach((c) => c.addEventListener("click", () => { kind = c.dataset.k; open = false; chips.forEach((x) => x.setAttribute("aria-pressed", String(x === c))); show(true); }));
  more.addEventListener("click", () => { open = true; show(true); });
  show(false);
})();
