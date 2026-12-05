import json
from pathlib import Path

p = Path("questions.json")
data = json.loads(p.read_text(encoding="utf-8"))
qs = data["questions"]

kept = []
removed = []

for q in qs:
    qid = q["id"]

    if qid == "q_33d3041b":
        q["correctOptionId"] = "o1"
        q["explanation"] = (
            "Rewriting 7x + 6y = 42 gives y = -(7/6)x + 7, which has the same slope -(7/6) "
            "as y = -(7/6)x + 6 but a different y-intercept, so the system has no solution."
        )

    elif qid == "rw_6c3f3e3b":
        target = "Since NEC’s founding in 1968, its workshops and performances have given Black playwrights, including Elder, a forum for their compelling stories."
        if "<u>" not in q["passage"]["text"]:
            q["passage"]["text"] = q["passage"]["text"].replace(target, f"<u>{target}</u>")

    elif qid == "rw_71f2aa39":
        target = "that would be impractical to display in a playable form"
        if "<u>" not in q["passage"]["text"]:
            q["passage"]["text"] = q["passage"]["text"].replace(target, f"<u>{target}</u>")

    elif qid == "q_e1dc52ae":
        q["isTricky"] = True
        q["trickyReason"] = "Quadratic vertex modeling: must solve for a from vertex + point before evaluating d(0)"

    elif qid == "q_c448268c":
        q["explanation"] = "Substitute y = 6 into 2ax + 8(6) = 84 to get ax = 18. Then 18 + 6b = 96 gives 6b = 78, so b = 13."

    elif qid == "q_3e2f519b":
        q["explanation"] = "Since the vertex is (3, -15) and the parabola crosses the x-axis twice, it opens upward (a > 0). Thus a + b + c = y(1) = 4a - 15 > -15, so -14 is the only valid option."

    elif qid == "q_1953849e":
        q["explanation"] = "Adding (14, 9) below the trend at the right end lowers the slope (t > p) and raises the y-intercept (r > s, so II is false). Only statement I must be true."

    # Убираем 2 оставшихся битых вопроса в отдельный список
    if qid in ("rw_625c3f8c", "q_a4dab116"):
        removed.append(q)
    else:
        kept.append(q)

data["questions"] = kept
data["count"] = len(kept)
p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"Готово! Осталось в questions.json: {len(kept)}, убрано битых: {[x['id'] for x in removed]}")