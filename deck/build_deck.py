#!/usr/bin/env python3
"""피치덱 2종을 HTML 로 만들고 Chrome 으로 PDF 를 뽑는다.

CEO 지시(2026-08-23 01:40): 두 접근을 각각 준비해 아침에 택일/혼합.
  A — Journey     "어떻게 깎아나갔는가"        (Demo Expo 부스용)
  B — Comparative "왜 우리가 우월한가"          (Final Pitch 무대용)

영어 필수(제출 규정: Pitch Deck .pdf in English).
수치는 전부 실측이며, 우리가 틀린 것도 함께 싣는다.
"""
from __future__ import annotations
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: 1280px 720px; margin: 0; }
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;font-family:-apple-system,BlinkMacSystemFont,"Inter","Pretendard",sans-serif;
     color:#0f1720;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:1280px;height:720px;padding:64px 76px;position:relative;
   page-break-after:always;display:flex;flex-direction:column;overflow:hidden}
.s:last-child{page-break-after:auto}
.n{position:absolute;right:44px;bottom:34px;font:600 13px/1 ui-monospace,monospace;color:#b6c0cc}
.kicker{font:600 15px/1 ui-monospace,monospace;color:#2563eb;letter-spacing:.14em;
        text-transform:uppercase;margin-bottom:20px}
h1{font-size:62px;line-height:1.06;letter-spacing:-1.8px;font-weight:800}
h2{font-size:41px;line-height:1.14;letter-spacing:-1px;font-weight:750;margin-bottom:22px}
.lead{font-size:23px;line-height:1.5;color:#3c4a5a;margin-top:20px;max-width:1000px}
.big{font:800 130px/1 -apple-system,sans-serif;letter-spacing:-5px}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
.grn{color:#16a34a} .red{color:#dc2626} .blu{color:#2563eb} .amb{color:#b45309}
.gry{color:#64748b}
.row{display:flex;gap:22px;margin-top:26px}
.card{flex:1;background:#f6f8fb;border:1px solid #e3e9f0;border-radius:14px;padding:22px 24px}
.card .v{font:800 46px/1 -apple-system,sans-serif;letter-spacing:-2px}
.card .l{font-size:14.5px;color:#5b6b7d;margin-top:9px;line-height:1.45}
table{width:100%;border-collapse:collapse;font-size:19px;margin-top:22px}
th,td{padding:11px 13px;border-bottom:1px solid #e3e9f0;text-align:left}
th{font-size:14px;color:#64748b;font-weight:650;text-transform:uppercase;letter-spacing:.05em}
td.n2,th.n2{text-align:right;font-family:ui-monospace,monospace}
tr.hi{background:#effdf4} tr.hi td{color:#15803d;font-weight:650}
.quote{background:#0f1720;color:#e6edf3;border-radius:14px;padding:26px 30px;margin-top:24px;
       font:16.5px/1.6 ui-monospace,monospace;white-space:pre-wrap}
ul{margin-top:20px;padding-left:26px} li{font-size:21px;line-height:1.62;margin:11px 0}
.foot{margin-top:auto;font-size:15.5px;color:#7b8896;border-top:1px solid #e3e9f0;padding-top:16px}
.tag{display:inline-block;background:#eff4fb;border:1px solid #d7e2f0;border-radius:999px;
     padding:6px 15px;font:600 14px/1 ui-monospace,monospace;color:#2563eb;margin-right:9px}
"""

TITLE = """<div class="s">
  <div class="kicker">JunctionX Korea 2026 × Lablup · Team MISHULTA</div>
  <h1>{h1}</h1>
  <div class="lead">{lead}</div>
  <div class="row">
    <div class="card"><div class="v grn">#1</div><div class="l">Benchmark rank</div></div>
    <div class="card"><div class="v">0.426</div><div class="l">Total score</div></div>
    <div class="card"><div class="v">1</div><div class="l">Agent · 1 model</div></div>
    <div class="card"><div class="v">11m18s</div><div class="l">Wall clock — fastest</div></div>
  </div>
  <div class="foot">{foot}</div><div class="n">1</div></div>"""


def slide(n, kicker, h2, body, foot=""):
    f = f'<div class="foot">{foot}</div>' if foot else ""
    return (f'<div class="s"><div class="kicker">{kicker}</div><h2>{h2}</h2>'
            f'{body}{f}<div class="n">{n}</div></div>')


# ── A: Journey ────────────────────────────────────────────────────────────────
A = [TITLE.format(
    h1='We built a squad,<br>then took the agents away',
    lead='Every step below was decided by measurement — including the four ideas from the '
         'literature that we tried and threw out.',
    foot='How we cut it down · the trace behind each decision')]

A.append(slide(2, "Step 1 · the obvious build", "More agents did not mean more coverage.<br>It meant more tasks.",
 """<table><tr><th>Squad</th><th>Agents</th><th>Tasks the planner created</th></tr>
 <tr><td>Router-3</td><td class="n2">3</td><td class="mono">2</td></tr>
 <tr><td>Specialist-4</td><td class="n2">4</td><td class="mono">1 &nbsp; 4</td></tr>
 <tr><td>Universal-Heavy-2</td><td class="n2">2</td><td class="mono">3</td></tr></table>
 <div class="lead">Every extra task re-sends the whole problem and is billed again.
 Split runs averaged <b>5,985 tokens</b>; single-task runs, <b>1,444</b>.</div>""",
 "Measured on our own AI:GO traces — runs/gui/c01–c03"))

A.append(slide(3, "Step 2 · cut to one agent", "One agent still split the work into five.",
 """<table><tr><th>Instruction given to the planner</th><th class="n2">Tasks</th><th class="n2">Tokens</th></tr>
 <tr><td>a plain request</td><td class="n2">3</td><td class="n2">4,060</td></tr>
 <tr><td>"You are a <b>squad</b> solving…"</td><td class="n2 red">5</td><td class="n2 red">13,215</td></tr>
 <tr class="hi"><td>"You are solving… <b>by yourself</b>"</td><td class="n2">1</td><td class="n2">—</td></tr></table>
 <div class="lead">Same squad. Same model. <b>The wording of one line moved task count from 5 to 1.</b>
 Cutting agent count was only half the fix.</div>"""))

A.append(slide(4, "Step 3 · the answer was being cut off", "The model knew the answer.<br>It never got it out.",
 """<div class="row">
 <div class="card"><div class="v red">18 → 0</div><div class="l">answers lost to truncation</div></div>
 <div class="card"><div class="v grn">28.8% → 52.5%</div><div class="l">math accuracy, same model</div></div>
 <div class="card"><div class="v">0</div><div class="l">facts about math added to the prompt</div></div></div>
 <div class="lead">The grader reads the <b>last</b> answer line and ignores everything before it.
 So we told the model to write an answer the moment it had one, then overwrite it while it kept thinking.
 <b>Nothing about how to solve the problem changed.</b></div>"""))

A.append(slide(5, "Step 4 · a trap in the task itself", "The model copied the example<br>and scored zero.",
 """<div class="quote">*** PATCH START ***
path/to/file.py          ← this is in the task's own REQUIRED OUTPUT block
&lt;&lt;&lt;&lt;&lt;&lt;&lt; SEARCH</div>
 <div class="lead">It was not a hallucination. <b><span class="mono">path/to/file.py</span> is the placeholder
 the task prints as a format example</b> — and unlike <span class="mono">&lt;answer&gt;</span> or
 <span class="mono">&lt;letter&gt;</span> in the other tracks, it has no angle brackets and looks like a real path.
 We measured the other two tracks: our model never copied those. Only this one.</div>""",
 "Verified across 354 responses on math — zero placeholder copies there"))

A.append(slide(6, "Step 5 · what the literature promised, and what we got",
 "We tried four published methods.<br>All four lost.",
 """<table><tr><th>Method</th><th>Reported</th><th>Our measurement</th></tr>
 <tr><td>Self-consistency (majority vote)</td><td>GSM8K +17.9 pp</td>
     <td class="red">3× tokens, 52.5% → 45.8% (p = 0.344)</td></tr>
 <tr><td>Cheap-model gate + escalation</td><td>40–74% cost cut</td>
     <td class="red">lost to the single strong model</td></tr>
 <tr><td>logprob confidence routing</td><td>r = 0.59–0.66</td>
     <td class="red">AUROC 0.743, still lost</td></tr>
 <tr><td>Budget-in-the-prompt (TALE-EP)</td><td>75.7% fewer tokens</td>
     <td class="red">0.14% fewer tokens</td></tr></table>
 <div class="lead">We kept none of them. <b>What worked was never about reasoning better —
 it was about letting a finished answer leave the building.</b></div>"""))

A.append(slide(7, "Result", "First place — and a prediction that was badly wrong.",
 """<table><tr><th>Track</th><th class="n2">practice</th><th class="n2">hidden</th><th class="n2">drop</th></tr>
 <tr><td>coding</td><td class="n2">65%</td><td class="n2">21.1%</td><td class="n2 red">−43.9 pp</td></tr>
 <tr><td>math</td><td class="n2">76.3%</td><td class="n2">53.8%</td><td class="n2 amb">−22.5 pp</td></tr>
 <tr class="hi"><td>generic</td><td class="n2">76.2%</td><td class="n2">74.5%</td><td class="n2">−1.7 pp</td></tr></table>
 <div class="lead">We predicted <b>0.707</b> and scored <b>0.426</b>. Estimating 38 hidden coding items
 from 20 practice items was not sound. <b>Generic held almost exactly</b> — that is the cleanest evidence
 the prompt changed how the model works, not what it knows.</div>"""))

A.append(slide(8, "What we still got wrong", "We told the planner not to split.<br>The runtime sent the problem again anyway.",
 """<div class="quote">planner replied but produced no tasks, so the request was not decomposed.
Each agent was given the whole request instead.</div>
 <div class="row">
 <div class="card"><div class="v red">6,218</div><div class="l">our input tokens per request</div></div>
 <div class="card"><div class="v">2,625</div><div class="l">the team behind us</div></div>
 <div class="card"><div class="v grn">70%</div><div class="l">our output size vs theirs</div></div></div>
 <div class="lead"><b>The surprise was not verbose output. It was duplicated input.</b>
 We found this only after the scored run, by reading the trace we had been publishing all along.</div>"""))

# ── B: Comparative ───────────────────────────────────────────────────────────
B = [TITLE.format(
    h1='Same model.<br>2.5× the score.',
    lead='Two teams ran the identical single model on the identical hidden set. '
         'One scored 0.426. The other, 0.170. Nothing about the weights explains it.',
    foot='A team-by-team reading of the public leaderboard')]

B.append(slide(2, "The board", "Every scored run, and what it cost.",
 """<table><tr><th>Team</th><th class="n2">Score</th><th class="n2">Models</th>
 <th class="n2">Calls / item</th><th class="n2">Tokens</th></tr>
 <tr class="hi"><td>MISHULTA</td><td class="n2">0.426</td><td class="n2">1</td>
     <td class="n2">2.22</td><td class="n2">2,529,549</td></tr>
 <tr><td>TheresNoFree</td><td class="n2">0.403</td><td class="n2">3</td>
     <td class="n2">1.90</td><td class="n2">1,334,513</td></tr>
 <tr><td>CouchPotato</td><td class="n2">0.254</td><td class="n2">2</td>
     <td class="n2">4.31</td><td class="n2">3,609,752</td></tr>
 <tr><td>LimitedBeanNoodle</td><td class="n2">0.253</td><td class="n2">—</td>
     <td class="n2">—</td><td class="n2">2,479,486</td></tr>
 <tr><td>MakeTheWorldBetter</td><td class="n2">0.170</td><td class="n2">1</td>
     <td class="n2 red">10.0</td><td class="n2">5,381,381</td></tr></table>"""))

B.append(slide(3, "The control experiment nobody designed",
 "Two teams, one model, opposite ends of the board.",
 """<div class="row">
 <div class="card"><div class="v grn">0.426</div><div class="l"><b>MISHULTA</b><br>gpt-oss-120b · <b>2.2 calls</b> per item</div></div>
 <div class="card"><div class="v red">0.170</div><div class="l"><b>MakeTheWorldBetter</b><br>gpt-oss-120b · <b>10.0 calls</b> per item</div></div></div>
 <div class="lead">Same weights, same questions, same 147 items. Their coding score was <b>2.6%</b> — 1 item
 out of 38. That reads less like "solved it badly" and more like <b>the answer never left in the required
 format</b>. Calling the model more did not buy accuracy; it bought fragmentation.</div>"""))

B.append(slide(4, "Where the 0.023 actually came from",
 "We lost coding. We won on two math questions.",
 """<table><tr><th>Track</th><th class="n2">Ours</th><th class="n2">TheresNoFree</th>
 <th class="n2">Δ items</th><th class="n2">Δ score</th></tr>
 <tr><td>coding</td><td class="n2">8 / 38</td><td class="n2">10 / 38</td>
     <td class="n2 red">−2</td><td class="n2 red">−0.0263</td></tr>
 <tr class="hi"><td>math</td><td class="n2">7 / 13</td><td class="n2">5 / 13</td>
     <td class="n2">+2</td><td class="n2">+0.0385</td></tr>
 <tr><td>generic</td><td class="n2">71.5 / 96</td><td class="n2">67.4 / 96</td>
     <td class="n2">+4.1</td><td class="n2">+0.0107</td></tr>
 <tr><td colspan="4"><b>Net</b></td><td class="n2 grn"><b>+0.0229</b></td></tr></table>
 <div class="lead">The gap between first and second is <b>0.023</b>. Math has only 13 items, so
 <b>one question there is worth 0.0192</b> — more than seven generic questions.</div>"""))

B.append(slide(5, "Mixing models did not pay", "The teams that mixed did worse on the tracks they mixed for.",
 """<table><tr><th>Team</th><th>Composition</th><th class="n2">generic</th></tr>
 <tr class="hi"><td>MISHULTA</td><td>gpt-oss only — <b>no Qwen at all</b></td><td class="n2">74.5%</td></tr>
 <tr><td>CouchPotato</td><td>Qwen 203 + gpt-oss 431</td><td class="n2">47.1%</td></tr>
 <tr><td>CouchPotato (1st run)</td><td>Qwen 219 + gpt-oss 327</td><td class="n2">29.8%</td></tr></table>
 <div class="lead">Our own practice runs did find a case where the small model wins — <b>Qwen3-32B matched
 gpt-oss on generic at 69% of the tokens.</b> But the submitted squad is shared across all three tracks,
 so we could not route generic separately. <b>The track's premise held in our lab and was blocked by the format.</b></div>"""))

B.append(slide(6, "What it actually cost us", "We were first on the benchmark and second on tokens.",
 """<div class="row">
 <div class="card"><div class="v red">6,218</div><div class="l">our input tokens / request</div></div>
 <div class="card"><div class="v">2,625</div><div class="l">TheresNoFree</div></div>
 <div class="card"><div class="v grn">1,518</div><div class="l">our output / request — <b>30% below theirs</b></div></div></div>
 <div class="quote">planner replied but produced no tasks, so the request was not decomposed.
Each agent was given the whole request instead.</div>
 <div class="lead">We forbade task splitting. The planner obeyed and returned nothing, so the runtime
 handed the <b>entire problem to the solver a second time</b>. One task — two full copies of the input.</div>"""))

B.append(slide(7, "What we would do next", "Fix the handoff, not the prompt.",
 """<ul>
 <li><b>Planner-as-solver.</b> Let the planner answer, and pass a short handoff instead of the whole problem again.
 On our numbers that removes most of the 2.37× input gap.</li>
 <li><b>Route generic to the small model.</b> Qwen matched gpt-oss there at 69% of the tokens — but the squad
 is shared across tracks, so this needs per-track agent selection driven by the one-shot prompt, not the planner.</li>
 <li><b>Stop predicting from practice.</b> We estimated 0.707 and scored 0.426. Twenty practice items do not
 forecast thirty-eight hidden ones.</li></ul>
 <div class="lead">None of this is a prompt tweak. <b>The endpoint is non-deterministic — the same prompt at
 temperature 0 produced different patches on 16 of 20 items</b> — so prompt A/B testing here measures noise.</div>"""))


def render(name: str, slides: list[str], title: str) -> None:
    html = (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title>'
            f"<style>{CSS}</style>{''.join(slides)}</html>")
    h = ROOT / f"{name}.html"
    h.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT / (name + '.pdf')}",
                    "--virtual-time-budget=3000", f"file://{h}"],
                   capture_output=True, timeout=180)
    pdf = ROOT / f"{name}.pdf"
    print(f"{name}: {len(slides)} slides · html {h.stat().st_size:,} B · "
          f"pdf {pdf.stat().st_size:,} B" if pdf.exists() else f"{name}: PDF 실패")


if __name__ == "__main__":
    render("deck_A_journey", A, "MISHULTA — How we cut it down")
    render("deck_B_comparative", B, "MISHULTA — Same model, 2.5x the score")
