# Measurement harness

`bench.py` is what produced every number in the root README.

```bash
python3 bench.py --track coding --model furiosa-ai/gpt-oss-120b \
  --think on --limit 20 --prompt <prompt file> --temperature 0
```

Notes that cost us time, recorded so they do not cost yours:

- `--temperature` defaults to **0.7**. Any A/B comparison run at the default is noise.
  Setting it to 0 does **not** make this endpoint deterministic either — we measured
  16 of 20 graded patches differing across two identical runs.
- `--workers 6` produced transport errors on the tail of a batch. `--workers 2` was clean.
- Coding predictions are SEARCH/REPLACE blocks; they must be converted to unified diffs
  before the official SWE-bench harness will accept them.
