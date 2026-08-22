# Cutting the squad to one agent was not enough

**Team MISHULTA** · JunctionX Korea 2026 × Lablup
Track — *Build the Best Agent Squad: Beat One Large Model with Multiple Small Models*

> We built a multi-agent squad, measured it, and then **took the agents away one by one**.
> The traces below are why.

---

## The one-line finding

Reducing the squad to a single agent removed only **half** the waste.
The planner kept splitting one problem into five — until we rewrote the instruction it reads.

| Configuration | Agents | Tasks the planner created, per run |
|---|---:|---|
| Router-3 | 3 | `2` |
| Specialist-4 | 4 | `1` `4` |
| Universal-Heavy-2 | 2 | `3` |
| Solo, old prompt | **1** | `1` `1` `1` **`3`** **`3`** **`5`** |
| **Solo, final prompt (submitted)** | **1** | **`1` `1` `1` `1` `1` `1`** |

Same model. Same problem. Only the wording of the one-shot prompt changed.

**Task splitting is what costs money.** Every extra task re-sends the entire problem and is
billed again. In our traces, split runs averaged **5,985 tokens** against **1,444** for
single-task runs.

---

## Why this matters for the score

The track allots **Token efficiency 30 / Visualization 30 / Benchmark 40**. Those are not
three separate problems. A squad that fragments its work spends more tokens (−30), produces
a trace nobody can follow (−30), and loses the answer format on the way out (−40).
One decision moves all three.

Public leaderboard, at the time of writing — every scored team, without exception:

| Team | Score | Total tokens | Requests / item |
|---|---:|---:|---:|
| TheresNoFree | 0.403 | 1,334,513 | 1.9 |
| LimitedBeanNoodle | 0.253 | 2,479,486 | — |
| CouchPotato | 0.186 | 3,381,586 | 3.7 |
| MakeTheWorldBetter | 0.170 | 5,381,381 | 10.0 |
| **MISHULTA (ours)** | *queued* | — | **1.0** |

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

## Benchmark, verified rather than assumed

Coding is half the weight, so we did not trust format checks. We ran the **official
SWE-bench Docker harness** on all 13 practice instances.

| | Result |
|---|---|
| SWE-bench Lite | **6 / 13** resolved (46.2 %) |
| LiveCodeBench | **7 / 7** |
| Coding track | **13 / 20 = 65 %** |
| Math (59 items) | 76.3 % |
| Generic (42 items) | 76.2 % |

One instance is unwinnable by design: `pydata__xarray-4493`. The official fix edits
`xarray/core/variable.py`, and that path **never appears anywhere in the provided context**.
The model had to reconstruct code it was never shown.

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
visualization/    single-file trace viewer + generator
measurements/     the harness used for every number above
prompts/          the three one-shot prompts        (published at the deadline)
squad/            the submitted .squad.json         (published at the deadline)
```

Prompts and the squad definition are held back until the submission deadline, then published
here in full.
