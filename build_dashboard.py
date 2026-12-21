#!/usr/bin/env python3
"""Generate a polished, self-contained blue-themed running dashboard."""
import json
from pathlib import Path

DATA_FILE = Path("data/runs.json")
OUT_FILE = Path("index.html")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0b1220">
<title>Running Analytics</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
<style>
:root {
  color-scheme: dark;
  --bg:#0b1220; --surface:#111c2e; --surface-2:#17243a; --surface-3:#1d2d47;
  --text:#edf4ff; --muted:#91a4bf; --line:#263955;
  --blue:#4da3ff; --blue-bright:#75b8ff; --cyan:#49d4e8;
  --orange:#ffad66; --green:#51d6a2; --shadow:0 14px 36px rgba(0,0,0,.22);
}
* { box-sizing:border-box; }
body {
  margin:0; color:var(--text); background:
    radial-gradient(ellipse at 12% -10%, rgba(43,119,210,.20), transparent 38%),
    radial-gradient(ellipse at 100% 0%, rgba(38,190,218,.08), transparent 30%), var(--bg);
  font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
}
main { width:min(1180px,100%); margin:0 auto; padding:34px 24px 64px; }
header { display:flex; align-items:flex-start; justify-content:space-between; gap:20px; margin-bottom:25px; }
.eyebrow { color:var(--blue-bright); font-size:11px; font-weight:750; letter-spacing:.16em; text-transform:uppercase; }
h1 { margin:5px 0 3px; font-size:clamp(27px,4vw,36px); line-height:1.15; letter-spacing:-.04em; }
.sub { margin:0; color:var(--muted); font-size:13px; }
.sync-pill { display:inline-flex; align-items:center; gap:8px; padding:8px 12px; border:1px solid rgba(81,214,162,.25); border-radius:999px; background:rgba(81,214,162,.08); color:#8ce8c2; font-size:11px; font-weight:700; white-space:nowrap; }
.sync-dot { width:7px; height:7px; border-radius:50%; background:var(--green); box-shadow:0 0 12px rgba(81,214,162,.65); }
.section-title { display:flex; align-items:center; justify-content:space-between; gap:12px; margin:28px 0 12px; }
.section-title h2 { margin:0; font-size:15px; letter-spacing:-.01em; }
.section-note { color:var(--muted); font-size:12px; }
.cards { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:13px; }
.card,.panel,.race-card { background:linear-gradient(145deg,rgba(23,36,58,.98),rgba(17,28,46,.98)); border:1px solid var(--line); border-radius:16px; box-shadow:var(--shadow); }
.card { padding:17px 18px; min-height:112px; position:relative; overflow:hidden; }
.card:after { content:""; position:absolute; width:95px; height:95px; right:-34px; top:-38px; border-radius:50%; background:rgba(77,163,255,.07); }
.label { color:var(--muted); font-size:10px; text-transform:uppercase; letter-spacing:.12em; font-weight:750; }
.value { margin-top:9px; font-size:clamp(25px,3vw,31px); font-weight:760; letter-spacing:-.04em; font-variant-numeric:tabular-nums; }
.unit { color:var(--muted); font-size:12px; font-weight:550; margin-left:5px; letter-spacing:0; }
.races { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:13px; }
.race-card { padding:17px 18px; position:relative; overflow:hidden; }
.race-card.next { border-color:rgba(77,163,255,.65); background:linear-gradient(145deg,rgba(28,66,108,.72),rgba(17,28,46,.98)); }
.race-top { display:flex; justify-content:space-between; align-items:center; gap:8px; }
.race-tag { color:var(--blue-bright); font-size:10px; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
.race-date { color:var(--muted); font-size:12px; margin-top:3px; }
.race-days { margin-top:14px; font-size:29px; line-height:1.1; font-weight:800; letter-spacing:-.04em; color:var(--blue-bright); font-variant-numeric:tabular-nums; }
.race-days small { font-size:12px; font-weight:600; color:var(--muted); letter-spacing:0; }
.race-status { color:var(--muted); font-size:11px; margin-top:7px; }
.panel { padding:18px; min-width:0; }
.panel h2 { margin:0 0 14px; font-size:14px; }
.chart-grid { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
.chart-box { position:relative; height:270px; }
.chart-controls { display:flex; gap:6px; }
.chip { appearance:none; border:1px solid var(--line); color:var(--muted); background:var(--surface-2); padding:5px 10px; border-radius:999px; font:inherit; font-size:11px; cursor:pointer; }
.chip:hover,.chip.active { color:var(--text); border-color:var(--blue); background:rgba(77,163,255,.13); }
.toolbar { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; margin-bottom:12px; }
.run-count { color:var(--muted); font-size:12px; }
.scroll { overflow-x:auto; }
table { width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; min-width:760px; }
th,td { text-align:right; padding:11px 10px; border-bottom:1px solid rgba(38,57,85,.75); white-space:nowrap; }
th:first-child,td:first-child,th:nth-child(2),td:nth-child(2) { text-align:left; }
th { color:var(--muted); font-size:10px; text-transform:uppercase; letter-spacing:.10em; font-weight:750; }
tr.run { cursor:pointer; transition:background .15s ease; }
tr.run:hover { background:rgba(77,163,255,.08); }
tr.run td:first-child:before { content:"›"; display:inline-block; width:17px; color:var(--blue-bright); font-size:17px; line-height:10px; }
tr.run.open td:first-child:before { content:"⌄"; }
.type-pill { display:inline-block; padding:3px 8px; border-radius:999px; color:#9ccaff; background:rgba(77,163,255,.12); font-size:10px; font-weight:700; }
tr.laps>td { background:rgba(4,11,22,.35); padding:10px 12px 14px 28px; }
tr.laps table { min-width:680px; }
tr.laps table th,tr.laps table td { padding:7px 8px; font-size:11px; }
.empty { color:var(--muted); text-align:center; padding:36px 0; }
footer { margin-top:22px; text-align:center; color:#647995; font-size:11px; }
.block-note { color:var(--muted); font-size:11px; margin-top:5px; }
.calendar-head { display:flex; align-items:center; gap:9px; }
.calendar-head strong { min-width:125px; text-align:center; font-size:13px; }
.calendar-nav { border:1px solid var(--line); background:var(--surface-2); color:var(--text); border-radius:8px; padding:5px 10px; cursor:pointer; }
.calendar-grid { display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap:5px; }
.calendar-weekday { text-align:center; color:var(--muted); font-size:10px; padding:7px 0; font-weight:700; }
.calendar-day { min-height:62px; border:1px solid transparent; border-radius:9px; background:rgba(23,36,58,.65); color:var(--text); padding:7px 4px; text-align:center; cursor:pointer; font:inherit; }
.calendar-day:hover { border-color:var(--blue); background:rgba(77,163,255,.12); }
.calendar-day.muted { opacity:.28; cursor:default; }
.calendar-day.today { border-color:var(--blue); }
.calendar-day.has-run { background:rgba(73,212,232,.12); border-color:rgba(73,212,232,.35); }
.calendar-day .day-num { display:block; font-size:12px; }
.calendar-day .day-runs { display:block; color:var(--cyan); font-size:9px; font-weight:750; margin-top:5px; }
.calendar-detail { min-height:42px; margin-top:12px; padding:10px 12px; border-radius:9px; background:rgba(4,11,22,.28); color:var(--muted); font-size:12px; }
.calendar-detail strong { color:var(--text); }
.calendar-run { display:flex; width:100%; align-items:center; justify-content:space-between; gap:12px; padding:9px 0; border:0; border-top:1px solid var(--line); border-radius:0; background:transparent; color:var(--text); font:inherit; text-align:left; cursor:pointer; } .calendar-run span:last-child { color:var(--muted); white-space:nowrap; } .calendar-run:hover { color:var(--cyan); }

/* Activity detail drawer */
.drawer-backdrop { position:fixed; inset:0; z-index:90; background:rgba(2,8,18,.68); opacity:0; visibility:hidden; transition:opacity .25s,visibility .25s; }
.drawer-backdrop.open { opacity:1; visibility:visible; }
.activity-drawer { position:fixed; z-index:100; top:0; right:0; width:min(540px,100%); height:100dvh; overflow-y:auto; background:var(--surface); border-left:1px solid var(--line); padding:26px; transform:translateX(100%); transition:transform .28s ease; box-shadow:-20px 0 60px rgba(0,0,0,.35); }
.activity-drawer.open { transform:translateX(0); }
.drawer-head { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; margin-bottom:22px; }
.drawer-head h2 { margin:5px 0 0; font-size:23px; }
.drawer-back { display:inline-flex; align-items:center; gap:7px; margin:0 0 14px; padding:8px 11px; border:1px solid var(--line); border-radius:8px; background:var(--surface-2); color:var(--cyan); font:inherit; font-size:12px; cursor:pointer; }
.drawer-back[hidden],.drawer-picker[hidden] { display:none; }
.drawer-picker { display:flex; flex-direction:column; gap:9px; margin-top:8px; }
.drawer-run { display:flex; width:100%; align-items:center; justify-content:space-between; gap:14px; padding:14px; border:1px solid var(--line); border-radius:11px; background:var(--surface-2); color:var(--text); font:inherit; text-align:left; cursor:pointer; transition:border-color .15s,background .15s; }
.drawer-run:hover { border-color:var(--cyan); background:rgba(73,212,232,.07); }
.drawer-run-main { display:flex; flex-direction:column; gap:5px; min-width:0; }
.drawer-run-main strong { font-size:14px; }
.drawer-run-main span,.drawer-run-meta { color:var(--muted); font-size:11px; }
.drawer-run-meta { flex-shrink:0; text-align:right; line-height:1.6; }
.drawer-run-arrow { color:var(--cyan); font-size:18px; }
.drawer-close { border:1px solid var(--line); background:var(--surface-2); color:var(--text); border-radius:9px; width:38px; height:38px; font-size:22px; cursor:pointer; }
.drawer-stats[hidden] { display:none; }
.drawer-stats { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; margin:18px 0 24px; }
.drawer-stat { background:var(--surface-2); border:1px solid var(--line); border-radius:11px; padding:13px; }
.drawer-stat span { display:block; color:var(--muted); font-size:10px; text-transform:uppercase; letter-spacing:.08em; }
.drawer-stat strong { display:block; margin-top:5px; font-size:20px; }
.drawer-section { margin-top:24px; }
.drawer-section h3 { font-size:14px; margin:0 0 12px; }
.drawer-laps { width:100%; min-width:0; table-layout:fixed; border-collapse:collapse; font-size:11px; }
.drawer-laps th,.drawer-laps td { padding:8px 3px; border-bottom:1px solid var(--line); text-align:right; white-space:nowrap; overflow:hidden; }
.drawer-laps th:first-child,.drawer-laps td:first-child { text-align:left; width:13%; }
.drawer-laps th:nth-child(2),.drawer-laps td:nth-child(2) { width:23%; }
.drawer-laps th:nth-child(3),.drawer-laps td:nth-child(3) { width:20%; }
.drawer-laps th:nth-child(4),.drawer-laps td:nth-child(4) { width:22%; }
.drawer-laps th:nth-child(5),.drawer-laps td:nth-child(5) { width:22%; }
.drawer-laps th { font-size:9px; letter-spacing:0; }
.drawer-empty { color:var(--muted); font-size:12px; line-height:1.6; padding:13px; background:var(--surface-2); border-radius:9px; }
@media(max-width:560px) { .activity-drawer{padding:20px 16px;} .drawer-stats{gap:8px;} .drawer-stat{padding:11px;} .drawer-stat strong{font-size:18px;} }
@media(max-width:850px) { .cards{grid-template-columns:repeat(2,minmax(0,1fr));} .chart-grid{grid-template-columns:1fr;} .races{grid-template-columns:1fr;} }
@media(max-width:560px) { main{padding:24px 14px 42px;} header{flex-direction:column;} .sync-pill{align-self:flex-start;} .card{padding:14px;min-height:100px;} .panel{padding:14px;} .chart-box{height:245px;} .section-title{align-items:flex-start;flex-direction:column;} }

/* Overview / Performance navigation */
.page-tabs { display:flex; gap:7px; padding:5px; margin:0 0 24px; width:fit-content; max-width:100%; background:var(--surface); border:1px solid var(--line); border-radius:12px; }
.page-tab { border:0; border-radius:8px; padding:9px 17px; color:var(--muted); background:transparent; font:inherit; font-size:13px; font-weight:700; cursor:pointer; }
.page-tab.active { color:var(--text); background:rgba(77,163,255,.16); box-shadow:inset 0 0 0 1px rgba(77,163,255,.3); }
.page[hidden] { display:none !important; }
.performance-intro { margin:0 0 18px; color:var(--muted); font-size:13px; }
.performance-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:13px; }
.performance-grid .card { min-height:112px; }
.performance-grid .block-note { line-height:1.45; }
.performance-chart-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px; }
.performance-chart-grid .panel { min-width:0; }
.performance-chart-grid .wide { grid-column:1 / -1; }
.performance-chart-grid .chart-box { height:280px; }
.performance-footnote { color:var(--muted); font-size:11px; line-height:1.6; margin-top:10px; }
@media(max-width:850px) { .performance-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } .performance-chart-grid { grid-template-columns:1fr; } .performance-chart-grid .wide { grid-column:auto; } }
@media(max-width:560px) { .page-tabs { width:100%; } .page-tab { flex:1; } .performance-grid .card { padding:14px; } .performance-chart-grid .chart-box { height:245px; } }
</style>
</head>
<body>
<main>
  <header>
    <div>
      <div class="eyebrow">Personal performance</div>
      <h1>Running Analytics</h1>
      <p class="sub" id="sub">Your training, in one place.</p>
    </div>
    <div class="sync-pill"><span class="sync-dot"></span> GARMIN SYNC ACTIVE</div>
  </header>

  <nav class="page-tabs" aria-label="Dashboard pages">
    <button class="page-tab active" type="button" data-page="overview">Overview</button>
    <button class="page-tab" type="button" data-page="performance">Performance</button>
  </nav>

  <section class="page" id="overview-page">
  <div class="cards">
    <div class="card"><div class="label">This week</div><div class="value" id="c-week">–</div></div>
    <div class="card"><div class="label">This month</div><div class="value" id="c-month">–</div></div>
    <div class="card"><div class="label">All-time distance</div><div class="value" id="c-all">–</div></div>
    <div class="card"><div class="label">Average pace</div><div class="value" id="c-pace">–</div></div>
  </div>

  <div class="section-title"><h2>Race countdown</h2><span class="section-note">The next start line is getting closer.</span></div>
  <section class="races" id="races"></section>

  <div class="section-title"><h2>Training block</h2><span class="section-note">Started 9 November 2026 · Target: 2 runs per week</span></div>
  <div class="cards" id="block-cards">
    <div class="card"><div class="label">Runs in block</div><div class="value" id="block-runs">–</div><div class="block-note" id="block-runs-note"></div></div>
    <div class="card"><div class="label">This week</div><div class="value" id="block-week">–</div><div class="block-note">Target: 2 runs</div></div>
    <div class="card"><div class="label">Weeks on target</div><div class="value" id="block-consistency">–</div><div class="block-note" id="block-consistency-note"></div></div>
    <div class="card"><div class="label">Running time</div><div class="value" id="block-time">–</div><div class="block-note">Since the training block began</div></div>
  </div>

  <div class="section-title"><h2>Running calendar</h2><span class="section-note">Select a day to see its runs.</span></div>
  <section class="panel">
    <div class="toolbar">
      <h2 style="margin:0">Activity calendar</h2>
      <div class="calendar-head">
        <button class="calendar-nav" id="calendar-prev" aria-label="Previous month">‹</button>
        <strong id="calendar-month"></strong>
        <button class="calendar-nav" id="calendar-next" aria-label="Next month">›</button>
      </div>
    </div>
    <div class="calendar-grid" id="calendar-grid"></div>
    <div class="calendar-detail" id="calendar-detail">Choose a day to inspect your running activity.</div>
  </section>

  <div class="section-title"><h2>Training trends</h2><span class="section-note">Select a time window to explore your training.</span></div>
  <div class="chart-grid">
    <section class="panel">
      <div class="toolbar"><h2>Weekly distance</h2><div class="chart-controls" id="week-controls">
        <button class="chip" data-weeks="4">4W</button><button class="chip active" data-weeks="8">8W</button><button class="chip" data-weeks="12">12W</button><button class="chip" data-weeks="26">26W</button>
      </div></div>
      <div class="chart-box"><canvas id="weekly"></canvas></div>
    </section>
    <section class="panel">
      <h2>Pace vs. average heart rate</h2>
      <div class="chart-box"><canvas id="pacehr"></canvas></div>
    </section>
  </div>

  <section class="panel" style="margin-top:14px">
    <div class="toolbar">
      <div><h2 style="margin:0 0 3px">Run history</h2><div class="run-count" id="run-count"></div></div>
      <div class="chart-controls" id="type-controls">
        <button class="chip active" data-type="all">All runs</button><button class="chip" data-type="running">Road</button><button class="chip" data-type="trail_running">Trail</button>
      </div>
    </div>
    <div class="scroll"><table id="runs">
      <thead><tr><th>Date</th><th>Type</th><th>Distance</th><th>Time</th><th>Pace</th><th>Avg HR</th><th>Max HR</th><th>Elev</th><th>Cadence</th></tr></thead>
      <tbody></tbody>
    </table></div>
  </section>
  <footer>Private training dashboard · No GPS routes or activity names are stored · Updated from Garmin data</footer>
  </section>

  <section class="page" id="performance-page" hidden>
    <div class="section-title" style="margin-top:0"><h2>Training performance</h2><span class="section-note">Consistency, time and aerobic development.</span></div>
    <p class="performance-intro">A broader view of your running block. The emphasis is on building a repeatable routine, not chasing pace or weekly distance.</p>

    <div class="performance-grid">
      <div class="card"><div class="label">Total running time</div><div class="value" id="perf-total-time">–</div><div class="block-note">Across all logged runs</div></div>
      <div class="card"><div class="label">Average runs / week</div><div class="value" id="perf-runs-week">–</div><div class="block-note">Since the training block began</div></div>
      <div class="card"><div class="label">Weeks on target</div><div class="value" id="perf-target-weeks">–</div><div class="block-note" id="perf-target-note">Weeks with at least 2 runs</div></div>
      <div class="card"><div class="label">Longest run</div><div class="value" id="perf-longest">–</div><div class="block-note" id="perf-longest-note">Distance · duration</div></div>
    </div>

    <div class="section-title"><h2>Consistency & training time</h2><span class="section-note">Weekly view · Monday to Sunday</span></div>
    <div class="performance-chart-grid">
      <section class="panel">
        <h2>Runs per week</h2>
        <div class="chart-box"><canvas id="perf-consistency"></canvas></div>
        <div class="performance-footnote">The dashed target represents your goal of two runs per week.</div>
      </section>
      <section class="panel">
        <h2>Running time per week</h2>
        <div class="chart-box"><canvas id="perf-duration"></canvas></div>
        <div class="performance-footnote">Time is a useful measure of training load while you build consistency.</div>
      </section>
      <section class="panel">
        <h2>Pace progression</h2>
        <div class="chart-box"><canvas id="perf-pace"></canvas></div>
        <div class="performance-footnote">Pace is affected by terrain, hills and effort. Treat this as context, not a target.</div>
      </section>
      <section class="panel">
        <h2>Aerobic data</h2>
        <div class="chart-box"><canvas id="perf-aerobic"></canvas></div>
        <div class="performance-footnote">Only activities with recorded heart-rate data are included. GPX imports without HR are excluded.</div>
      </section>
    </div>
  </section>
</main>

<div class="drawer-backdrop" id="drawer-backdrop"></div>
<aside class="activity-drawer" id="activity-drawer" aria-hidden="true">
  <div class="drawer-head">
    <div>
      <div class="eyebrow">Activity breakdown</div>
      <h2 id="drawer-title">Run details</h2>
      <div class="section-note" id="drawer-date"></div>
    </div>
    <button class="drawer-close" id="drawer-close" aria-label="Close activity details">×</button>
  </div>
  <button class="drawer-back" id="drawer-back" type="button" hidden>← Back to weekly runs</button>
  <div class="drawer-picker" id="drawer-picker" hidden></div>
  <div class="drawer-stats" id="drawer-stats"></div>
  <section class="drawer-section" id="drawer-lap-section">
    <h3>Splits &amp; laps</h3>
    <div id="drawer-laps"></div>
  </section>
</aside>

<script>
const RUNS = __DATA__;
const BUILT = "__BUILT__";
const RACES = [
  {name:"Phoenix Park Duathlon", date:"2027-04-18", kind:"Duathlon"},
  {name:"Dublin Half Marathon", date:"2027-05-02", kind:"Half marathon"},
  {name:"Gaelforce West 68", date:"2027-06-12", kind:"Adventure race"}
];
const BLOCK_START = "2026-11-09";
const WEEKLY_TARGET = 2;
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const pad = n => String(n).padStart(2,"0");
const ymd = d => `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
const fmtPace = s => { if (!s) return "–"; let m=Math.floor(s/60),x=Math.round(s%60); if(x===60){m++;x=0;} return `${m}:${pad(x)}`; };
const fmtTime = s => { if (!s) return "–"; s=Math.round(s); const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60; return h?`${h}:${pad(m)}:${pad(x)}`:`${m}:${pad(x)}`; };
const fmtKm = k => k.toFixed(k>=100?0:1);
const val = (v,suffix="") => (v===null||v===undefined)?"–":v+suffix;
const esc = s => String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const typeLabel = t => ({running:"Road",trail_running:"Trail"}[t]||"Run");
const runs = RUNS.map(r=>({...r,date:new Date(r.start)})).sort((a,b)=>b.date-a.date);
let weeklyChartInstance, paceChartInstance, selectedWeeks=8, selectedType="all";
let performanceCharts = {};
let performanceRendered = false;
let selectedWeekRuns = null;
let selectedWeekLabel = "";

function weekStart(d) {
  const x=new Date(d.getFullYear(),d.getMonth(),d.getDate());
  x.setDate(x.getDate()-((x.getDay()+6)%7));
  return x;
}
function summary() {
  const now=new Date(), ws=ymd(weekStart(now)), month=`${now.getFullYear()}-${pad(now.getMonth()+1)}`;
  let week=0,mon=0,all=0,time=0;
  for(const r of runs) {
    all+=r.distance_km||0; time+=r.duration_s||0;
    if(ymd(weekStart(r.date))===ws) week+=r.distance_km||0;
    if(ymd(r.date).startsWith(month)) mon+=r.distance_km||0;
  }
  const km=(id,v)=>document.getElementById(id).innerHTML=`${fmtKm(v)}<span class="unit">km</span>`;
  km("c-week",week); km("c-month",mon); km("c-all",all);
  document.getElementById("c-pace").innerHTML=all?`${fmtPace(time/all)}<span class="unit">/km</span>`:"–";
  document.getElementById("sub").textContent=runs.length?`${runs.length} runs logged · latest run ${BUILT}`:`No runs synced yet · last build ${BUILT}`;
}
function renderRaces() {
  const today=new Date(); today.setHours(0,0,0,0);
  const items=RACES.map(r=>{
    const d=new Date(r.date+"T00:00:00");
    return {...r,dateObj:d,days:Math.ceil((d-today)/86400000)};
  });
  const next=items.find(r=>r.days>=0);
  document.getElementById("races").innerHTML=items.map(r=>{
    const status=r.days<0?"Completed":r.days===0?"Race day":r===next?"Next race":"Upcoming";
    const count=r.days<0?"Done":r.days===0?"TODAY":`${r.days}<small> days</small>`;
    return `<article class="race-card ${r===next?"next":""}">
      <div class="race-top"><span class="race-tag">${esc(r.kind)}</span>${r===next?'<span class="race-tag">NEXT UP</span>':""}</div>
      <div style="font-weight:750;margin-top:8px">${esc(r.name)}</div>
      <div class="race-date">${r.dateObj.toLocaleDateString(undefined,{day:"numeric",month:"long",year:"numeric"})}</div>
      <div class="race-days">${count}</div><div class="race-status">${status}</div>
    </article>`;
  }).join("");
}
function renderTrainingBlock() {
  const start = new Date(BLOCK_START + "T00:00:00");
  const today = new Date(); today.setHours(0,0,0,0);
  const currentWeek = weekStart(today);
  const blockRuns = runs.filter(r => ymd(r.date) >= BLOCK_START);
  const thisWeekRuns = blockRuns.filter(r => ymd(weekStart(r.date)) === ymd(currentWeek)).length;
  const completedWeeks = Math.max(0, Math.floor((currentWeek - start) / 604800000));
  let hitWeeks = 0;
  for (let i=0; i<completedWeeks; i++) {
    const ws = new Date(start); ws.setDate(ws.getDate()+i*7);
    const we = new Date(ws); we.setDate(we.getDate()+7);
    const count = blockRuns.filter(r => r.date >= ws && r.date < we).length;
    if (count >= WEEKLY_TARGET) hitWeeks++;
  }
  const totalSeconds = blockRuns.reduce((sum,r)=>sum+(r.duration_s||0),0);
  const hours = totalSeconds/3600;
  document.getElementById("block-runs").textContent = blockRuns.length;
  document.getElementById("block-runs-note").textContent = `${completedWeeks*WEEKLY_TARGET} target runs across completed weeks`;
  document.getElementById("block-week").textContent = `${thisWeekRuns}/${WEEKLY_TARGET}`;
  document.getElementById("block-consistency").textContent = `${hitWeeks}/${completedWeeks}`;
  document.getElementById("block-consistency-note").textContent = completedWeeks ? `${Math.round(hitWeeks/completedWeeks*100)}% of completed weeks hit target` : "No completed weeks yet";
  document.getElementById("block-time").textContent = `${hours.toFixed(1)}h`;
}

let calendarMonth = new Date();
calendarMonth = new Date(calendarMonth.getFullYear(),calendarMonth.getMonth(),1);


function openWeekRunPicker(weekRuns, label) {
  if (!weekRuns.length) return;
  selectedWeekRuns = weekRuns;
  selectedWeekLabel = label;

  document.getElementById("drawer-title").textContent = "Weekly runs";
  document.getElementById("drawer-date").textContent =
    `${label} · ${weekRuns.length} ${weekRuns.length === 1 ? "run" : "runs"}`;

  document.getElementById("drawer-picker").innerHTML = weekRuns.map(r => `
    <button type="button" class="drawer-run" data-run-id="${esc(r.id)}">
      <span class="drawer-run-main">
        <strong>${esc(r.date.toLocaleDateString(undefined,{weekday:"short",day:"numeric",month:"short"}))} · ${esc(typeLabel(r.type))}</strong>
        <span>${fmtTime(r.duration_s)} duration</span>
      </span>
      <span class="drawer-run-meta">${Number(r.distance_km||0).toFixed(2)} km<br>${fmtPace(r.avg_pace_s_per_km)}/km</span>
      <span class="drawer-run-arrow">›</span>
    </button>`).join("");

  document.getElementById("drawer-picker").hidden = false;
  document.getElementById("drawer-stats").hidden = true;
  document.getElementById("drawer-lap-section").hidden = true;
  document.getElementById("drawer-back").hidden = true;

  document.getElementById("activity-drawer").classList.add("open");
  document.getElementById("drawer-backdrop").classList.add("open");
  document.getElementById("activity-drawer").setAttribute("aria-hidden","false");
  document.body.style.overflow = "hidden";
}

function openActivityDrawer(r) {
  const drawer = document.getElementById("activity-drawer");
  const backdrop = document.getElementById("drawer-backdrop");

  document.getElementById("drawer-picker").hidden = true;
  document.getElementById("drawer-stats").hidden = false;
  document.getElementById("drawer-lap-section").hidden = false;
  document.getElementById("drawer-back").hidden = !selectedWeekRuns;

  document.getElementById("drawer-title").textContent =
    `${Number(r.distance_km||0).toFixed(2)} km ${typeLabel(r.type)} run`;
  document.getElementById("drawer-date").textContent =
    r.date.toLocaleDateString(undefined,{weekday:"long",day:"numeric",month:"long",year:"numeric"});

  const stats = [
    ["Distance",`${Number(r.distance_km||0).toFixed(2)} km`],
    ["Duration",fmtTime(r.duration_s)],
    ["Average pace",`${fmtPace(r.avg_pace_s_per_km)}/km`],
    ["Average HR",r.avg_hr==null?"Unavailable":`${Math.round(r.avg_hr)} bpm`],
    ["Maximum HR",r.max_hr==null?"Unavailable":`${Math.round(r.max_hr)} bpm`],
    ["Elevation",r.elevation_gain_m==null?"Unavailable":`${Math.round(r.elevation_gain_m)} m`],
    ["Cadence",r.cadence_spm==null?"Unavailable":`${Math.round(r.cadence_spm)} spm`]
  ];

  document.getElementById("drawer-stats").innerHTML = stats.map(([label,value]) =>
    `<div class="drawer-stat"><span>${label}</span><strong>${esc(value)}</strong></div>`
  ).join("");

  const laps = r.laps || [];
  const lapRows = laps.map(l => `
    <tr>
      <td>${esc(l.lap)}</td>
      <td>${Number(l.distance_km||0).toFixed(2)} km</td>
      <td>${fmtTime(l.duration_s)}</td>
      <td>${fmtPace(l.pace_s_per_km)}</td>
      <td>${l.avg_hr==null?"–":Math.round(l.avg_hr)}</td>
    </tr>`).join("");

  document.getElementById("drawer-laps").innerHTML = laps.length
    ? `<table class="drawer-laps">
        <thead><tr><th>Lap</th><th>km</th><th>Time</th><th>Pace</th><th>HR</th></tr></thead>
        <tbody>${lapRows}</tbody></table>`
    : `<div class="drawer-empty">No lap or split data is available for this activity. This is normal for manually imported GPX runs.</div>`;

  drawer.classList.add("open");
  backdrop.classList.add("open");
  drawer.setAttribute("aria-hidden","false");
  document.body.style.overflow = "hidden";
}

function closeActivityDrawer() {
  selectedWeekRuns = null;
  selectedWeekLabel = "";
  document.getElementById("activity-drawer").classList.remove("open");
  document.getElementById("drawer-backdrop").classList.remove("open");
  document.getElementById("activity-drawer").setAttribute("aria-hidden","true");
  document.body.style.overflow = "";
}

document.getElementById("drawer-close").addEventListener("click",closeActivityDrawer);
document.getElementById("drawer-backdrop").addEventListener("click",closeActivityDrawer);
document.getElementById("drawer-back").addEventListener("click",()=>{
  if(selectedWeekRuns) openWeekRunPicker(selectedWeekRuns,selectedWeekLabel);
});
document.getElementById("drawer-picker").addEventListener("click",e=>{
  const button=e.target.closest("button[data-run-id]");
  if(!button)return;
  const run=selectedWeekRuns?.find(r=>String(r.id)===button.dataset.runId);
  if(run)openActivityDrawer(run);
});
document.addEventListener("keydown",e=>{
  if(e.key==="Escape") closeActivityDrawer();
});

function renderCalendarDetail(dateKey) {
  const dayRuns = runs.filter(r=>ymd(r.date)===dateKey);
  const d = new Date(dateKey+"T00:00:00");
  const heading = d.toLocaleDateString(undefined,{weekday:"long",day:"numeric",month:"long",year:"numeric"});
  const detail = document.getElementById("calendar-detail");
  if (!dayRuns.length) {
    detail.innerHTML = `<strong>${esc(heading)}</strong><div>No runs logged.</div>`;
    return;
  }
  detail.innerHTML = `<strong>${esc(heading)} · ${dayRuns.length} ${dayRuns.length===1?"run":"runs"}</strong>` +
    dayRuns.map(r=>`<button type="button" class="calendar-run" data-run-id="${esc(r.id)}"><span>${esc(typeLabel(r.type))} · ${Number(r.distance_km||0).toFixed(2)} km</span><span>${fmtTime(r.duration_s)} · ${fmtPace(r.avg_pace_s_per_km)}/km</span></button>`).join("");
}

function renderCalendar() {
  const year=calendarMonth.getFullYear(), month=calendarMonth.getMonth();
  document.getElementById("calendar-month").textContent=calendarMonth.toLocaleDateString(undefined,{month:"long",year:"numeric"});
  const first=new Date(year,month,1), days=new Date(year,month+1,0).getDate();
  const offset=(first.getDay()+6)%7;
  const todayKey=ymd(new Date());
  const counts={};
  for(const r of runs) {
    const key=ymd(r.date);
    if(key>=BLOCK_START) counts[key]=(counts[key]||0)+1;
  }
  const grid=document.getElementById("calendar-grid");
  const weekdays=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
  grid.innerHTML=weekdays.map(d=>`<div class="calendar-weekday">${d}</div>`).join("");
  for(let i=0;i<offset;i++) grid.insertAdjacentHTML("beforeend",'<div></div>');
  for(let day=1;day<=days;day++) {
    const d=new Date(year,month,day), key=ymd(d), count=counts[key]||0;
    const classes=["calendar-day",key===todayKey?"today":"",count?"has-run":""].filter(Boolean).join(" ");
    grid.insertAdjacentHTML("beforeend",`<button class="${classes}" data-date="${key}"><span class="day-num">${day}</span>${count?`<span class="day-runs">${count} ${count===1?"run":"runs"}</span>`:""}</button>`);
  }
}

function weeklyChart() {
  const start=weekStart(new Date()),keys=[],labels=[];
  for(let i=selectedWeeks-1;i>=0;i--) {
    const d=new Date(start); d.setDate(d.getDate()-7*i);
    keys.push(ymd(d)); labels.push(d.toLocaleDateString(undefined,{month:"short",day:"numeric"}));
  }
  const totals=Object.fromEntries(keys.map(k=>[k,0]));
  for(const r of runs) { const k=ymd(weekStart(r.date)); if(k in totals) totals[k]+=r.distance_km||0; }
  if(weeklyChartInstance) weeklyChartInstance.destroy();
  weeklyChartInstance=new Chart(document.getElementById("weekly"),{
    type:"bar",data:{labels,datasets:[{label:"Distance",data:keys.map(k=>+totals[k].toFixed(1)),backgroundColor:"rgba(77,163,255,.82)",hoverBackgroundColor:"#75b8ff",borderRadius:7,borderSkipped:false,maxBarThickness:34}]},
    options:{responsive:true,maintainAspectRatio:false,
      onClick:(event,elements)=>{
        if(!elements.length)return;
        const key=keys[elements[0].index];
        const weekRuns=runs.filter(r=>ymd(weekStart(r.date))===key).sort((a,b)=>b.date-a.date);
        if(weekRuns.length) {
          const label="Week of "+new Date(key+"T00:00:00").toLocaleDateString(undefined,{day:"numeric",month:"short"});
          openWeekRunPicker(weekRuns,label);
        }
      },
      onHover:(event,elements)=>{
        event.native.target.style.cursor=elements.length?"pointer":"default";
      },
      plugins:{legend:{display:false},tooltip:{displayColors:false,callbacks:{title:i=>"Week of "+i[0].label,label:c=>`${c.parsed.y} km`}}},
      scales:{y:{beginAtZero:true,title:{display:true,text:"km",color:css("--muted")},grid:{color:"rgba(145,164,191,.12)"},ticks:{color:css("--muted")}},x:{grid:{display:false},ticks:{color:css("--muted"),maxRotation:0,autoSkip:true}}}}
  });
}
function paceHrChart() {
  const pts=runs.filter(r=>r.avg_pace_s_per_km).slice(0,60).reverse();
  if(paceChartInstance) paceChartInstance.destroy();
  paceChartInstance=new Chart(document.getElementById("pacehr"),{
    type:"line",data:{labels:pts.map(r=>r.date.toLocaleDateString(undefined,{month:"short",day:"numeric"})),datasets:[
      {label:"Pace (min/km)",data:pts.map(r=>r.avg_pace_s_per_km),yAxisID:"yPace",borderColor:"#58a6ff",backgroundColor:"rgba(88,166,255,.12)",tension:.3,pointRadius:3,pointHoverRadius:5,borderWidth:2},
      {label:"Avg HR (bpm)",data:pts.map(r=>r.avg_hr),yAxisID:"yHr",borderColor:"#49d4e8",backgroundColor:"#49d4e8",tension:.3,pointRadius:3,pointHoverRadius:5,borderWidth:2,spanGaps:true}
    ]},
    options:{responsive:true,maintainAspectRatio:false,interaction:{mode:"nearest",intersect:true},
      onClick:(event,elements)=>{
        if(!elements.length)return;
        const r=pts[elements[0].index];
        if(r)openActivityDrawer(r);
      },
      onHover:(event,elements)=>{
        event.native.target.style.cursor=elements.length?"pointer":"default";
      },
      plugins:{legend:{labels:{color:css("--muted"),usePointStyle:true,boxWidth:7}},tooltip:{callbacks:{label:c=>c.dataset.yAxisID==="yPace"?`Pace ${fmtPace(c.parsed.y)}/km`:`Avg HR ${c.parsed.y??"–"} bpm`}}},
      scales:{yPace:{position:"left",reverse:true,title:{display:true,text:"Pace · min/km",color:css("--muted")},ticks:{color:css("--muted"),callback:v=>fmtPace(v)},grid:{color:"rgba(145,164,191,.12)"}},
        yHr:{position:"right",title:{display:true,text:"Heart rate · bpm",color:css("--muted")},ticks:{color:css("--muted")},grid:{drawOnChartArea:false}},
        x:{ticks:{color:css("--muted"),maxTicksLimit:8},grid:{display:false}}}}
  });
}

function renderPerformance() {
  const blockRuns = runs.filter(r => ymd(r.date) >= BLOCK_START);
  const allTimeSeconds = runs.reduce((sum,r) => sum + (r.duration_s || 0), 0);
  const longest = runs.reduce((best,r) => (r.distance_km || 0) > (best?.distance_km || 0) ? r : best, null);

  const blockStart = new Date(BLOCK_START + "T00:00:00");
  const firstWeek = weekStart(blockStart);
  const currentWeek = weekStart(new Date());
  const weekCount = Math.max(1, Math.floor((currentWeek - firstWeek) / 604800000) + 1);
  const completedWeeks = Math.max(0, weekCount - 1);

  const labels = [];
  const counts = [];
  const hours = [];

  for (let i=0; i<weekCount; i++) {
    const ws = new Date(firstWeek);
    ws.setDate(ws.getDate() + i*7);
    const we = new Date(ws);
    we.setDate(we.getDate() + 7);
    const weeklyRuns = blockRuns.filter(r => r.date >= ws && r.date < we);
    labels.push(ws.toLocaleDateString(undefined,{month:"short",day:"numeric"}));
    counts.push(weeklyRuns.length);
    hours.push(+(weeklyRuns.reduce((sum,r) => sum + (r.duration_s || 0),0) / 3600).toFixed(2));
  }

  let weeksHit = 0;
  for (let i=0; i<completedWeeks; i++) {
    if (counts[i] >= WEEKLY_TARGET) weeksHit++;
  }

  document.getElementById("perf-total-time").textContent = fmtTime(allTimeSeconds);
  document.getElementById("perf-runs-week").textContent = (blockRuns.length / weekCount).toFixed(1);
  document.getElementById("perf-target-weeks").textContent = completedWeeks ? `${weeksHit}/${completedWeeks}` : "–";
  document.getElementById("perf-target-note").textContent = completedWeeks
    ? `${weeksHit} of ${completedWeeks} completed weeks hit the 2-run target`
    : "Your first completed week will appear here";

  document.getElementById("perf-longest").textContent = longest
    ? `${(longest.distance_km || 0).toFixed(2)} km` : "–";
  document.getElementById("perf-longest-note").textContent = longest
    ? `${fmtTime(longest.duration_s)} · ${longest.date.toLocaleDateString(undefined,{month:"short",day:"numeric",year:"numeric"})}`
    : "No runs logged yet";

  for (const chart of Object.values(performanceCharts)) chart.destroy();
  performanceCharts = {};

  const chartText = css("--muted");
  const grid = "rgba(145,164,191,.12)";
  const commonScales = {
    x:{grid:{display:false},ticks:{color:chartText,maxRotation:0,autoSkip:true}},
    y:{beginAtZero:true,grid:{color:grid},ticks:{color:chartText}}
  };

  performanceCharts.consistency = new Chart(document.getElementById("perf-consistency"),{
    type:"bar",
    data:{labels,datasets:[
      {type:"bar",label:"Runs",data:counts,backgroundColor:"rgba(77,163,255,.82)",hoverBackgroundColor:"#75b8ff",borderRadius:7,borderSkipped:false,maxBarThickness:34},
      {type:"line",label:"Target",data:labels.map(() => WEEKLY_TARGET),borderColor:"#49d4e8",borderDash:[6,5],borderWidth:2,pointRadius:0,fill:false}
    ]},
    options:{responsive:true,maintainAspectRatio:false,interaction:{mode:"index",intersect:false},
      onClick:(event,elements)=>{
        if(!elements.length)return;
        const ws=new Date(firstWeek);
        ws.setDate(ws.getDate()+elements[0].index*7);
        const we=new Date(ws);
        we.setDate(we.getDate()+7);
        const weekRuns=blockRuns.filter(r=>r.date>=ws&&r.date<we).sort((a,b)=>b.date-a.date);
        if(weekRuns.length) {
          const label="Week of "+ws.toLocaleDateString(undefined,{day:"numeric",month:"short"});
          openWeekRunPicker(weekRuns,label);
        }
      },
      onHover:(event,elements)=>{
        event.native.target.style.cursor=elements.length?"pointer":"default";
      },
      plugins:{legend:{labels:{color:chartText,usePointStyle:true,boxWidth:7}}},
      scales:{...commonScales,y:{...commonScales.y,ticks:{color:chartText,stepSize:1,precision:0}}}}
  });

  performanceCharts.duration = new Chart(document.getElementById("perf-duration"),{
    type:"bar",
    data:{labels,datasets:[{label:"Hours",data:hours,backgroundColor:"rgba(73,212,232,.72)",hoverBackgroundColor:"#49d4e8",borderRadius:7,borderSkipped:false,maxBarThickness:34}]},
    options:{responsive:true,maintainAspectRatio:false,
      onClick:(event,elements)=>{
        if(!elements.length)return;
        const ws=new Date(firstWeek);
        ws.setDate(ws.getDate()+elements[0].index*7);
        const we=new Date(ws);
        we.setDate(we.getDate()+7);
        const weekRuns=blockRuns.filter(r=>r.date>=ws&&r.date<we).sort((a,b)=>b.date-a.date);
        if(weekRuns.length) {
          const label="Week of "+ws.toLocaleDateString(undefined,{day:"numeric",month:"short"});
          openWeekRunPicker(weekRuns,label);
        }
      },
      onHover:(event,elements)=>{
        event.native.target.style.cursor=elements.length?"pointer":"default";
      },
      plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>`${c.parsed.y.toFixed(1)} hours`}}},
      scales:{...commonScales,y:{...commonScales.y,title:{display:true,text:"Hours",color:chartText}}}}
  });

  const paceRuns = blockRuns.filter(r => r.avg_pace_s_per_km).slice().reverse();
  performanceCharts.pace = new Chart(document.getElementById("perf-pace"),{
    type:"line",
    data:{labels:paceRuns.map(r=>r.date.toLocaleDateString(undefined,{month:"short",day:"numeric"})),
      datasets:[{label:"Average pace",data:paceRuns.map(r=>r.avg_pace_s_per_km),borderColor:"#58a6ff",backgroundColor:"rgba(88,166,255,.12)",tension:.3,pointRadius:3,pointHoverRadius:5,borderWidth:2}]},
    options:{responsive:true,maintainAspectRatio:false,
      onClick:(event,elements)=>{
        if(!elements.length)return;
        const r=paceRuns[elements[0].index];
        if(r)openActivityDrawer(r);
      },
      onHover:(event,elements)=>{
        event.native.target.style.cursor=elements.length?"pointer":"default";
      },
      plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>`${fmtPace(c.parsed.y)} /km`}}},
      scales:{y:{reverse:true,grid:{color:grid},ticks:{color:chartText,callback:v=>fmtPace(v)},title:{display:true,text:"Pace · min/km",color:chartText}},
        x:{grid:{display:false},ticks:{color:chartText,maxTicksLimit:8}}}}
  });

  const hrRuns = blockRuns.filter(r => r.avg_pace_s_per_km && r.avg_hr);
  performanceCharts.aerobic = new Chart(document.getElementById("perf-aerobic"),{
    type:"scatter",
    data:{datasets:[{label:"Run",data:hrRuns.map(r=>({x:r.avg_pace_s_per_km,y:r.avg_hr})),
      backgroundColor:"rgba(73,212,232,.8)",borderColor:"#49d4e8",pointRadius:5,pointHoverRadius:7}]},
    options:{responsive:true,maintainAspectRatio:false,
      onClick:(event,elements)=>{
        if(!elements.length)return;
        const r=hrRuns[elements[0].index];
        if(r)openActivityDrawer(r);
      },
      onHover:(event,elements)=>{
        event.native.target.style.cursor=elements.length?"pointer":"default";
      },
      plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>`${fmtPace(c.parsed.x)} /km · ${c.parsed.y} bpm`}}},
      scales:{x:{type:"linear",reverse:true,grid:{color:grid},ticks:{color:chartText,callback:v=>fmtPace(v)},title:{display:true,text:"Pace · min/km",color:chartText}},
        y:{beginAtZero:false,grid:{color:grid},ticks:{color:chartText},title:{display:true,text:"Average HR · bpm",color:chartText}}}}
  });

  performanceRendered = true;
}

function renderTable() {
  const body=document.querySelector("#runs tbody");
  body.innerHTML="";
  const filtered=runs.filter(r=>selectedType==="all"||r.type===selectedType);
  document.getElementById("run-count").textContent=`Showing ${Math.min(filtered.length,50)} of ${filtered.length} ${filtered.length===1?"run":"runs"} · Select a run to view details`;
  if(!filtered.length){body.innerHTML='<tr><td colspan="9" class="empty">No runs in this category yet.</td></tr>';return;}
  for(const r of filtered.slice(0,50)) {
    const tr=document.createElement("tr"); tr.className="run";
    tr.innerHTML=`<td>${esc(r.date.toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric",year:"numeric"}))}</td>
      <td><span class="type-pill">${esc(typeLabel(r.type))}</span></td><td>${Number(r.distance_km||0).toFixed(2)} km</td><td>${fmtTime(r.duration_s)}</td>
      <td>${fmtPace(r.avg_pace_s_per_km)}/km</td><td>${val(r.avg_hr)}</td><td>${val(r.max_hr)}</td>
      <td>${val(r.elevation_gain_m," m")}</td><td>${val(r.cadence_spm)}</td>`;
    tr.addEventListener("click",()=>openActivityDrawer(r));
    body.appendChild(tr);
  }
}
document.getElementById("week-controls").addEventListener("click",e=>{
  const b=e.target.closest("button[data-weeks]"); if(!b)return;
  selectedWeeks=Number(b.dataset.weeks);
  document.querySelectorAll("#week-controls .chip").forEach(x=>x.classList.toggle("active",x===b));
  weeklyChart();
});
document.getElementById("type-controls").addEventListener("click",e=>{
  const b=e.target.closest("button[data-type]"); if(!b)return;
  selectedType=b.dataset.type;
  document.querySelectorAll("#type-controls .chip").forEach(x=>x.classList.toggle("active",x===b));
  renderTable();
});
document.getElementById("calendar-prev").addEventListener("click",()=>{calendarMonth.setMonth(calendarMonth.getMonth()-1);renderCalendar();});
document.getElementById("calendar-next").addEventListener("click",()=>{calendarMonth.setMonth(calendarMonth.getMonth()+1);renderCalendar();});
document.getElementById("calendar-grid").addEventListener("click",e=>{
  const day=e.target.closest("button[data-date]");
  if(day) renderCalendarDetail(day.dataset.date);
});
document.getElementById("calendar-detail").addEventListener("click",e=>{
  const item=e.target.closest("button[data-run-id]");
  if(!item)return;
  const r=runs.find(run=>String(run.id)===item.dataset.runId);
  if(r) openActivityDrawer(r);
});
document.querySelector(".page-tabs").addEventListener("click",e=>{
  const button = e.target.closest("button[data-page]");
  if (!button) return;
  const page = button.dataset.page;
  document.getElementById("overview-page").hidden = page !== "overview";
  document.getElementById("performance-page").hidden = page !== "performance";
  document.querySelectorAll(".page-tab").forEach(tab => tab.classList.toggle("active",tab === button));
  if (page === "performance" && !performanceRendered) renderPerformance();
});

summary(); renderRaces(); renderTrainingBlock(); renderCalendar(); weeklyChart(); paceHrChart(); renderTable();
</script>
</body>
</html>
"""

def main() -> None:
    runs = []
    if DATA_FILE.exists() and DATA_FILE.read_text(encoding="utf-8").strip():
        runs = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    # Keep all run summaries for totals/charts; lap detail is only needed for
    # the latest 50 rows displayed in the dashboard.
    slim = [r if i < 50 else {**r, "laps": []} for i, r in enumerate(runs)]
    payload = json.dumps(slim, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    latest = max((r["start"] for r in runs), default="")
    built = latest.replace("T", " ")[:16] if latest else "none"
    html = TEMPLATE.replace("__DATA__", payload).replace("__BUILT__", built)
    OUT_FILE.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_FILE} with {len(runs)} runs.")

if __name__ == "__main__":
    main()
    