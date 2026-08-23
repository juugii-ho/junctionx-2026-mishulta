# One agent did not mean one model call

**Team MISHULTA** · JunctionX Korea 2026 × Lablup — **ranked #1, score 0.426**
Track — *Build the Best Agent Squad: Beat One Large Model with Multiple Small Models*

> We built a multi-agent squad, measured it, and took the agents away one by one.
> Then the scored run showed us what we had missed.

---

## The one-line finding

Reducing the squad to a single agent removed only **half** the waste.
The planner kept splitting one problem into five — until we rewrote the instruction it reads.
And when it finally stopped splitting, **the runtime sent the problem again anyway.**

| Configuration | Agents | Tasks the planner created, per run |
|---|---:|---|
| Router-3 | 3 | `2` |
| Specialist-4 | 4 | `1` `4` |
| Universal-Heavy-2 | 2 | `3` |
| Solo, old prompt | **1** | `1` `1` `1` **`3`** **`3`** **`5`** |
| **Solo, final prompt (submitted)** | **1** | **`1` `1` `1` `1` `1` `1`** |

Same model. Same problem. Only the wording of the one-shot prompt changed.

**Task splitting costs money — but stopping it turned out to cost money too.**
In our traces, split runs averaged **5,985 tokens** against **1,444** for single-task runs.
So we forbade splitting. The scored run then revealed the other half of the story:

```
planner replied but produced no tasks, so the request was not decomposed.
Each agent was given the whole request instead.
```

The planner obeyed us and produced nothing. The runtime fell back and **handed the entire
problem to the solver a second time**. One task, two full copies of the input.

That is why our input is **6,218 tokens per request against 2,625** for the team behind us,
while our *output* is only 70 % of theirs. **The surprise was not verbose output. It was
duplicated input.**

---

## Why this matters for the score

The track allots **Token efficiency 30 / Visualization 30 / Benchmark 40**. Those are not
three separate problems. A squad that fragments its work spends more tokens (−30), produces
a trace nobody can follow (−30), and loses the answer format on the way out (−40).
One decision moves all three.

Public leaderboard, at the time of writing — every scored team, without exception:

| Team | Score | Total tokens | Input / request | Requests / item |
|---|---:|---:|---:|---:|
| **MISHULTA (ours)** | **0.426** | 2,529,549 | **6,218** | **2.22** |
| TheresNoFree | 0.403 | 1,334,513 | 2,625 | 1.90 |
| CouchPotato | 0.254 | 3,609,752 | — | 4.31 |
| LimitedBeanNoodle | 0.253 | 2,479,486 | — | — |
| MakeTheWorldBetter | 0.170 | 5,381,381 | — | 10.0 |

We finished **first on the benchmark** — and second on tokens. Both facts matter below.

The team at the bottom ran **the same single model we did** (`gpt-oss-120b`) and called it
**ten times per item**. It scored **2.6 %** on coding. That number reads less like "solved it
badly" and more like "the answer never made it out in the required format."

This is a correlation across four teams, not a proof of causation — we cannot see their
traces. What we *can* show is our own measurement of the same idea, below.

---

## What we measured, including what failed

Every idea was decided by measurement, not by literature.

**Adopted**

| Change | Measured effect |
|---|---|
| Bank an answer early, overwrite it later | truncated answers **18 → 0**; math **28.8 % → 52.5 %** |
| Long stable prefix first, `{{TASK}}` last | prompt cache hit **43 % → 48 %** |
| One agent, and an instruction that forbids splitting | task count **5 → 1** |

**Rejected after measuring** — the literature supported all four

| Idea | Literature | Our result |
|---|---|---|
| Self-consistency (majority vote) | Wang 2022: GSM8K **+17.9 pp** | 3× tokens, **52.5 % → 45.8 %** (McNemar *p* = 0.344) |
| Cheap-model gate + escalation | FrugalGPT: 40–74 % cost cut | lost to the single strong model outright |
| logprob confidence to rescue the cascade | *r* = 0.59–0.66 reported | AUROC 0.743 achieved, still lost |
| Budget-in-the-prompt (TALE-EP) | GSM8K: 75.7 % fewer tokens | output 101,631 → 101,488 (**0.14 %**) |

