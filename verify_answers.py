"""
Double-checks the answers in questions.json with a stronger model (re-solves each question text-only).
Disagreements are written to answer_check.json.  Add --apply to switch those questions to the new answer.

  python verify_answers.py              # check only
  python verify_answers.py --apply      # check and fix
Questions with a diagram, grid-in questions and questions whose answer came from a printed key (RWfull.pdf) are skipped.
"""
import argparse
import json
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from google import genai
from google.genai import types

PROMPT = """You are an expert Digital SAT tutor. Solve this question carefully and independently.
Work it out step by step internally, then reply with JSON only: {"answer": "A"|"B"|"C"|"D", "reason": "one short sentence"}.

{body}"""


def strip(s: str) -> str:
    return re.sub(r"<br\s*/?>", "\n", s or "")


def build_body(q: dict) -> str:
    p = q.get("passage")
    if isinstance(p, dict):
        ptxt = "\n\n".join(strip(p.get(k) or "") for k in ("text", "text1", "text2") if p.get(k))
    else:
        ptxt = strip(p or "")
    letters = "ABCD"
    opts = "\n".join(f"{letters[i]}) {strip(o.get('text') or '')}" for i, o in enumerate(q["options"]))
    return f"{ptxt}\n\n{strip(q['prompt'])}\n\n{opts}".strip()


def checkable(q: dict) -> bool:
    if q.get("type") != "MCQ" or not q.get("options") or len(q["options"]) != 4:
        return False
    if q.get("images") or any(o.get("image") or not (o.get("text") or "").strip() for o in q["options"]):
        return False
    if "RWfull.pdf" in q.get("sources", []):
        return False  # answer key came from the PDF itself
    return not any("hidden by watermark" in (o.get("text") or "") for o in q["options"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="questions.json")
    ap.add_argument("--model", default="gemini-2.5-pro")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--apply", action="store_true", help="Change correctOptionId where the checker disagrees")
    args = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("Set GEMINI_API_KEY first.")
    client = genai.Client(api_key=key)

    path = Path(args.file)
    raw = json.loads(path.read_text(encoding="utf-8"))
    qs = raw["questions"] if isinstance(raw, dict) else raw
    cache_path = Path(".verify_cache.json")
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}

    todo = [q for q in qs if checkable(q) and q["id"] not in cache]
    total = sum(1 for q in qs if checkable(q))
    print(f"{total} checkable questions ({total - len(todo)} already checked, {len(todo)} to go).")
    lock = threading.Lock()

    def work(q):
        for attempt in range(4):
            try:
                resp = client.models.generate_content(
                    model=args.model,
                    contents=PROMPT.replace("{body}", build_body(q)),
                    config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0),
                )
                ans = json.loads(resp.text)
                letter = str(ans.get("answer", "")).strip().upper()[:1]
                if letter in "ABCD" and letter:
                    with lock:
                        cache[q["id"]] = {"answer": letter, "reason": ans.get("reason", "")}
                        cache_path.write_text(json.dumps(cache), encoding="utf-8")
                        print(f"  checked {len(cache)}")
                    return
            except Exception as exc:
                print(f"  retry {q['id']}: {exc}")
        print(f"  FAILED {q['id']}")

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        list(ex.map(work, todo))

    diffs = []
    for q in qs:
        c = cache.get(q["id"])
        if not c or not checkable(q):
            continue
        ids = [o["id"] for o in q["options"]]
        mine = ids.index(q["correctOptionId"]) if q.get("correctOptionId") in ids else -1
        theirs = "ABCD".index(c["answer"])
        if mine != theirs:
            diffs.append({
                "id": q["id"], "prompt": strip(q["prompt"])[:140],
                "currentAnswer": "ABCD"[mine] if mine >= 0 else None,
                "checkerAnswer": c["answer"], "reason": c["reason"],
            })
            if args.apply:
                q["correctOptionId"] = ids[theirs]
                q["answerCorrectedBy"] = args.model

    Path("answer_check.json").write_text(json.dumps(diffs, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.apply:
        path.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done. {len(diffs)} disagreement(s) -> answer_check.json" + (" (applied to questions.json)" if args.apply else ""))


if __name__ == "__main__":
    main()
