#!/usr/bin/env python3
"""리더보드 전체 시각화 — 단일 HTML, 의존성 0, SVG 직접 렌더.

CEO 요청(2026-08-23 00:52): "전체팀 과목별 점수 및 모든 항목 시각화해서 그래프로"

수치는 전부 포털 리더보드 실측이다. 미공개 항목은 지어내지 않고 비운다.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 포털 실측 (2026-08-23 00:50 KST). requests 미공개는 None.
RUNS = [
 {
  "team": "MISHULTA",
  "us": True,
  "score": 0.426,
  "subs": 1,
  "cum": 2529549,
  "runs": [
   2529549
  ],
  "coding": 21.1,
  "math": 53.8,
  "generic": 74.5,
  "graded": [
   37,
   12,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 2033190,
  "tout": 496359,
  "sec": 678
 },
 {
  "team": "LimitedBeanNoodle",
  "us": False,
  "score": 0.406,
  "subs": 3,
  "cum": 8329497,
  "runs": [
   2479486,
   3082351,
   2767660
  ],
  "coding": 15.8,
  "math": 53.8,
  "generic": 77.0,
  "graded": [
   37,
   11,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 2206728,
  "tout": 560932,
  "sec": 774
 },
 {
  "team": "TheresNoFree",
  "us": False,
  "score": 0.403,
  "subs": 1,
  "cum": 1334513,
  "runs": [
   1334513
  ],
  "coding": 26.3,
  "math": 38.5,
  "generic": 70.2,
  "graded": [
   38,
   13,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 732306,
  "tout": 602207,
  "sec": 2434
 },
 {
  "team": "Sannabi",
  "us": False,
  "score": 0.401,
  "subs": 3,
  "cum": 8906722,
  "runs": [
   2995957,
   2479854,
   3430911
  ],
  "coding": 13.2,
  "math": 69.2,
  "generic": 64.8,
  "graded": [
   34,
   13,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 2457546,
  "tout": 973365,
  "sec": 1077
 },
 {
  "team": "DemoDayCare",
  "us": False,
  "score": 0.393,
  "subs": 1,
  "cum": 1764881,
  "runs": [
   1764881
  ],
  "coding": 21.1,
  "math": 46.2,
  "generic": 68.9,
  "graded": [
   38,
   12,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 1250739,
  "tout": 514142,
  "sec": 683
 },
 {
  "team": "CouchPotato",
  "us": False,
  "score": 0.379,
  "subs": 7,
  "cum": 22116519,
  "runs": [
   5368480,
   3381586,
   3609752,
   2858287,
   2224813,
   2263007,
   2410594
  ],
  "coding": 18.4,
  "math": 53.8,
  "generic": 61.0,
  "graded": [
   35,
   11,
   95
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 1853039,
  "tout": 557555,
  "sec": 948
 },
 {
  "team": "Noonchcoach",
  "us": False,
  "score": 0.35,
  "subs": 1,
  "cum": 2269351,
  "runs": [
   2269351
  ],
  "coding": 10.5,
  "math": 46.2,
  "generic": 72.9,
  "graded": [
   36,
   12,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 1845542,
  "tout": 423809,
  "sec": 524
 },
 {
  "team": "Matera",
  "us": False,
  "score": 0.342,
  "subs": 1,
  "cum": 2056956,
  "runs": [
   2056956
  ],
  "coding": 23.7,
  "math": 30.8,
  "generic": 58.9,
  "graded": [
   38,
   13,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 1132625,
  "tout": 924331,
  "sec": 1625
 },
 {
  "team": "RareSuSi",
  "us": False,
  "score": 0.313,
  "subs": 2,
  "cum": 7390712,
  "runs": [
   3767913,
   3622799
  ],
  "coding": 21.1,
  "math": 38.5,
  "generic": 44.6,
  "graded": [
   37,
   13,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 2566432,
  "tout": 1056367,
  "sec": 1490
 },
 {
  "team": "MakeTheWorldBetter",
  "us": False,
  "score": 0.236,
  "subs": 4,
  "cum": 18383913,
  "runs": [
   4847568,
   5381381,
   3326657,
   4828307
  ],
  "coding": 2.6,
  "math": 61.5,
  "generic": 27.5,
  "graded": [
   38,
   13,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 3570319,
  "tout": 1257988,
  "sec": 1246
 },
 {
  "team": "Sacabambaspis",
  "us": False,
  "score": 0.209,
  "subs": 1,
  "cum": 3684956,
  "runs": [
   3684956
  ],
  "coding": 5.3,
  "math": 46.2,
  "generic": 26.9,
  "graded": [
   37,
   12,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 3043039,
  "tout": 641917,
  "sec": 1350
 },
 {
  "team": "beaks",
  "us": False,
  "score": 0.142,
  "subs": 2,
  "cum": 10131108,
  "runs": [
   5117692,
   5013416
  ],
  "coding": 0.0,
  "math": 30.8,
  "generic": 26.0,
  "graded": [
   36,
   13,
   96
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 3896354,
  "tout": 1117062,
  "sec": 1179
 },
 {
  "team": "Monstorous",
  "us": False,
  "score": 0.092,
  "subs": 1,
  "cum": 6143747,
  "runs": [
   6143747
  ],
  "coding": 5.3,
  "math": 7.7,
  "generic": 18.8,
  "graded": [
   32,
   12,
   85
  ],
  "items": [
   38,
   13,
   96
  ],
  "tin": 5368135,
  "tout": 775612,
  "sec": 2971
 }
]

HTML = r"""<!doctype html>
<html lang="ko"><meta charset="utf-8">
<title>JunctionX × Lablup — 리더보드 전체 분석</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#0b0e14;--panel:#141922;--line:#232b39;--ink:#e6edf3;--dim:#8b98a9;
 --us:#4ade80;--them:#60a5fa;--warn:#fbbf24;--bad:#f87171;
 --mono:ui-monospace,SFMono-Regular,Menlo,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.6 -apple-system,BlinkMacSystemFont,"Pretendard","Apple SD Gothic Neo",sans-serif}
