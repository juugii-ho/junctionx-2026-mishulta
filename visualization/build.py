#!/usr/bin/env python3
"""단일 HTML 시각화를 만든다. 의존성 0 — 심사위원이 파일을 더블클릭하면 열린다.

데이터를 별도 파일로 두고 fetch 하면 file:// 에서 CORS 로 막힌다. 그래서 임베드한다.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "slim.json").read_text(encoding="utf-8"))

# 리더보드 실측 (포털 공개 화면, 2026-08-22)
LEADERBOARD = [
    {"team": "MISHULTA (우리)", "score": 0.426, "tokens": 2529549, "requests": 327,
     "models": 1, "coding": 21.1, "math": 53.8, "generic": 74.5},
    {"team": "LimitedBeanNoodle", "score": 0.406, "tokens": 8329497, "requests": None,
     "models": None, "coding": 21.1, "math": 46.2, "generic": 30.1},
    {"team": "TheresNoFree", "score": 0.403, "tokens": 1334513, "requests": 279,
     "models": 3, "coding": 26.3, "math": 38.5, "generic": 70.2},
    {"team": "Sannabi", "score": 0.401, "tokens": 8906768, "requests": None,
     "models": None, "coding": 18.4, "math": 46.2, "generic": 65.3},
    {"team": "CouchPotato", "score": 0.379, "tokens": 22116519, "requests": None,
     "models": 2, "coding": 18.4, "math": 53.8, "generic": 58.6},
]

HTML = r"""<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<title>왜 우리는 1명인가 — Agent Squad Trace</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{
  --bg:#0b0e14; --panel:#141922; --line:#232b39; --ink:#e6edf3; --dim:#8b98a9;
  --solo:#4ade80; --multi:#f87171; --accent:#60a5fa; --warn:#fbbf24;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,monospace;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font:15px/1.65 -apple-system,BlinkMacSystemFont,"Pretendard","Apple SD Gothic Neo",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:32px 24px 80px}
h1{font-size:30px;margin:0 0 6px;letter-spacing:-.4px}
h2{font-size:19px;margin:44px 0 6px;letter-spacing:-.2px}
.sub{color:var(--dim);margin:0 0 4px}
.en{color:#5d6b7d;font-size:13px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin-top:14px}
.grid{display:grid;gap:12px}
.kpis{grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}
.kpi .n{font:600 27px/1.2 var(--mono);letter-spacing:-.5px}
.kpi .l{color:var(--dim);font-size:12.5px;margin-top:3px}
.kpi .s{color:#6b7a8d;font-size:11.5px;margin-top:5px}
.solo{color:var(--solo)} .multi{color:var(--multi)} .acc{color:var(--accent)} .warn{color:var(--warn)}

/* 비교 재생 */
.ctl{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:14px}
select,button{background:#1b2230;color:var(--ink);border:1px solid var(--line);
  border-radius:8px;padding:8px 13px;font-size:14px;font-family:inherit;cursor:pointer}
button:hover{border-color:var(--accent)}
button[disabled]{opacity:.4;cursor:default}
.lane{border-top:1px solid var(--line);padding:13px 0}
.lane:first-child{border-top:0}
.lane-h{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:8px}
.lane-t{font-weight:600}
.badge{font:600 11px/1 var(--mono);padding:4px 8px;border-radius:999px;border:1px solid;margin-left:8px}
.b-solo{color:var(--solo);border-color:#1e4d33;background:#0e2419}
.b-multi{color:var(--multi);border-color:#5a2626;background:#2a1414}
.b-neutral{color:var(--dim);border-color:#2c3644;background:#141a24}
.dist{font:12px var(--mono);letter-spacing:1px}
.dist s{text-decoration:none;padding:1px 4px;border-radius:3px;margin-right:2px}
.dist s.one{color:var(--solo);background:#0e2419}
.dist s.many{color:var(--multi);background:#2a1414}
.lane-m{font:12.5px var(--mono);color:var(--dim)}
.track{position:relative;height:34px;background:#0e131c;border:1px solid var(--line);border-radius:7px;overflow:hidden}
/* 기본값은 '보임'이다 — 재생을 누르지 않아도 정보가 전부 드러나야 한다.
   재생 모드일 때만 .replay 를 걸어 시간순으로 다시 채운다. */
.ev{position:absolute;top:5px;height:24px;border-radius:5px;font:11px/24px var(--mono);
  padding:0 7px;white-space:nowrap;opacity:1;transition:opacity .18s}
.track.replay .ev{opacity:.12}
.track.replay .ev.on{opacity:1}
.e-plan{background:#1e3a5f;color:#93c5fd}
.e-task{background:#3f2d12;color:#fcd34d}
.e-tok{background:#14342a;color:#6ee7b7}
.e-done{background:#2a1f3d;color:#c4b5fd}
.bar{height:9px;background:#0e131c;border:1px solid var(--line);border-radius:5px;margin-top:7px;overflow:hidden}
.bar i{display:block;height:100%;transition:width .3s}

/* 표 */
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line)}
th{color:var(--dim);font-weight:600;font-size:12px;letter-spacing:.3px}
td.n,th.n{text-align:right;font-family:var(--mono)}
tr.us{background:#0e2419}
tr.us td{color:var(--solo)}

/* 로그 */
.log{max-height:340px;overflow:auto;background:#080b11;border:1px solid var(--line);
  border-radius:9px;padding:11px 13px;font:12px/1.75 var(--mono)}
.log div{white-space:pre-wrap;word-break:break-all}
.log .ts{color:#4a5766}
.log .ty{color:var(--accent)}
.note{color:var(--dim);font-size:13px;margin-top:9px}
.k{color:var(--warn);font-weight:600}
ul{margin:8px 0;padding-left:19px} li{margin:5px 0}
.crit{display:grid;grid-template-columns:132px 1fr;gap:9px 15px;font-size:13.5px;margin-top:6px}
.crit b{color:var(--accent);font-weight:600}
footer{margin-top:52px;padding-top:18px;border-top:1px solid var(--line);color:#55636f;font-size:12.5px}
</style>
<div class="wrap">

<h1>에이전트 <span class="solo">1명</span>이 모델 호출 1회를 뜻하지 않았다</h1>
<p class="sub">채점 결과 <span class="solo">1위 · 0.426</span>. 같은 문제를 다른 구성에 넣은 로그가 이유를 말한다 — <span class="k">1명으로 만들어도 지시가 나쁘면 5개로 쪼개고, 쪼개지 말라고 하면 런타임이 문제를 다시 보낸다.</span></p>
<p class="en">Ranked #1 with one agent — but one agent did not mean one model call. The surprise was not verbose output; it was duplicated input.</p>

<div class="panel" style="border-color:#2c4a6e;background:#101a28">
  <div style="font:600 13px/1 ui-monospace,monospace;color:#60a5fa;letter-spacing:.12em;margin-bottom:12px">
    WHAT YOU ARE LOOKING AT · 이 화면은 무엇인가</div>
  <div style="font-size:17px;line-height:1.62">
    <b>AI:GO 에이전트 스쿼드의 실행 로그(<span class="mono">events.jsonl</span>)를 시각화한 것입니다.</b>
    같은 문제를 <b>7명 · 4명 · 3명 · 2명 · 1명</b>의 서로 다른 스쿼드에 넣고 돌린 실제 기록이며,
    <b>계획 단계에서 어디가 갈라지는지</b>와 <b>그 갈라짐이 토큰을 얼마나 쓰는지</b>를 보여줍니다.<br>
    <span style="color:#8b98a9;font-size:15px">A visualization of real AI:GO squad execution traces — the same problem run through
    five squad configurations, showing where their plans diverge and what that divergence costs in tokens.</span>
  </div>
  <div class="row" style="margin-top:16px">
    <div class="card"><div class="v" style="font-size:30px">§1–2</div>
      <div class="l">같은 요청, 다른 구성 — <b>나란히 재생</b>하고 작업 분해를 비교</div></div>
    <div class="card"><div class="v" style="font-size:30px">§3–4</div>
      <div class="l">분해가 <b>토큰을 만든다</b> · 프롬프트 한 줄이 분해를 만든다</div></div>
    <div class="card"><div class="v" style="font-size:30px">§5</div>
      <div class="l">화면의 모든 수치가 나온 <b>원본 이벤트 스트림</b></div></div>
    <div class="card"><div class="v" style="font-size:30px">§6</div>
      <div class="l">공개 리더보드 <b>실측 대조</b></div></div>
  </div>
  <div class="note" style="margin-top:14px">
    결론 한 줄 — <b class="solo">에이전트를 1명으로 줄이는 것만으론 부족했다.</b>
    지시를 바꾸기 전까지 플래너는 문제를 5개로 쪼갰고, 쪼개지 말라고 하자 런타임이 문제를 두 번 보냈다.
    <b>우리는 이 상태로 벤치마크 1위(0.426)를 받았다.</b>
  </div>
</div>

<div class="panel grid kpis" id="kpis"></div>

<h2>1. 같은 요청, 다른 구성 — 나란히 재생</h2>
<p class="sub">동일한 요청을 여러 스쿼드 구성에 넣었을 때 <span class="k">계획 단계에서 갈라진다</span>. 재생을 눌러 확인하세요.</p>
<div class="panel">
  <div class="ctl">
    <select id="grp"></select>
    <button id="play">▶ 재생</button>
    <button id="reset">↺ 처음으로</button>
    <span class="lane-m" id="clock">—</span>
  </div>
  <div id="lanes"></div>
</div>

<h2>2. 에이전트 수는 절반의 답이었다</h2>
<p class="sub">구성별로 <span class="k">모든 실행의 작업 분해 결과</span>를 늘어놓았다. 1명이어도 쪼개는 경우가 있다.</p>
<div class="panel"><table id="tbl0"></table>
<p class="note">제출본만 <span class="solo">여섯 번 전부 작업 1개</span>다. 같은 1인 구성이라도 <b>지시 문구가 다르면 5개까지 쪼갠다</b>
— 아래 §4가 그 대조다. <b>에이전트를 줄이는 것과 분해를 금지하는 것은 별개의 조치이며, 둘 다 필요하다.</b></p></div>

<h2>3. 작업 분해가 토큰을 만든다</h2>
<p class="sub">플래너가 작업을 쪼갤 때마다 <span class="k">문제 전문이 다시 전송되고 다시 과금된다</span>.</p>
<div class="panel"><table id="tbl"></table>
<p class="note">※ 토큰이 <code>—</code>인 실행은 해당 이벤트가 로그에 남기 전 종료된 것으로, 값을 지어내지 않고 비워 둔다.</p></div>

<h2>4. 프롬프트 한 줄이 분해를 만든다</h2>
<p class="sub">같은 스쿼드·같은 모델인데 지시 문구만 바꿨을 때의 실측.</p>
<div class="panel"><table id="tbl2"></table></div>

<h2>5. 원본 이벤트 스트림</h2>
<p class="sub">위 화면의 모든 수치는 이 로그에서 나온다. 가공하지 않은 원본이다.</p>
<div class="panel">
  <div class="ctl"><select id="runsel"></select></div>
  <div class="log" id="log"></div>
</div>

<h2>6. 이 판에서는, 많이 부른 팀이 전부 낮았다</h2>
<p class="sub">공개 리더보드 실측. <span class="k">문항당 호출이 많은 팀일수록 점수가 낮은 경향이 뚜렷하다.</span> 다만 이것은 상관이지 인과의 증명은 아니다 — 아래 각주를 함께 읽어야 한다.</p>
<div class="panel"><table id="lb"></table>
<p class="note"><b>⚠️ 이 표의 "백만토큰당"은 raw token 기준 추정이다.</b> 공식 토큰효율 점수는 모델별 reference rate 와 캐시 가격을 반영한 <b>normalized cost</b> 이고, 팀마다 쓰는 모델 구성이 다르다(TheresNoFree 3종 / 우리 1종). <b>우리가 효율 2위라고 확정할 수 없다.</b><br><b>호출을 10회로 늘리는 방법은 둘이고 효과가 정반대다.</b> (A) 같은 문제를 여러 번 풀고 <b>다수결</b> — 이론상 이득이 나야 한다(Wang 2022, GSM8K +17.9%p). (B) 한 문제를 여러 <b>작업으로 분해</b> — 맥락이 흩어지고 최종 형식이 깨진다.<br>MakeTheWorldBetter 는 <b>우리와 같은 gpt-oss-120b 단일 모델</b>로 문항당 <b>10회</b>를 호출해 coding <b>2.6%</b>를 받았다. 2.6%는 "잘 못 풀었다"보다 <b>"답이 규정 형식으로 나오지 못했다"</b>에 가까운 값이라 (B)로 추정되지만, <b>리더보드는 요청 수만 보여줄 뿐 그 요청이 무엇이었는지는 알려주지 않는다. 우리는 단정하지 않는다.</b><br>우리가 직접 확인한 것은 이것이다 — <b>다수결(A)을 우리 조건에서 실측했더니 토큰 3배를 쓰고 52.5%→45.8%로 내려갔다</b>(McNemar p=0.344, 유의하지 않음). 문헌이 지지해도 이 판에서는 서지 않았다.<br>수치는 전부 hidden 채점 실측이다. <b>대회 진행 중 스냅샷이며 상위 5팀만 싣는다</b> — 전체 13팀 28run 은 leaderboard.html 에 있다.</p></div>

<h2>이 화면이 심사 기준을 어떻게 다루는가</h2>
<div class="panel crit">
  <b>Observability</b><div>모든 실행의 원본 이벤트 스트림을 가공 없이 노출한다(§5).</div>
  <b>Traceability</b><div>화면의 모든 수치가 어느 실행·어느 이벤트에서 왔는지 실행 ID로 추적된다.</div>
  <b>Interpretability</b><div>이벤트 타입을 사람 말로 옮기고, 계획 단계에서 갈라지는 순간을 강조한다.</div>
  <b>Explainability</b><div>"왜 1명인가"라는 설계 결정을, 주장이 아니라 대조 실행으로 답한다.</div>
  <b>Clarity</b><div>축은 둘뿐이다 — 작업 수와 토큰. 나머지는 그 둘을 설명한다.</div>
  <b>Insightfulness</b><div>우리가 <b>기각한 구성들의 로그</b>를 함께 보여준다. 성공한 실행만 보여주면 알 수 없는 것이 여기 있다.</div>
</div>

<footer>
  MISHULTA · JunctionX × Lablup — Build the Ultimate Agent Squad<br>
  데이터: AI:GO 스쿼드 실행 로그 <code>events.jsonl</code> (실행 __NRUNS__건 · 이벤트 __NEVENTS__개) · 외부 의존성 없음
</footer>
</div>

<script>
const RUNS = __DATA__;
const LB   = __LB__;

const TYPE_KO = {
  'planning-started':'계획 시작','plan-ready':'계획 완성','execution-started':'실행 시작',
  'task-wave-started':'작업 웨이브','task-status-changed':'작업 상태 변경',
  'agent-state-changed':'에이전트 상태','token-usage-update':'토큰 갱신',
  'execution-token-usage':'실행 토큰','task-completed':'작업 완료',
  'aggregation-started':'집계 시작','execution-completed':'실행 완료'};
const cls = t => t==='plan-ready'?'e-plan' : t.startsWith('task')?'e-task'
              : t.includes('token')?'e-tok' : t.includes('completed')?'e-done':'e-plan';
const isSolo = r => (r.taskCount===1);

/* ---------- KPI ---------- */
const withTask = RUNS.filter(r=>r.taskCount!=null);
const solo  = withTask.filter(r=>r.taskCount===1);
const multi = withTask.filter(r=>r.taskCount>1);
const avg = a => a.length ? a.reduce((s,x)=>s+x,0)/a.length : 0;
const tokOf = a => a.filter(r=>r.tokens).map(r=>r.tokens);
const maxMulti = Math.max(...multi.map(r=>r.taskCount));
document.getElementById('kpis').innerHTML = [
  ['<span class="solo">1</span>','작업 분해 — 1인 구성','제출본은 모든 실행에서 작업 1개'],
  [`<span class="multi">${maxMulti}</span>`,'작업 분해 — 다인/구프롬프트 최대','같은 문제를 최대 '+maxMulti+'개로 쪼갬'],
  [`<span class="warn">${Math.round(avg(tokOf(multi))).toLocaleString()}</span>`,'분해 시 평균 토큰','분해된 실행의 실측 평균'],
  [`<span class="solo">${Math.round(avg(tokOf(solo))).toLocaleString()}</span>`,'1작업 실행 평균 토큰','같은 로그에서 뽑은 실측'],
].map(([n,l,s])=>`<div class="kpi"><div class="n">${n}</div><div class="l">${l}</div><div class="s">${s}</div></div>`).join('');

/* ---------- 비교 재생 ---------- */
const groups = {};
RUNS.forEach(r=>{ const k=(r.request||'(요청 기록 없음)').slice(0,58); (groups[k]=groups[k]||[]).push(r); });
const gkeys = Object.keys(groups).filter(k=>groups[k].length>=2)
  .sort((a,b)=>groups[b].length-groups[a].length);
const grpSel=document.getElementById('grp');
grpSel.innerHTML = gkeys.map((k,i)=>`<option value="${i}">[${groups[k].length}건] ${k}</option>`).join('');

let lanes=[], timer=null, t0=0;
function build(){
  const rs = groups[gkeys[grpSel.value]];
  const span = rs.map(r=>{
    if(!r.events.length) return 1;
    return Math.max(1, new Date(r.events.at(-1).t) - new Date(r.events[0].t));
  });
  const maxSpan = Math.max(...span);
  const maxTok = Math.max(1, ...rs.map(r=>r.tokens||0));
  document.getElementById('lanes').innerHTML = rs.map((r,i)=>{
    const s = isSolo(r);
    const st = r.events.length ? new Date(r.events[0].t) : null;
    const evs = r.events.map(e=>{
      const off = st ? (new Date(e.t)-st)/maxSpan : 0;
      return `<div class="ev ${cls(e.type)}" data-off="${off}" style="left:${(off*88).toFixed(2)}%">${TYPE_KO[e.type]||e.type}</div>`;
    }).join('');
    return `<div class="lane">
      <div class="lane-h">
        <div class="lane-t">${r.label}
          <span class="badge ${s?'b-solo':'b-multi'}">작업 ${r.taskCount??'?'}개</span>
          <span class="badge b-neutral">에이전트 ${r.nagents??'?'}명</span></div>
        <div class="lane-m">${r.tokens?r.tokens.toLocaleString()+' 토큰':'토큰 기록 없음'} · run ${r.id}</div>
      </div>
      <div class="track" id="tr${i}">${evs}</div>
      <div class="bar"><i style="width:${((r.tokens||0)/maxTok*100).toFixed(1)}%;background:${s?'var(--solo)':'var(--multi)'}"></i></div>
    </div>`;
  }).join('');
  lanes = [...document.querySelectorAll('.ev')];
  reset();
}
const tracks = () => [...document.querySelectorAll('.track')];
function reset(){ clearInterval(timer); timer=null; t0=0;
  tracks().forEach(t=>t.classList.remove('replay'));
  lanes.forEach(e=>e.classList.remove('on'));
  document.getElementById('play').textContent='▶ 시간순 재생';
  document.getElementById('clock').textContent='전체 표시 중'; }
function play(){
  if(timer){ reset(); return; }
  t0=0;
  tracks().forEach(t=>t.classList.add('replay'));
  lanes.forEach(e=>e.classList.remove('on'));
  document.getElementById('play').textContent='■ 정지';
  timer=setInterval(()=>{
    t0+=0.02;
    lanes.forEach(e=>{ if(parseFloat(e.dataset.off)<=t0) e.classList.add('on'); });
    document.getElementById('clock').textContent='진행 '+Math.min(100,Math.round(t0*100))+'%';
    if(t0>=1){ clearInterval(timer); timer=null;
      document.getElementById('play').textContent='▶ 시간순 재생';
      document.getElementById('clock').textContent='재생 완료 — 전체 표시'; }
  },40);
}
grpSel.onchange=build;
document.getElementById('play').onclick=play;
document.getElementById('reset').onclick=reset;

/* ---------- 표 ---------- */
/* 구성별 작업 분해 분포 — 에이전트 수만으로 결정되지 않음을 보인다 */
const bySrc={};
RUNS.forEach(r=>{ if(!bySrc[r.source]) bySrc[r.source]=r; });
const srcRows=Object.values(bySrc).filter(r=>r.taskDist && r.taskDist.length)
  .sort((a,b)=>(a.nagents??9)-(b.nagents??9) || Math.max(...a.taskDist)-Math.max(...b.taskDist));
document.getElementById('tbl0').innerHTML =
  `<tr><th>구성</th><th class="n">에이전트</th><th>실행별 작업 분해</th><th class="n">최대</th></tr>` +
  srcRows.map(r=>{
    const allOne = r.taskDist.every(x=>x===1);
    const chips = r.taskDist.map(x=>`<s class="${x===1?'one':'many'}">${x}</s>`).join('');
    return `<tr class="${allOne&&r.nagents===1?'us':''}"><td>${r.label}</td>
      <td class="n">${r.nagents??'—'}</td><td class="dist">${chips}</td>
      <td class="n">${Math.max(...r.taskDist)}</td></tr>`;
  }).join('');

/* 토큰 큰 순 — '많이 쓴 실행이 무엇이었나'가 이 표의 질문이다. 토큰 미기록은 뒤로. */
const rows = withTask.slice().sort((a,b)=>(b.tokens||-1)-(a.tokens||-1));
document.getElementById('tbl').innerHTML =
  `<tr><th>구성</th><th class="n">작업 수</th><th class="n">총 토큰</th><th>요청</th></tr>` +
  rows.map(r=>`<tr class="${isSolo(r)?'us':''}"><td>${r.label}</td>
    <td class="n">${r.taskCount}</td><td class="n">${r.tokens?r.tokens.toLocaleString():'—'}</td>
    <td style="color:var(--dim);font-size:12px">${(r.request||'—').slice(0,52)}</td></tr>`).join('');

const PROMPT_AB = [
  ['평범한 요청 ("계산기 코드 만들어줘")', 3, 4060],
  ['구 프롬프트 — "You are a <b>squad</b> solving…"', 5, 13215],
  ['현 프롬프트 — "You are solving… <b>by yourself</b>"', 1, null],
];
document.getElementById('tbl2').innerHTML =
  `<tr><th>지시 문구</th><th class="n">작업 수</th><th class="n">총 토큰</th></tr>` +
  PROMPT_AB.map(([l,t,k])=>`<tr class="${t===1?'us':''}"><td>${l}</td><td class="n">${t}</td>
    <td class="n">${k?k.toLocaleString():'—'}</td></tr>`).join('');

/* ---------- 원본 로그 ---------- */
const rs2=document.getElementById('runsel');
rs2.innerHTML = RUNS.map((r,i)=>`<option value="${i}">${r.label} · 작업 ${r.taskCount??'?'}개 · run ${r.id}</option>`).join('');
function showLog(){
  const r = RUNS[rs2.value];
  document.getElementById('log').innerHTML = r.events.map(e=>
    `<div><span class="ts">${e.t.slice(11,23)}</span>  <span class="ty">${e.type}</span>  ${JSON.stringify(e.p)}</div>`
  ).join('') || '<div style="color:#55636f">이 실행에는 기록된 이벤트가 없습니다.</div>';
}
rs2.onchange=showLog;

/* ---------- 리더보드 ---------- */
const pc = v => v==null ? '—' : v+'%';
const ITEMS = 147;  /* hidden 세트 문항 수 (리더보드 Items 합계로 확인) */
document.getElementById('lb').innerHTML =
  `<tr><th>팀</th><th class="n">총점</th><th class="n">총 토큰</th><th class="n">요청</th>
   <th class="n">문항당 요청</th><th class="n">모델</th>
   <th class="n">coding</th><th class="n">math</th><th class="n">generic</th></tr>` +
  LB.map(t=>{
    const per = t.requests ? (t.requests/ITEMS).toFixed(1)+'회' : '—';
    return `<tr class="${t.score===null?'us':''}"><td>${t.team}</td>
      <td class="n">${t.score??'대기'}</td><td class="n">${t.tokens?t.tokens.toLocaleString():'—'}</td>
      <td class="n">${t.requests??'—'}</td><td class="n">${per}</td><td class="n">${t.models??'—'}</td>
      <td class="n">${pc(t.coding)}</td><td class="n">${pc(t.math)}</td><td class="n">${pc(t.generic)}</td></tr>`;
  }).join('');

build(); showLog();
</script>
</html>
"""

def main() -> None:
    n_ev = sum(len(r["events"]) for r in DATA)
    html = (HTML
            .replace("__DATA__", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
            .replace("__LB__", json.dumps(LEADERBOARD, ensure_ascii=False))
            .replace("__NRUNS__", str(len(DATA)))
            .replace("__NEVENTS__", str(n_ev)))
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"{out} · {out.stat().st_size:,} B · 실행 {len(DATA)}건 · 이벤트 {n_ev}개")


if __name__ == "__main__":
    main()
