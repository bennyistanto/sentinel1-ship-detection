// The web map: reads data/scenes.json (written by tools/site.py), opens on the newest scene, and lets the reader move
// through the history by arrows, calendar, chart or table. It checks for a newer scene every 10 minutes.
import * as maplibregl from "https://unpkg.com/maplibre-gl@6.21.0/dist/maplibre-gl.mjs";

const DATA = "data/";
const BASEMAP = "https://tiles.openfreemap.org/styles/positron";
// seconds between checks for a newer scene; ?check=N in the URL changes it (for testing)
const CHECK_EVERY_MS = (+new URLSearchParams(location.search).get("check") || 600) * 1000;
const CHART_MAX = 40;  // the chart shows the newest 40 scenes; the calendar and the table reach all of them
const COLOR = { descending: "#257de0", ascending: "#f47230" };
const $ = (id) => document.getElementById(id);

let meta = null, scenes = [], cur = -1, calMonth = null;

const dt = (s) => new Date(s.datetime);
const key = (s) => s.datetime.slice(0, 10);   // the URL names a scene by its date (UTC)
const fmtDate = (d) => d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
const fmtTime = (d, tz) => d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: tz });

async function load() {
  const r = await fetch(DATA + "scenes.json", { cache: "no-cache" });
  if (!r.ok) throw new Error(`scenes.json: HTTP ${r.status}`);
  return r.json();
}

// ---- map -------------------------------------------------------------------------------------------------------
const map = new maplibregl.Map({
  container: "map", style: BASEMAP, bounds: [[100.25, 2.35], [101.15, 3.0]], fitBoundsOptions: { padding: 30 },
  attributionControl: { compact: false, customAttribution: "Contains modified Copernicus Sentinel data" },
});
map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-right");