.wrap{max-width:1160px;margin:0 auto;padding:30px 22px 70px}
h1{font-size:27px;margin:0 0 4px;letter-spacing:-.4px}
h2{font-size:18px;margin:38px 0 4px}
.sub{color:var(--dim);margin:0 0 6px;font-size:14px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin-top:12px}
.legend{display:flex;gap:16px;font-size:12.5px;color:var(--dim);margin-bottom:10px;flex-wrap:wrap}
.legend i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:8px 9px;border-bottom:1px solid var(--line);text-align:left}
th{color:var(--dim);font-size:11.5px;font-weight:600}
td.n,th.n{text-align:right;font-family:var(--mono)}
tr.us{background:#0e2419} tr.us td{color:var(--us)}
.note{color:var(--dim);font-size:12.5px;margin-top:9px}
.k{color:var(--warn);font-weight:600}
svg{display:block;width:100%;height:auto}
text{font-family:var(--mono);font-size:11px;fill:var(--dim)}
text.lbl{font-family:-apple-system,sans-serif;font-size:12px;fill:var(--ink)}
text.val{font-size:11.5px;font-weight:600}
footer{margin-top:44px;padding-top:16px;border-top:1px solid var(--line);color:#55636f;font-size:12px}
</style>
<div class="wrap">
<h1>리더보드 전체 분석</h1>
<p class="sub">JunctionX Korea 2026 × Lablup · <b>13개 팀 · 28개 run</b> · <b>스냅샷 2026-08-23 10:17 KST</b> — 대회 진행 중이라 이 시각 이후 값은 반영돼 있지 않다.</p>
<p class="sub" style="color:#fbbf24"><b>주의</b> — 5번 "백만 토큰당 점수"는 <b>raw token 기준 추정</b>이다. 공식 토큰효율 점수는 모델별 reference rate 와 캐시 가격을 반영한 <b>normalized cost</b> 이고, 팀마다 모델 구성이 달라(우리 1종 / TheresNoFree 3종) <b>이 표로 공식 효율 순위를 확정할 수 없다.</b></p>

<h2>1. 총점</h2>
<div class="panel" id="c-score"></div>

<h2>2. 과목별 정확도</h2>
<p class="sub">가중치 — coding 0.50 / math 0.25 / generic 0.25</p>
<div class="panel">
  <div class="legend">
    <span><i style="background:#f87171"></i>coding (×0.50)</span>
    <span><i style="background:#fbbf24"></i>math (×0.25)</span>
    <span><i style="background:#60a5fa"></i>generic (×0.25)</span>
  </div>
  <div id="c-track"></div>
</div>

<h2>3. 총점을 만든 것 — 트랙별 기여도</h2>
<p class="sub">정확도 × 가중치. 막대 전체 길이가 곧 총점이다.</p>
<div class="panel" id="c-contrib"></div>

<h2>4. 토큰과 점수</h2>
<p class="sub">가로축 토큰, 세로축 점수. <span class="k">왼쪽 위가 좋다.</span></p>
<div class="panel" id="c-scatter"></div>

<h2>5. ★ 누적 토큰 — 규정은 "모든 제출 비용 합산"이다</h2>
<p class="sub">막대 한 칸이 제출 1회다. <span class="k">재제출한 팀은 이전 제출분까지 전부 더해진다 — 우리는 한 칸뿐이다.</span></p>
<div class="panel">
  <div class="legend">
    <span><i style="background:#60a5fa"></i>1회 제출</span>
    <span><i style="background:#7f1d1d"></i>재제출 1차</span>
    <span><i style="background:#dc2626"></i>2·3차</span>
    <span><i style="background:#fca5a5"></i>이후</span>
    <span style="color:#4ade80"><i style="background:#22c55e"></i>우리</span>
  </div>
  <div id="c-cum"></div></div>

<h2>6. 토큰 효율 — 백만 누적토큰당 점수</h2>
<div class="panel" id="c-eff"></div>

<h2>7. 입력 / 출력 토큰 구성</h2>
<div class="panel">
  <div class="legend">
    <span><i style="background:#3b5c8f"></i>입력</span>
    <span><i style="background:#6ee7b7"></i>출력</span>
  </div>
  <div id="c-io"></div>
</div>

<h2>8. 실행 시간</h2>
<div class="panel" id="c-time"></div>

<h2>9. 채점 완료율</h2>
<p class="sub">graded / items. 100%가 아니면 <span class="k">답이 채점 불가 형식으로 나온 것</span>이다.</p>
<div class="panel" id="c-graded"></div>

<h2>전체 수치</h2>
<div class="panel"><table id="tbl"></table>
<p class="note">점수·트랙 정확도는 각 팀의 <b>최고 run</b> 기준이고, 누적 토큰은 <b>모든 run 합계</b>다 — 규정이 그렇게 과금한다.</p></div>

<footer>MISHULTA · 데이터: 포털 리더보드 실측 · 외부 의존성 없음</footer>
</div>
<script>
const R = __DATA__;
const W = 1060, BH = 26, GAP = 12, PAD = 176;

const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const fmt = n => n==null ? '—' : n.toLocaleString();
const mmss = s => `${Math.floor(s/60)}m ${String(s%60).padStart(2,'0')}s`;

/* 가로 막대 하나짜리 차트 */
function bars(el, vals, opts){
  const {max, color, label, fmtv} = opts;
  const h = R.length*(BH+GAP)+10;
  let s = `<svg viewBox="0 0 ${W} ${h}">`;
  R.forEach((r,i)=>{
    const y = i*(BH+GAP)+4, v = vals[i];
    const w = v==null ? 0 : Math.max(2, v/max*(W-PAD-90));
    const c = typeof color==='function' ? color(r,v) : color;
    s += `<text class="lbl" x="0" y="${y+18}">${esc(r.team)}</text>`;
    s += `<rect x="${PAD}" y="${y}" width="${w}" height="${BH}" rx="5" fill="${c}" opacity="${r.us?1:.72}"/>`;
    s += `<text class="val" x="${PAD+w+9}" y="${y+18}" fill="${r.us?'#4ade80':'#8b98a9'}">${
          v==null?'미공개':(fmtv?fmtv(v):v)}</text>`;
  });
  document.getElementById(el).innerHTML = s+'</svg>';
}

/* 트랙 3개 그룹 막대 */
function grouped(el){
  const rowH = 20, grp = 3*rowH+18;
  const h = R.length*grp+10, maxv = 80;
  const cols = ['#f87171','#fbbf24','#60a5fa'], keys=['coding','math','generic'];
  let s = `<svg viewBox="0 0 ${W} ${h}">`;
  R.forEach((r,i)=>{
    const y0 = i*grp+4;
    s += `<text class="lbl" x="0" y="${y0+34}">${esc(r.team)}</text>`;
    keys.forEach((k,j)=>{
      const y = y0+j*rowH, v = r[k];
      const w = Math.max(2, v/maxv*(W-PAD-80));
      s += `<rect x="${PAD}" y="${y}" width="${w}" height="${rowH-4}" rx="4" fill="${cols[j]}" opacity="${r.us?1:.62}"/>`;
      s += `<text class="val" x="${PAD+w+8}" y="${y+13}" fill="${r.us?'#e6edf3':'#8b98a9'}">${v}%</text>`;
    });
  });
  document.getElementById(el).innerHTML = s+'</svg>';
}

/* 기여도 누적 막대 = 총점 분해 */
function contrib(el){
  const h = R.length*(BH+GAP)+10, maxs = 0.45;
  const cols=['#f87171','#fbbf24','#60a5fa'];
  let s = `<svg viewBox="0 0 ${W} ${h}">`;
  R.forEach((r,i)=>{
    const y=i*(BH+GAP)+4;
    const parts=[r.coding/100*.5, r.math/100*.25, r.generic/100*.25];
    let x=PAD;
    s += `<text class="lbl" x="0" y="${y+18}">${esc(r.team)}</text>`;
    parts.forEach((p,j)=>{
      const w=p/maxs*(W-PAD-90);
      s += `<rect x="${x}" y="${y}" width="${w}" height="${BH}" fill="${cols[j]}" opacity="${r.us?1:.62}"/>`;
      if(w>34) s += `<text class="val" x="${x+w/2}" y="${y+18}" text-anchor="middle" fill="#0b0e14">${p.toFixed(3)}</text>`;
      x+=w;
    });
    s += `<text class="val" x="${x+9}" y="${y+18}" fill="${r.us?'#4ade80':'#8b98a9'}">${r.score.toFixed(3)}</text>`;
  });
  document.getElementById(el).innerHTML = s+'</svg>';
}

/* 토큰 vs 점수 산점 */
function scatter(el){
  const h=330, L=70, B=44, maxT=5.6e6, maxS=.46;
  let s=`<svg viewBox="0 0 ${W} ${h}">`;
  for(let g=0;g<=5;g++){
    const y=h-B-(g/5)*(h-B-22);
    s+=`<line x1="${L}" y1="${y}" x2="${W-16}" y2="${y}" stroke="#232b39"/>`;
    s+=`<text x="${L-9}" y="${y+4}" text-anchor="end">${(maxS*g/5).toFixed(2)}</text>`;
  }
  for(let g=0;g<=5;g++){
    const x=L+(g/5)*(W-L-16);
    s+=`<text x="${x}" y="${h-B+19}" text-anchor="middle">${(maxT*g/5/1e6).toFixed(1)}M</text>`;
  }
  R.forEach(r=>{
    const t=r.tin+r.tout;
    const x=L+(t/maxT)*(W-L-16), y=h-B-(r.score/maxS)*(h-B-22);
    s+=`<circle cx="${x}" cy="${y}" r="${r.us?9:6.5}" fill="${r.us?'#4ade80':'#60a5fa'}" opacity="${r.us?1:.75}"/>`;
    s+=`<text class="val" x="${x+13}" y="${y+4}" fill="${r.us?'#4ade80':'#8b98a9'}">${esc(r.team)}</text>`;
  });
  s+=`<text x="${L}" y="16">점수</text><text x="${W-16}" y="${h-6}" text-anchor="end">총 토큰</text>`;
  document.getElementById(el).innerHTML=s+'</svg>';
}

bars('c-score', R.map(r=>r.score), {max:.46, color:r=>r.us?'#4ade80':'#60a5fa',
     fmtv:v=>v.toFixed(3)});
grouped('c-track');
contrib('c-contrib');
scatter('c-scatter');
/* 누적 토큰 — 제출 회차마다 색을 달리해 몇 번 냈는지가 막대 안에서 보이게 한다 */
(function(){
  const maxC = Math.max(...R.map(r=>r.cum)) * 1.02;
  const OUR = ['#166534','#22c55e','#4ade80','#86efac','#bbf7d0','#dcfce7'];
  const THEM= ['#7f1d1d','#b91c1c','#dc2626','#f87171','#fca5a5','#fecaca'];
  const SOLO= '#60a5fa';
  const h = R.length*(BH+GAP)+10;
  let s = `<svg viewBox="0 0 ${W} ${h}">`;
  R.forEach((r,i)=>{
    const y=i*(BH+GAP)+4; let x=PAD;
    const pal = r.us ? OUR : (r.subs>1 ? THEM : null);
    r.runs.forEach((tok,j)=>{
      const w = tok/maxC*(W-PAD-130);
      const c = pal ? pal[Math.min(j,pal.length-1)] : SOLO;
      s += `<rect x="${x}" y="${y}" width="${w}" height="${BH}" fill="${c}"/>`;
      if(w>44) s += `<text class="val" x="${x+w/2}" y="${y+18}" text-anchor="middle" fill="#0b0e14">${(tok/1e6).toFixed(2)}M</text>`;
      x += w;
    });
    s += `<text class="lbl" x="0" y="${y+18}">${esc(r.team)}</text>`;
    s += `<text class="val" x="${x+10}" y="${y+18}" fill="${r.us?'#4ade80':'#8b98a9'}">${r.cum.toLocaleString()}${r.subs>1?' · '+r.subs+'회':''}</text>`;
  });
  document.getElementById('c-cum').innerHTML = s+'</svg>';
})();
bars('c-eff', R.map(r=>r.score/(r.cum/1e6)), {max:.32,
     color:r=>r.us?'#4ade80':'#60a5fa', fmtv:v=>v.toFixed(3)});

/* 입출력 누적 */
(function(){
  const h=R.length*(BH+GAP)+10, maxT=5.6e6;
  let s=`<svg viewBox="0 0 ${W} ${h}">`;
  R.forEach((r,i)=>{
    const y=i*(BH+GAP)+4;
    const wi=r.tin/maxT*(W-PAD-120), wo=r.tout/maxT*(W-PAD-120);
    s+=`<text class="lbl" x="0" y="${y+18}">${esc(r.team)}</text>`;
    s+=`<rect x="${PAD}" y="${y}" width="${wi}" height="${BH}" fill="#3b5c8f" opacity="${r.us?1:.72}"/>`;
    s+=`<rect x="${PAD+wi}" y="${y}" width="${wo}" height="${BH}" fill="#6ee7b7" opacity="${r.us?1:.72}"/>`;
    s+=`<text class="val" x="${PAD+wi+wo+9}" y="${y+18}" fill="${r.us?'#4ade80':'#8b98a9'}">${fmt(r.tin+r.tout)}</text>`;
  });
  document.getElementById('c-io').innerHTML=s+'</svg>';
})();

bars('c-time', R.map(r=>r.sec), {max:2500, color:r=>r.us?'#4ade80':'#60a5fa',
     fmtv:mmss});
bars('c-graded', R.map(r=>r.graded.reduce((a,b)=>a+b,0)/r.items.reduce((a,b)=>a+b,0)*100),
     {max:100, color:(r,v)=>v>=99?'#4ade80':(v>=95?'#fbbf24':'#f87171'),
      fmtv:v=>v.toFixed(1)+'%'});

document.getElementById('tbl').innerHTML =
 `<tr><th>팀</th><th class="n">총점</th><th class="n">제출</th><th class="n">누적 토큰</th>
  <th class="n">백만당</th><th class="n">coding</th><th class="n">math</th><th class="n">generic</th>
  <th class="n">시간</th><th class="n">채점률</th></tr>` +
 R.map(r=>{const g=r.graded.reduce((a,b)=>a+b,0), it=r.items.reduce((a,b)=>a+b,0);
  return `<tr class="${r.us?'us':''}"><td>${esc(r.team)}</td>
   <td class="n">${r.score.toFixed(3)}</td>
   <td class="n" style="${r.subs>1?'color:#f87171;font-weight:700':''}">${r.subs}</td>
   <td class="n">${fmt(r.cum)}</td><td class="n">${(r.score/(r.cum/1e6)).toFixed(3)}</td>
   <td class="n">${r.coding}%</td><td class="n">${r.math}%</td><td class="n">${r.generic}%</td>
   <td class="n">${mmss(r.sec)}</td><td class="n">${(g/it*100).toFixed(1)}%</td></tr>`}).join('');
</script>
</html>
"""


def main() -> None:
    out = ROOT / "leaderboard.html"
    out.write_text(HTML.replace("__DATA__", json.dumps(RUNS, ensure_ascii=False)), encoding="utf-8")
    print(f"{out} · {out.stat().st_size:,} B · run {len(RUNS)}건")


if __name__ == "__main__":
    main()
