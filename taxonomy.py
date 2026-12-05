"""Normalizes skill/domain names so questions group cleanly (e.g. all vocab together)."""
import re

VOCAB = "Vocabulary (Words in Context)"


def _has(s: str, *keys: str) -> bool:
    return any(k in s for k in keys)


def _passage_text(q: dict) -> str:
    p = q.get("passage")
    if isinstance(p, dict):
        return " ".join(filter(None, [p.get("text"), p.get("text1"), p.get("text2")]))
    return p or ""


def _rw_skill_from_text(q: dict) -> str:
    """Guess the skill of a Reading & Writing question from its wording (used when skill is 'General')."""
    prompt = (q.get("prompt") or "").lower()
    passage = _passage_text(q).lower()
    opts = [(o.get("text") or "") for o in (q.get("options") or [])]
    both = prompt + " " + passage
    if _has(prompt, "most nearly mean"):
        return VOCAB
    if _has(prompt, "logical transition"):
        return "Transitions"
    if _has(prompt, "student wants", "student has taken", "notes"):
        return "Rhetorical Synthesis"
    if _has(prompt, "main purpose", "underlined sentence function", "function of the underlined", "overall structure"):
        return "Text Structure & Purpose"
    if _has(prompt, "conventions of standard english"):
        punct = sum(1 for o in opts if re.search(r"[,;:.\u2014\-]", o))
        same_words = len({re.sub(r"[^a-z ]", "", o.lower()).strip() for o in opts}) <= 2
        return "Boundaries (Punctuation)" if punct >= 3 and same_words else "Form, Structure & Sense"
    if "text 1" in both and "text 2" in both:
        return "Cross-Text Connections"
    if _has(prompt, "most logically completes", "support", "weaken", "strengthen", "illustrates the claim", "claim"):
        return "Command of Evidence"
    if _has(prompt, "most logical and precise word"):
        return VOCAB
    if _has(prompt, "main idea", "best states", "best describes"):
        return "Central Ideas & Details"
    return "Central Ideas & Details"


def _rw_skill(skill: str, q: dict) -> str:
    if skill in RW_DOMAIN:
        return skill
    s = skill.lower()
    if _has(s, "words in context", "vocab"):
        return VOCAB
    if _has(s, "textual function", "text structure", "purpose", "function of"):
        return "Text Structure & Purpose"
    if "cross-text" in s or "cross text" in s:
        return "Cross-Text Connections"
    if "transition" in s:
        return "Transitions"
    if _has(s, "synthesis", "notes"):
        return "Rhetorical Synthesis"
    if "evidence" in s:
        return "Command of Evidence"
    if "inference" in s:
        return "Inferences"
    if "central" in s:
        return "Central Ideas & Details"
    if _has(s, "bound", "punctuation", "syntax", "sentence structure"):
        return "Boundaries (Punctuation)"
    if _has(s, "verb", "agreement", "possessive", "plural", "form", "pronoun", "modifier", "sense"):
        return "Form, Structure & Sense"
    if s in ("general", ""):
        return _rw_skill_from_text(q)
    return skill.strip().title()


MATH_CANON = {"Systems of Linear Equations", "Linear Inequalities", "Exponential Functions", "Quadratics",
              "Equivalent Expressions", "Nonlinear Equations & Functions", "Linear Equations & Functions", "Percentages",
              "Ratios, Rates & Proportions", "Probability", "Scatterplots & Lines of Best Fit",
              "Inference & Margin of Error", "Statistics & Data", "Trigonometry", "Circles", "Area & Volume",
              "Lines, Angles & Triangles"}