function addLayers() {
  const [w, s, e, n] = meta.box;
  const firstSymbol = map.getStyle().layers.find((l) => l.type === "symbol")?.id;
  map.addSource("box", { type: "geojson", data: { type: "Feature", geometry: { type: "Polygon",
    coordinates: [[[w, s], [e, s], [e, n], [w, n], [w, s]]] } } });
  map.addLayer({ id: "box", type: "line", source: "box", paint: { "line-color": "#191919", "line-width": 1.5, "line-dasharray": [3, 2] } });
  map.addSource("pts", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
  map.addLayer({ id: "pts", type: "circle", source: "pts", filter: ["==", ["get", "recurring"], 0], paint: {
    "circle-color": "#00b894", "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 3.5, 12, 6],
    "circle-stroke-color": "#ffffff", "circle-stroke-width": 1.5 } });
  map.addLayer({ id: "rec", type: "circle", source: "pts", filter: ["==", ["get", "recurring"], 1], paint: {
    "circle-color": "#ffffff", "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 4.5, 12, 7.5],
    "circle-stroke-color": "#6a4ce2", "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 8, 2.5, 12, 3.5] } });
  for (const id of ["pts", "rec"]) {
    map.on("click", id, (e) => popup(e.features[0], e.lngLat));
    map.on("mouseenter", id, () => (map.getCanvas().style.cursor = "pointer"));
    map.on("mouseleave", id, () => (map.getCanvas().style.cursor = ""));
  }
  map._firstSymbol = firstSymbol;
}

function setImage(s) {
  if (map.getLayer("img")) map.removeLayer("img");
  if (map.getSource("img")) map.removeSource("img");
  if (!s.image) return;
  map.addSource("img", { type: "image", url: DATA + s.image.url, coordinates: s.image.coordinates });
  map.addLayer({ id: "img", type: "raster", source: "img", layout: { visibility: $("show-image").checked ? "visible" : "none" },
    paint: { "raster-opacity": $("opacity").value / 100, "raster-fade-duration": 0 } }, map._firstSymbol);
}

async function setPoints(s) {
  let fc = { type: "FeatureCollection", features: [] };
  if (s.status === "processed") {
    const r = await fetch(`${DATA}points/${s.scene}.geojson`);
    if (r.ok) fc = await r.json();
  }
  if (scenes[cur] === s) map.getSource("pts").setData(fc);
}

function popup(f, lngLat) {
  const p = f.properties, s = scenes[cur];
  const [lon, lat] = f.geometry.coordinates;
  const seen = s.window > 0
    ? `${p.recur_scenes} of ${s.window + 1} ${s.orbit_state} scenes (recurring from ${s.need})`
    : `no earlier ${s.orbit_state} scene to compare`;
  new maplibregl.Popup({ closeButton: true, maxWidth: "280px" }).setLngLat(lngLat).setHTML(
    `<b>Point ${p.id}${p.recurring ? ", recurring place" : ""}</b><table>
     <tr><td>Position</td><td>${lat.toFixed(4)} N, ${lon.toFixed(4)} E</td></tr>
     <tr><td>Peak VV</td><td>${p.peak_vv_db} dB</td></tr><tr><td>Peak VH</td><td>${p.peak_vh_db} dB</td></tr>
     <tr><td>Max z</td><td>${p.max_z}</td></tr><tr><td>A point within ${meta.rule.radius_m} m in</td><td>${seen}</td></tr></table>`
  ).addTo(map);
}

// ---- selection -------------------------------------------------------------------------------------------------
function select(i, { push = true } = {}) {
  if (i < 0 || i >= scenes.length) return;
  cur = i;
  const s = scenes[i], d = dt(s);
  $("date").textContent = fmtDate(d);
  $("time").textContent = `${fmtTime(d, "UTC")} UTC, ${fmtTime(d, "Asia/Jakarta")} WIB`;
  $("facts").innerHTML = `
    <div><b>${s.points}</b><span>points</span></div>
    <div><b>${s.recurring}</b><span>recurring places</span></div>
    <div><b><i class="sw ${s.orbit_state === "ascending" ? "asc" : "desc"}"></i> ${s.orbit_state}</b><span>pass, relative orbit ${s.relative_orbit}</span></div>
    <div><b>${i + 1} / ${scenes.length}</b><span>scene in the history</span></div>`;
  const notes = [];
  if (s.status !== "processed") notes.push(`Not processed: ${s.status}.`);
  if (!s.image && s.status === "processed") notes.push("No radar image is kept for this scene: points only.");
  if (s.status === "processed" && s.window < (meta.rule.min_scenes - 1))
    notes.push(`Only ${s.window} earlier ${s.orbit_state} scene(s) to compare with, so no place can be recurring yet.`);
  $("note").hidden = !notes.length;
  $("note").textContent = notes.join(" ");
  $("prev").disabled = i === 0;
  $("next").disabled = i === scenes.length - 1;
  $("newest").hidden = i === scenes.length - 1;
  if (map.getSource("pts")) { setImage(s); setPoints(s); }
  calMonth = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), 1));
  drawCalendar(); drawChart(); markTable();
  if (push) history.replaceState(null, "", "#" + key(s));
}

function fromHash() {
  const k = location.hash.slice(1);
  const i = scenes.findIndex((s) => key(s) === k || s.scene === k);
  return i >= 0 ? i : scenes.length - 1;
}

// ---- calendar --------------------------------------------------------------------------------------------------
function drawCalendar() {
  const y = calMonth.getUTCFullYear(), m = calMonth.getUTCMonth();
  $("cal-title").textContent = calMonth.toLocaleDateString("en-GB", { month: "long", year: "numeric", timeZone: "UTC" });
  const byDay = new Map();
  scenes.forEach((s, i) => { const k = key(s); byDay.set(k, [...(byDay.get(k) || []), i]); });
  const cells = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"].map((d) => `<div class="dow">${d}</div>`);
  const lead = (new Date(Date.UTC(y, m, 1)).getUTCDay() + 6) % 7;
  for (let k = 0; k < lead; k++) cells.push("<div></div>");
  const days = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
  for (let d = 1; d <= days; d++) {
    const k = `${y}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    const hits = byDay.get(k);
    if (!hits) { cells.push(`<div class="day">${d}</div>`); continue; }
    const sel = hits.includes(cur) ? " sel" : "";
    const label = hits.map((i) => `${scenes[i].orbit_state} pass, ${scenes[i].points} points`).join("; ");
    cells.push(`<button type="button" class="day${sel}" data-i="${hits[0]}" aria-label="${k}: ${label}" title="${label}">${d}
      <span class="marks">${hits.map((i) => `<i style="background:${COLOR[scenes[i].orbit_state]}"></i>`).join("")}</span></button>`);
  }
  $("cal").innerHTML = cells.join("");
  $("cal").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => select(+b.dataset.i)));
  const first = dt(scenes[0]), last = dt(scenes[scenes.length - 1]);
  $("cal-prev").disabled = y * 12 + m <= first.getUTCFullYear() * 12 + first.getUTCMonth();
  $("cal-next").disabled = y * 12 + m >= last.getUTCFullYear() * 12 + last.getUTCMonth();
}
function moveMonth(step) {
  calMonth = new Date(Date.UTC(calMonth.getUTCFullYear(), calMonth.getUTCMonth() + step, 1));
  drawCalendar();
}

// ---- chart: points per scene, one column per scene, colored by pass direction -----------------------------------
function niceMax(v) {
  const step = v <= 50 ? 10 : v <= 100 ? 25 : v <= 250 ? 50 : 100;
  return Math.max(step, Math.ceil(v / step) * step);
}
function drawChart() {
  const first = Math.max(0, scenes.length - CHART_MAX), shown = scenes.slice(first);
  const W = 300, H = 120, L = 28, B = 18, T = 6, plotW = W - L - 4, plotH = H - B - T;
  const max = niceMax(Math.max(...shown.map((s) => s.points), 1));
  const band = plotW / shown.length, bw = Math.min(24, Math.max(3, band - 2));
  const y = (v) => T + plotH - (v / max) * plotH;
  const ticks = [0, max / 2, max];
  let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Points per scene, newest ${shown.length} scenes">
    <g class="grid">${ticks.map((t) => `<line x1="${L}" x2="${W - 4}" y1="${y(t)}" y2="${y(t)}"/><text x="${L - 4}" y="${y(t) + 3}" text-anchor="end">${t}</text>`).join("")}</g>`;
  shown.forEach((s, j) => {
    const i = first + j, x = L + j * band + (band - bw) / 2, top = y(s.points), h = T + plotH - top;
    const r = Math.min(4, bw / 2, h);
    const path = h > 0
      ? `M${x},${T + plotH} V${top + r} Q${x},${top} ${x + r},${top} H${x + bw - r} Q${x + bw},${top} ${x + bw},${top + r} V${T + plotH} Z`
      : "";
    svg += `<g class="bar" tabindex="0" data-i="${i}" role="button" aria-label="${fmtDate(dt(s))}, ${s.orbit_state}, ${s.points} points, ${s.recurring} recurring">
      <rect class="hit" x="${L + j * band}" y="${T}" width="${band}" height="${plotH}" fill="transparent"/>
      <path d="${path}" fill="${COLOR[s.orbit_state]}" opacity="${i === cur ? 1 : 0.55}"/>
      ${i === cur ? `<path d="M${x + bw / 2 - 4},${H - 2} l4,-6 l4,6 Z" fill="#191919"/>` : ""}</g>`;
  });
  const d0 = dt(shown[0]), d1 = dt(shown[shown.length - 1]);
  svg += `<text x="${L}" y="${H - 9}">${fmtDate(d0)}</text><text x="${W - 4}" y="${H - 9}" text-anchor="end">${fmtDate(d1)}</text></svg>`;
  $("chart").innerHTML = svg;
  $("chart").querySelectorAll(".bar").forEach((g) => {
    const i = +g.dataset.i, s = scenes[i];
    g.addEventListener("click", () => select(i));
    g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(i); } });
    g.addEventListener("mousemove", (e) => tip(e.clientX, e.clientY, s));
    g.addEventListener("mouseleave", () => ($("tip").hidden = true));
  });
}
function tip(x, y, s) {
  const t = $("tip");
  t.innerHTML = `<b>${fmtDate(dt(s))}</b> ${s.orbit_state}<br>${s.points} points, ${s.recurring} recurring`;
  t.hidden = false;
  t.style.left = `${x + 12}px`;
  t.style.top = `${y - 36}px`;
}

