#!/usr/bin/env python3
"""Generate a self-contained index.html from data/runs.json (Chart.js via CDN)."""
import json
from pathlib import Path

DATA_FILE = Path("data/runs.json")
OUT_FILE = Path("index.html")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Running Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
<style>
  :root { --bg:#f6f7f9; --card:#fff; --text:#1c2430; --muted:#6b7686; --line:#e3e7ee;
          --accent:#2563eb; --accent2:#e4572e; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#12151b; --card:#1a1f27; --text:#e8ecf2; --muted:#8c97a8; --line:#2a313c;
            --accent:#6ea0ff; --accent2:#ff8a65; }
  }
  * { box-sizing:border-box; }
  body { margin:0; font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
         background:var(--bg); color:var(--text); }
  main { max-width:1000px; margin:0 auto; padding:20px 16px 48px; }
  h1 { font-size:22px; margin:8px 0 2px; }
  .sub { color:var(--muted); margin:0 0 20px; font-size:13px; }
  .cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:16px; }
  .card, .panel { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }
  .card .label { color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.04em; }
  .card .value { font-size:26px; font-weight:650; margin-top:4px; font-variant-numeric:tabular-nums; }
  .card .unit { font-size:13px; color:var(--muted); font-weight:400; margin-left:3px; }
  .panel { margin-bottom:16px; }
  .panel h2 { font-size:15px; margin:0 0 10px; }
  .chart-box { position:relative; height:260px; }
  .scroll { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; }
  th, td { text-align:right; padding:8px 10px; border-bottom:1px solid var(--line); white-space:nowrap; }
  th:first-child, td:first-child, th:nth-child(2), td:nth-child(2) { text-align:left; }
  th { color:var(--muted); font-weight:500; font-size:12px; text-transform:uppercase; letter-spacing:.04em; }
  tr.run { cursor:pointer; }
  tr.run:hover { background:color-mix(in srgb, var(--accent) 8%, transparent); }
  tr.run td:first-child::before { content:"\25B8"; display:inline-block; width:14px; color:var(--muted); }
  tr.run.open td:first-child::before { content:"\25BE"; }
  tr.laps > td { background:color-mix(in srgb, var(--text) 3%, transparent); padding:6px 10px 12px 28px; }
  tr.laps table th, tr.laps table td { padding:4px 8px; font-size:13px; }
  tr.laps table th:first-child, tr.laps table td:first-child { text-align:right; }
  .empty { color:var(--muted); text-align:center; padding:40px 0; }
</style>
</head>
<body>
<main>
  <h1>Running Dashboard</h1>
  <p class="sub" id="sub"></p>
  <div class="cards">
    <div class="card"><div class="label">This week</div><div class="value" id="c-week">–</div></div>
    <div class="card"><div class="label">This month</div><div class="value" id="c-month">–</div></div>
    <div class="card"><div class="label">All time</div><div class="value" id="c-all">–</div></div>
    <div class="card"><div class="label">Average pace</div><div class="value" id="c-pace">–</div></div>
  </div>
  <div class="panel"><h2>Weekly mileage (last 12 weeks)</h2><div class="chart-box"><canvas id="weekly"></canvas></div></div>
  <div class="panel"><h2>Pace vs. heart rate (last 60 runs)</h2><div class="chart-box"><canvas id="pacehr"></canvas></div></div>
  <div class="panel"><h2>Recent runs</h2><div class="scroll"><table id="runs">
    <thead><tr><th>Date</th><th>Type</th><th>Distance</th><th>Time</th><th>Pace</th><th>Avg HR</th><th>Max HR</th><th>Elev</th><th>Cadence</th></tr></thead>
    <tbody></tbody></table></div></div>
</main>
<script>
const RUNS = __DATA__;
const BUILT = "__BUILT__";