def _math_skill(skill: str) -> str:
    if skill in MATH_CANON:
        return skill
    s = skill.lower()
    if _has(s, "histogram", "bar graph", "interpret", "read graph", "graph"):
        return "Statistics & Data"
    if _has(s, "parabola", "vertex", "x-intercept"):
        return "Quadratics"
    if "slope" in s or "word problem" in s:
        return "Linear Equations & Functions"
    if "radian" in s:
        return "Trigonometry"
    if "system" in s:
        return "Systems of Linear Equations"
    if "inequalit" in s:
        return "Linear Inequalities"
    if "exponential" in s:
        return "Exponential Functions"
    if "quadratic" in s:
        return "Quadratics"
    if _has(s, "equivalent", "polynomial", "rational expression"):
        return "Equivalent Expressions"
    if _has(s, "radical", "nonlinear", "non-linear", "function", "rational") and "linear function" not in s:
        return "Nonlinear Equations & Functions"
    if "linear" in s or _has(s, "rearranging", "solve", "equation"):
        return "Linear Equations & Functions"
    if "percent" in s:
        return "Percentages"
    if _has(s, "ratio", "proportion", "rate", "unit"):
        return "Ratios, Rates & Proportions"
    if "probab" in s:
        return "Probability"
    if _has(s, "scatter", "best fit", "trend"):
        return "Scatterplots & Lines of Best Fit"
    if _has(s, "margin", "sample", "survey", "inference"):
        return "Inference & Margin of Error"
    if _has(s, "mean", "median", "statistic", "data", "table", "standard deviation"):
        return "Statistics & Data"
    if "trig" in s or "sine" in s or "cosine" in s:
        return "Trigonometry"
    if "circle" in s:
        return "Circles"
    if _has(s, "area", "volume", "perimeter"):
        return "Area & Volume"
    if _has(s, "triangle", "angle", "line", "polygon", "similar", "geometry"):
        return "Lines, Angles & Triangles"
    return skill.strip().title() or "General"


RW_DOMAIN = {
    VOCAB: "Craft & Structure",
    "Text Structure & Purpose": "Craft & Structure",
    "Cross-Text Connections": "Craft & Structure",
    "Central Ideas & Details": "Information & Ideas",
    "Command of Evidence": "Information & Ideas",
    "Inferences": "Information & Ideas",
    "Transitions": "Expression of Ideas",
    "Rhetorical Synthesis": "Expression of Ideas",
    "Boundaries (Punctuation)": "Standard English Conventions",
    "Form, Structure & Sense": "Standard English Conventions",
}


MATH_DOMAIN = {
    "Linear Equations & Functions": "Algebra", "Systems of Linear Equations": "Algebra", "Linear Inequalities": "Algebra",
    "Exponential Functions": "Advanced Math", "Quadratics": "Advanced Math",
    "Nonlinear Equations & Functions": "Advanced Math", "Equivalent Expressions": "Advanced Math",
    "Percentages": "Problem-Solving & Data", "Ratios, Rates & Proportions": "Problem-Solving & Data",
    "Probability": "Problem-Solving & Data", "Scatterplots & Lines of Best Fit": "Problem-Solving & Data",
    "Inference & Margin of Error": "Problem-Solving & Data", "Statistics & Data": "Problem-Solving & Data",
    "Trigonometry": "Geometry & Trig", "Circles": "Geometry & Trig", "Area & Volume": "Geometry & Trig",
    "Lines, Angles & Triangles": "Geometry & Trig",
}


def normalize_question(q: dict) -> dict:
    """Set canonical skill + domain on a question (in place)."""
    if q.get("section") == "RW":
        q["skill"] = _rw_skill(q.get("skill") or "General", q)
        q["domain"] = RW_DOMAIN.get(q["skill"], q.get("domain") or "Reading & Writing")
    else:
        q["skill"] = _math_skill(q.get("skill") or "General")
        q["domain"] = MATH_DOMAIN.get(q["skill"], q.get("domain") or "Math")
    return q


def _n(s) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip().lower()

def _passage_text(q: dict) -> str:
    p = q.get("passage")
    if isinstance(p, dict):
        return " ".join(filter(None, [p.get("text"), p.get("text1"), p.get("text2")]))
    return p or ""


def content_key(q: dict) -> str:
    opts = "|".join(sorted(_n(o.get("text")) + _n(o.get("image")) for o in (q.get("options") or [])))
    imgs = "|".join(i.get("src", "") for i in (q.get("images") or []))
    return f"{_n(q.get('prompt'))}|{_n(_passage_text(q))}|{opts}|{imgs}"


def dedupe(questions: list) -> list:
    """Merge identical questions (same passage, prompt, options); keep every source and count overlaps."""
    seen: dict = {}
    out = []
    for q in questions:
        k = content_key(q)
        if k in seen:
            keep = seen[k]
            for s in q.get("sources", []):
                if s not in keep["sources"]:
                    keep["sources"].append(s)
            keep["overlapCount"] = len(keep["sources"])
            continue
        seen[k] = q
        out.append(q)
    return out