// ---- table view ------------------------------------------------------------------------------------------------
function drawTable() {
  $("table").tBodies[0].innerHTML = scenes.map((s, i) => `<tr data-i="${i}"><td>${key(s)}</td><td>${s.orbit_state}</td>
    <td>${s.points}</td><td>${s.recurring}</td><td>${s.image ? "yes" : "no"}</td></tr>`).reverse().join("");
  $("table").querySelectorAll("tbody tr").forEach((tr) => tr.addEventListener("click", () => select(+tr.dataset.i)));
}
function markTable() {
  $("table").querySelectorAll("tbody tr").forEach((tr) => tr.classList.toggle("sel", +tr.dataset.i === cur));
}

// ---- newer data ------------------------------------------------------------------------------------------------
async function checkForNew() {
  try {
    const m = await load();
    const newest = m.scenes[m.scenes.length - 1];
    if (newest.scene === scenes[scenes.length - 1].scene && m.scenes.length === scenes.length) return;
    const curScene = scenes[cur].scene;
    meta = m; scenes = m.scenes;
    cur = scenes.findIndex((s) => s.scene === curScene);
    describe(); drawTable(); select(cur, { push: false });
    $("update-text").textContent = `New scene: ${fmtDate(dt(newest))}, ${newest.points} points.`;
    $("update").hidden = false;
  } catch (e) { /* offline or not yet published: try again later */ }
}