const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const pad = n => String(n).padStart(2, "0");
const ymd = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
const fmtPace = s => { if (!s) return "–"; let m = Math.floor(s/60), x = Math.round(s%60); if (x === 60) { m++; x = 0; } return `${m}:${pad(x)}`; };
const fmtTime = s => { if (!s) return "–"; s = Math.round(s); const h = Math.floor(s/3600), m = Math.floor(s%3600/60), x = s%60;
                       return h ? `${h}:${pad(m)}:${pad(x)}` : `${m}:${pad(x)}`; };
const fmtKm = k => k.toFixed(k >= 100 ? 0 : 1);
const val = (v, suffix="") => (v === null || v === undefined) ? "–" : v + suffix;
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const typeLabel = t => ({running:"Run", trail_running:"Trail", treadmill_running:"Treadmill"}[t] || t || "Run");

const runs = RUNS.map(r => ({...r, date: new Date(r.start)})).sort((a, b) => b.date - a.date);

function weekStart(d) {
  const x = new Date(d.getFullYear(), d.getMonth(), d.getDate());
  x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); // Monday
  return x;
}

function summary() {
  const now = new Date(), ws = ymd(weekStart(now));
  const month = `${now.getFullYear()}-${pad(now.getMonth()+1)}`;
  let week = 0, mon = 0, all = 0, time = 0;
  for (const r of runs) {
    all += r.distance_km; time += r.duration_s || 0;
    if (ymd(weekStart(r.date)) === ws) week += r.distance_km;
    if (ymd(r.date).startsWith(month)) mon += r.distance_km;
  }
  const km = (id, v) => document.getElementById(id).innerHTML = `${fmtKm(v)}<span class="unit">km</span>`;
  km("c-week", week); km("c-month", mon); km("c-all", all);
  document.getElementById("c-pace").innerHTML = all ? `${fmtPace(time/all)}<span class="unit">/km</span>` : "–";
  document.getElementById("sub").textContent = runs.length
    ? `${runs.length} runs · latest run ${BUILT}` : `No runs yet · latest run ${BUILT}`;
}

function weeklyChart() {
  const start = weekStart(new Date()), keys = [], labels = [];
  for (let i = 11; i >= 0; i--) {
    const d = new Date(start); d.setDate(d.getDate() - 7*i);
    keys.push(ymd(d)); labels.push(d.toLocaleDateString(undefined, {month:"short", day:"numeric"}));
  }
  const totals = Object.fromEntries(keys.map(k => [k, 0]));
  for (const r of runs) { const k = ymd(weekStart(r.date)); if (k in totals) totals[k] += r.distance_km; }
  new Chart(document.getElementById("weekly"), {
    type: "bar",
    data: { labels, datasets: [{ label: "km", data: keys.map(k => +totals[k].toFixed(1)),
            backgroundColor: css("--accent"), borderRadius: 4 }] },
    options: { responsive:true, maintainAspectRatio:false,
      plugins:{ legend:{display:false}, tooltip:{callbacks:{title:i => "Week of " + i[0].label, label:c => `${c.parsed.y} km`}} },
      scales:{ y:{ beginAtZero:true, title:{display:true, text:"km"}, grid:{color:css("--line")}, ticks:{color:css("--muted")} },
               x:{ grid:{display:false}, ticks:{color:css("--muted")} } } }
  });
}