The two changes that actually produced points were not about reasoning better. They were
about **letting a finished answer leave the building**.

---

## Benchmark: what we predicted, and what actually happened

We predicted **0.707**. We scored **0.426** — first place, and a bad prediction.

| Track | practice | **hidden** | drop |
|---|---:|---:|---:|
| coding | 65 % | **21.1 %** | **−43.9 pp** |
| math | 76.3 % | 53.8 % | −22.5 pp |
| generic | 76.2 % | **74.5 %** | **−1.7 pp** |

Only generic held. Estimating 38 hidden coding items from 20 practice items was not sound, and
we are recording that rather than quietly restating the number that survived.

The verification itself was still worth it — we ran the **official SWE-bench Docker harness** on
all 13 practice instances (6/13 resolved) instead of trusting format checks. It told us what
practice looked like. It did not tell us what hidden looked like.

One practice instance is unwinnable by design: `pydata__xarray-4493`. The official fix edits
`xarray/core/variable.py`, and that path **never appears anywhere in the provided context**.

### A trap worth reporting

The model wrote `path/to/file.py` as a patch path and scored zero. It was not hallucinating —
**that string is the placeholder in the task's own `REQUIRED OUTPUT` block.** It copied the
example. Unlike `<answer>` or `<letter>` in the other tracks, it has no angle brackets and
looks exactly like a real path. Our final prompt names that string and forbids it.

---

## The endpoint is not deterministic, and it changes how you can measure

Running the **same prompt twice at `temperature=0`**, the graded patch differed in
**16 of 20 items**. For `matplotlib-23476` the model edited a different file each time
(`backend_macosx.py` vs `backend_bases.py`).

The request does send `temperature: 0` — we checked the code. So on a 13-item set, a
one-item swing is 7.7 pp, and any single-run A/B comparison is noise. We stopped tuning
prompts by measurement at that point and said so, rather than reporting the noise as
improvement.

---

## Visualization

`visualization/index.html` — one file, no dependencies, no build step. Open it.

It replays the same request through five squad configurations side by side, shows where the
plans diverge, and exposes the raw `events.jsonl` stream underneath every number on screen.
Runs whose token totals were never recorded are shown as `—` rather than filled in.

```
open visualization/index.html
```

To rebuild after adding traces: `python3 visualization/build.py`

---

## Layout

```
prompts/          the three one-shot prompts, exactly as submitted
squad/            the submitted .squad.json + SHA256 manifest
deck/             pitch decks (A: journey, B: comparative)
visualization/    single-file trace viewer + full leaderboard analysis
measurements/     the harness used for every number above
```

**Everything we submitted is here, unedited.** The prompts and squad definition were held back
during the contest and published in full at the deadline. `squad/MANIFEST.sha256` verifies that
what is here is byte-for-byte what we submitted at 21:30 KST on 2026-08-22.

## How we got here

| When (KST) | What we built | Agents | What the trace showed |
|---|---|---:|---|
| 08/21 16:03 | Referee Squad | 7 | the planner invented work to give everyone |
| 08/21 21:23 | Referee Squad v2 | 3 | still split one problem into several |
| 08/22 01:04 | five candidates at once | 3·4·2·2·**1** | measured side by side |
| 08/22 09:33 | **4 agents = 5.3× tokens · 1 agent = 1.0×** | **1** | the one-agent build won on evidence |
| 08/22 15:12 | prompt rewritten in first-person-singular | 1 | task count 5 → **1** |
| 08/22 21:30 | **submitted — once, never repeated** | | |
| 08/23 00:49 | scored **0.426 · rank #1** | | |

We were four hours later than the first scored team. We spent those hours running the official
SWE-bench Docker harness on all 13 practice instances, because coding is half the weight and a
format check is not a test.