// ---- start -----------------------------------------------------------------------------------------------------
function describe() {
  const r = meta.rule;
  $("rule").textContent = `A recurring place has a point within ${r.radius_m} m in at least ${r.min_scenes} scenes of the same pass ` +
    `direction, and in at least half of them, among this scene and up to ${r.window} earlier ones. It is more likely a fixed ` +
    `structure or an anchorage than a moving ship.`;
  const g = new Date(meta.generated);
  $("built").textContent = `Data built ${fmtDate(g)} ${fmtTime(g, "UTC")} UTC. Newest scene ${fmtDate(dt(scenes[scenes.length - 1]))}.`;
  $("years").textContent = [...new Set(scenes.map((s) => dt(s).getUTCFullYear()))].join(", ");
}

async function start() {
  meta = await load();
  scenes = meta.scenes;
  describe(); drawTable();
  select(fromHash(), { push: false });
  const ready = () => { addLayers(); setImage(scenes[cur]); setPoints(scenes[cur]); };
  map.loaded() ? ready() : map.once("load", ready);
  $("prev").onclick = () => select(cur - 1);
  $("next").onclick = () => select(cur + 1);
  $("newest").onclick = () => select(scenes.length - 1);
  $("cal-prev").onclick = () => moveMonth(-1);
  $("cal-next").onclick = () => moveMonth(1);
  $("update-go").onclick = () => { $("update").hidden = true; select(scenes.length - 1); };
  $("show-image").onchange = (e) => map.getLayer("img") && map.setLayoutProperty("img", "visibility", e.target.checked ? "visible" : "none");
  $("opacity").oninput = (e) => map.getLayer("img") && map.setPaintProperty("img", "raster-opacity", e.target.value / 100);
  $("show-points").onchange = (e) => ["pts", "rec"].forEach((id) => map.getLayer(id) && map.setLayoutProperty(id, "visibility", e.target.checked ? "visible" : "none"));
  addEventListener("hashchange", () => select(fromHash(), { push: false }));
  addEventListener("keydown", (e) => {
    if (e.target.closest("input, textarea, select")) return;
    if (e.key === "ArrowLeft") select(cur - 1);
    if (e.key === "ArrowRight") select(cur + 1);
  });
  setInterval(checkForNew, CHECK_EVERY_MS);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) checkForNew(); });
}

start().catch((e) => {
  $("date").textContent = "No data";
  $("time").textContent = String(e.message || e);
});
