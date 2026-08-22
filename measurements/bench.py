#!/usr/bin/env python3
"""연습셋으로 모델/설정을 실측하는 하네스.

판정기의 합성 규칙(docs/contracts/composition-rule.md)을 그대로 재현한다:
  1. 우리 one-shot 프롬프트의 모든 {{TASK}} 를 아이템 본문으로 치환
  2. 줄바꿈을 \n 으로 정규화하고 뒤쪽 공백 제거
  3. 빈 줄 + REQUIRED OUTPUT 블록(원문 그대로) + 마지막 개행 추가

practice/<track>/<id>.txt 는 "프롬프트가 {{TASK}} 하나뿐일 때"의 합성 결과이므로,
거기서 본문과 REQUIRED OUTPUT 블록을 되짚어 분리할 수 있다.

사용 예:
  ./bench.py --track math --limit 20 --think off --samples 5
  ./bench.py --track math --limit 20 --think on  --samples 1
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRACTICE = ROOT / "practice"
RESULTS = ROOT / "results"
MARKER = "=== REQUIRED OUTPUT ==="

# 비용 배수 (주최측 공지) — 토큰효율 점수는 이 가중치로 계산된다
COST = {
    "furiosa-ai/Qwen3-32B-FP8": 1,
    "furiosa-ai/gpt-oss-120b": 2,
    "furiosa-ai/K-EXAONE-236B-A23B-NVFP4A16": 3,
}


def load_env() -> tuple[str, str]:
    """환경변수를 먼저 보고, 없으면 로컬 시크릿 파일로 떨어진다.

    공개 저장소에서 돌릴 때는 이렇게 쓴다:
        export LABLUP_BASE_URL=...  LABLUP_API_KEY=...
    """
    _url, _key = os.environ.get("LABLUP_BASE_URL"), os.environ.get("LABLUP_API_KEY")
    if _url and _key:
        return _url.rstrip("/"), _key

    env = ROOT.parent.parent.parent / ".secrets" / "lablup_junction.env"
    if not env.exists():
        raise SystemExit(
            "LABLUP_BASE_URL / LABLUP_API_KEY 를 환경변수로 설정하거나 "
            f"{env} 를 두세요."
        )
    conf = dict(
        line.split("=", 1)
        for line in env.read_text().splitlines()
        if "=" in line and not line.startswith("#")
    )
    return conf["LABLUP_BASE_URL"].rstrip("/"), conf["LABLUP_API_KEY"]


BASE_URL, API_KEY = load_env()


def split_item(raw: str) -> tuple[str, str]:
    """합성된 요청에서 (아이템 본문, REQUIRED OUTPUT 블록)을 분리."""
    i = raw.index(MARKER)
    return raw[:i].rstrip("\n"), raw[i:].rstrip("\n")


def compose(prompt: str, content: str, required: str) -> str:
    """판정기와 동일한 합성. prompt가 '{{TASK}}' 뿐이면 원본 .txt와 바이트 일치해야 한다."""
    body = prompt.replace("{{TASK}}", content)
    body = body.replace("\r\n", "\n").replace("\r", "\n")
    # 규칙은 "결과 전체의 뒤쪽 공백"만 제거한다. 줄마다 rstrip 하면
    # 코드 안의 유의미한 후행 공백이 깨져 SEARCH 블록이 파일과 불일치하게 된다.
    body = body.rstrip()
    return body + "\n\n" + required + "\n"


def chat(model: str, text: str, think: bool, max_tokens: int, temperature: float,
         want_logprobs: bool = False, effort: str | None = None) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": text}],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    if effort:
        # gpt-oss 는 출력의 98.8%가 추론토큰이고 프롬프트로는 통제되지 않는다(실측).
        # 이 API 파라미터가 유일하게 듣는 손잡이다.
        payload["reasoning_effort"] = effort
    if want_logprobs:
        # 엔드포인트가 logprobs 를 준다(실측). 추가 토큰 비용 0으로 신뢰도 신호를 얻는다.
        # ⚠️ logprobs 만 보내면 응답의 logprobs 가 null 이다. top_logprobs 를 같이 보내야 채워진다.
        payload["logprobs"] = True
        payload["top_logprobs"] = 1
    if not think:
        # Qwen3 계열은 chat template 인자로 추론을 끈다 (실측 확인: 600토큰 → 4토큰)
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt == 2:
                return {"error": str(e)}
            time.sleep(2 * (attempt + 1))
    return {"error": "unreachable"}


def last_boxed(text: str) -> str | None:
    r"""마지막 \boxed{...} 를 중괄호 짝을 세어 통째로 돌려준다.

    정규식 \boxed\{([^{}]*)\} 는 \boxed{\frac{11}{2}} 처럼 안에 중괄호가 있으면 깨진다.
    또 채점기(math_verify)는 \dfrac 을 맨몸으로 주면 파싱에 실패하고 \boxed 로
    감싸주면 통과한다(실측). 그래서 껍데기를 벗기지 않고 그대로 넘긴다.
    """
    start = text.rfind(r"\boxed{")
    if start < 0:
        return None
    i = start + len(r"\boxed{")
    depth = 1
    while i < len(text) and depth:
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
        i += 1
    return text[start:i] if depth == 0 else None


def extract(track: str, text: str) -> str | None:
    """트랙별 출력 계약대로 답을 뽑는다. 규격 원문: 여러 개면 '마지막 것'을 쓴다."""
    if track == "math":
        return last_boxed(text)
    if track == "generic":
        m = re.findall(r"ANSWER:\s*\(?([A-J])\)?", text, re.I)
        return m[-1].upper() if m else None
    if track == "coding":
        m = re.findall(r"\*\*\* PATCH START \*\*\*(.*?)\*\*\* PATCH END \*\*\*", text, re.S)
        return m[-1] if m else None
    return None


try:  # 주최측과 같은 채점기. 없으면 문자열 비교로 후퇴한다.
    from math_verify import parse as mv_parse, verify as mv_verify
except ImportError:  # pragma: no cover
    mv_parse = mv_verify = None


def math_equal(gold: str, pred: str | None) -> bool:
    """math_verify 로 채점. 답의 24/59 가 정수가 아닌 '식'이라 문자열 비교로는 안 된다."""
    if pred is None:
        return False
    if mv_verify is None:
        return gold.strip() == pred.strip()
    try:
        return bool(mv_verify(mv_parse(gold), mv_parse(pred)))
    except Exception:
        return False


def logprob_stats(lp: dict | None, text: str) -> dict:
    """토큰 logprob 로 신뢰도 지표를 뽑는다.

    셋을 따로 본다. 전체 평균은 서술이 길면 희석되므로, 답 부분만 보는 지표를
    따로 둔다. 최소값은 "가장 흔들린 한 토큰"이라 오답 탐지에 더 민감할 수 있다.
    """
    toks = (lp or {}).get("content") or []
    vals = [t.get("logprob") for t in toks if isinstance(t.get("logprob"), (int, float))]
    if not vals:
        return {}
    # 답 영역: 마지막 20토큰(형식 라인 + 답)을 근사로 본다
    tail = vals[-20:]
    return {
        "lp_mean": round(sum(vals) / len(vals), 5),
        "lp_min": round(min(vals), 5),
        "lp_tail_mean": round(sum(tail) / len(tail), 5),
        "lp_tail_min": round(min(tail), 5),
        "n_tokens": len(vals),
    }


def majority(track: str, votes: list[str]) -> str | None:
    r"""다수결. 수학은 문자열이 달라도 값이 같으면(\frac{11}{2} vs 5.5) 한 표로 묶는다."""
    if not votes:
        return None
    if track != "math":
        return max(set(votes), key=votes.count)
    buckets: list[list[str]] = []
    for v in votes:
        for b in buckets:
            if math_equal(b[0], v):
                b.append(v)
                break
        else:
            buckets.append([v])
    return max(buckets, key=len)[0]


def run_item(path: Path, track: str, prompt: str, args) -> dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    content, required = split_item(raw)
    text = compose(prompt, content, required)

    votes: list[str | None] = []
    tok_in = tok_out = tok_reason = 0
    errors = 0
    conf: list[dict] = []
    for _ in range(args.samples):
        d = chat(args.model, text, args.think == "on", args.max_tokens, args.temperature,
                 want_logprobs=args.logprobs, effort=args.effort)
        if "error" in d or "choices" not in d:
            errors += 1
            continue
        u = d.get("usage", {})
        tok_in += u.get("prompt_tokens", 0)
        tok_out += u.get("completion_tokens", 0)
        tok_reason += (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
        ch = d["choices"][0]
        msg = ch["message"]
        out = (msg.get("content") or "") or (msg.get("reasoning_content") or "")
        votes.append(extract(track, out))
        if args.logprobs:
            conf.append(logprob_stats(ch.get("logprobs"), out))

    valid = [v for v in votes if v is not None]
    final = majority(track, valid)

    return {
        "id": path.stem,
        "track": track,
        "final": final,
        "votes": valid,
        "format_miss": len(votes) - len(valid),
        "errors": errors,
        "prompt_tokens": tok_in,
        "completion_tokens": tok_out,
        "reasoning_tokens": tok_reason,
        "conf": conf,
    }


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--track", default="math", choices=["math", "generic", "coding"])
    p.add_argument("--model", default="furiosa-ai/Qwen3-32B-FP8")
    p.add_argument("--think", default="off", choices=["on", "off"])
    p.add_argument("--samples", type=int, default=1, help="self-consistency 샘플 수")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--max-tokens", type=int, default=2048)
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--prompt", default=None, help="기본값: prompts/<track>.txt")
    p.add_argument("--tag", default="", help="결과 파일 이름에 붙일 꼬리표")
    p.add_argument("--effort", default=None, choices=["low", "medium", "high"],
                   help="gpt-oss reasoning_effort — 추론 토큰을 직접 조인다")
    p.add_argument("--logprobs", action="store_true", help="토큰 logprob 수집(추가 비용 0)")
    p.add_argument("--ids", default=None, help="쉼표구분 item_id 만 실행 (에스컬레이션 측정용)")
    args = p.parse_args()

    prompt_path = Path(args.prompt) if args.prompt else ROOT / "prompts" / f"{args.track}.txt"
    prompt = prompt_path.read_text(encoding="utf-8")
    if "{{TASK}}" not in prompt:
        print("FATAL: 프롬프트에 {{TASK}} 가 없습니다 — 제출 무효 조건입니다.", file=sys.stderr)
        return 2

    items = sorted((PRACTICE / args.track).glob("*.txt"))
    if args.ids:
        want = {s.strip() for s in args.ids.split(",") if s.strip()}
        items = [p for p in items if p.stem in want]
    else:
        items = items[: args.limit]
    answers = {}
    ap = PRACTICE / "answers.json"
    if ap.exists():
        answers = json.loads(ap.read_text())

    print(
        f"track={args.track} model={args.model.split('/')[-1]} think={args.think} "
        f"samples={args.samples} items={len(items)} max_tokens={args.max_tokens}"
    )
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        rows = list(ex.map(lambda f: run_item(f, args.track, prompt, args), items))
    elapsed = time.time() - t0

    graded = scored = 0
    for r in rows:
        gt = (answers.get(r["id"]) or {}).get("answer")
        if gt is None:
            r["correct"] = None
            continue
        if args.track == "math":
            r["correct"] = math_equal(str(gt), r["final"])
        else:
            r["correct"] = (r["final"] or "").strip().upper() == str(gt).strip().upper()
        graded += 1
        scored += bool(r["correct"])

    cost_mult = COST.get(args.model, 1)
    tot_out = sum(r["completion_tokens"] for r in rows)
    tot_in = sum(r["prompt_tokens"] for r in rows)
    summary = {
        "track": args.track,
        "model": args.model,
        "think": args.think,
        "samples": args.samples,
        "items": len(rows),
        "graded": graded,
        "correct": scored,
        "accuracy": round(scored / graded, 4) if graded else None,
        "format_miss": sum(r["format_miss"] for r in rows),
        "errors": sum(r["errors"] for r in rows),
        "prompt_tokens": tot_in,
        "completion_tokens": tot_out,
        "reasoning_tokens": sum(r["reasoning_tokens"] for r in rows),
        "weighted_cost": (tot_in + tot_out) * cost_mult,
        "cost_per_item": round((tot_in + tot_out) * cost_mult / max(len(rows), 1), 1),
        "elapsed_s": round(elapsed, 1),
    }
    if graded:
        summary["acc_per_1k_cost"] = round(
            scored / graded / (summary["weighted_cost"] / 1000), 4
        )

    RESULTS.mkdir(exist_ok=True)
    tag = f"_{args.tag}" if args.tag else ""
    name = f"{args.track}_{args.model.split('/')[-1]}_think-{args.think}_n{args.samples}{tag}.json"
    (RESULTS / name).write_text(
        json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2)
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"→ results/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