function paceHrChart() {
  const pts = runs.filter(r => r.avg_pace_s_per_km).slice(0, 60).reverse();
  new Chart(document.getElementById("pacehr"), {
    type: "line",
    data: { labels: pts.map(r => r.date.toLocaleDateString(undefined, {month:"short", day:"numeric"})),
      datasets: [
        { label:"Pace (min/km)", data: pts.map(r => r.avg_pace_s_per_km), yAxisID:"yPace",
          borderColor: css("--accent"), backgroundColor: css("--accent"), tension:.25, pointRadius:3 },
        { label:"Avg HR (bpm)", data: pts.map(r => r.avg_hr), yAxisID:"yHr",
          borderColor: css("--accent2"), backgroundColor: css("--accent2"), tension:.25, pointRadius:3, spanGaps:true }
      ] },
    options: { responsive:true, maintainAspectRatio:false, interaction:{mode:"index", intersect:false},
      plugins:{ legend:{labels:{color:css("--muted")}},
        tooltip:{callbacks:{label:c => c.dataset.yAxisID === "yPace" ? `Pace ${fmtPace(c.parsed.y)}/km` : `Avg HR ${c.parsed.y} bpm`}} },
      scales:{
        yPace:{ position:"left", reverse:true, title:{display:true, text:"pace (min/km) – faster is up"},
                ticks:{color:css("--muted"), callback:v => fmtPace(v)}, grid:{color:css("--line")} },
        yHr:{ position:"right", title:{display:true, text:"avg HR (bpm)"}, ticks:{color:css("--muted")}, grid:{drawOnChartArea:false} },
        x:{ ticks:{color:css("--muted"), maxTicksLimit:10}, grid:{display:false} } } }
  });
}

function table() {
  const body = document.querySelector("#runs tbody");
  if (!runs.length) { body.innerHTML = `<tr><td colspan="9" class="empty">No runs synced yet.</td></tr>`; return; }
  for (const r of runs.slice(0, 25)) {
    const tr = document.createElement("tr"); tr.className = "run";
    tr.innerHTML = `<td>${esc(r.date.toLocaleDateString(undefined,{weekday:"short", month:"short", day:"numeric", year:"numeric"}))}</td>
      <td>${esc(typeLabel(r.type))}</td><td>${r.distance_km.toFixed(2)} km</td><td>${fmtTime(r.duration_s)}</td>
      <td>${fmtPace(r.avg_pace_s_per_km)}/km</td><td>${val(r.avg_hr)}</td><td>${val(r.max_hr)}</td>
      <td>${val(r.elevation_gain_m, " m")}</td><td>${val(r.cadence_spm)}</td>`;
    body.appendChild(tr);
    let detail = null;
    tr.addEventListener("click", () => {
      if (detail) { detail.remove(); detail = null; tr.classList.remove("open"); return; }
      tr.classList.add("open");
      detail = document.createElement("tr"); detail.className = "laps";
      const rows = (r.laps || []).map(l => `<tr><td>${l.lap}</td><td>${l.distance_km.toFixed(2)} km</td><td>${fmtTime(l.duration_s)}</td>
        <td>${fmtPace(l.pace_s_per_km)}/km</td><td>${val(l.avg_hr)}</td><td>${val(l.max_hr)}</td>
        <td>${val(l.elevation_gain_m, " m")}</td><td>${val(l.cadence_spm)}</td></tr>`).join("");
      detail.innerHTML = `<td colspan="9">` + (rows
        ? `<table><thead><tr><th>Lap</th><th>Dist</th><th>Time</th><th>Pace</th><th>Avg HR</th><th>Max HR</th><th>Elev</th><th>Cadence</th></tr></thead><tbody>${rows}</tbody></table>`
        : `<span class="empty">No lap data for this run.</span>`) + `</td>`;
      tr.after(detail);
    });
  }
}

summary(); weeklyChart(); paceHrChart(); table();
</script>
</body>
</html>
"""


def main() -> None:
    runs = []
    if DATA_FILE.exists() and DATA_FILE.read_text(encoding="utf-8").strip():
        runs = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    # Keep the page small: the table shows 25 runs, charts need <=60 runs of
    # summary data, and totals need every run, so strip laps beyond the latest 25.
    slim = [r if i < 25 else {**r, "laps": []} for i, r in enumerate(runs)]
    payload = json.dumps(slim, separators=(",", ":")).replace("</", "<\\/")
    latest = max((r["start"] for r in runs), default="")
    built = latest.replace("T", " ")[:16] if latest else "none"
    html = TEMPLATE.replace("__DATA__", payload).replace("__BUILT__", built)
    OUT_FILE.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_FILE} with {len(runs)} runs.")


if __name__ == "__main__":
    main()
