"""
Batch SAT PDF/Image Extraction & Deduplication Pipeline
Converts a folder of PDFs (and/or images) into `questions.json` + `crops/*.webp`
compatible with `index.html`.
"""

import argparse
import difflib
import hashlib
import io
import json
import os
import re
import threading
import time
import html
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps
import imagehash
from taxonomy import normalize_question, dedupe

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pillow_heif = None

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

from google import genai
from google.genai import types

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".heic", ".heif"}
MAX_API_SIDE = 1200


def load_image(path: Path) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


EXTRACTION_PROMPT = """
You are an expert Digital SAT question extractor.
Inspect this image carefully. It may contain ONE or MORE SAT questions (or none if it is a cover page, blank page, or answer-key-only table).
Extract every complete question into a JSON object with key "questions": [ ... ].

Each item in "questions" MUST follow this schema:
{
  "section": "Math" | "RW",
  "module": "M1" | "M2",
  "domain": "Algebra" | "Advanced Math" | "Problem-Solving & Data" | "Geometry & Trig" | "Craft & Structure" | "Information & Ideas" | "Standard English Conventions" | "Expression of Ideas",
  "skill": "short skill name (2-5 words)",
  "difficulty": "Easy" | "Medium" | "Hard",
  "type": "MCQ" | "SPR",
  "isTricky": true | false,
  "trickyReason": "short label if isTricky (e.g. 'Catchy Math Trap', 'New Pattern') or null",
  "passage": null | {
    "format": "standard" | "paired" | "poetry" | "notes",
    "text": "for standard/poetry/notes (use <span class='blank-slot'>______</span> for blanks, <u>...</u> for underlined spans)",
    "text1": "only when format == paired",
    "text2": "only when format == paired"
  },
  "prompt": "question text with KaTeX math ($...$ inline, $$...$$ display) and native HTML <table> if a data table is present",
  "diagramBox": null | [ymin, xmin, ymax, xmax],
  "shuffleOptions": true | false,
  "options": null | [
    { "id": "o1", "text": "option text with $...$ math", "diagramBox": null | [ymin, xmin, ymax, xmax] },
    { "id": "o2", "text": "...", "diagramBox": null },
    { "id": "o3", "text": "...", "diagramBox": null },
    { "id": "o4", "text": "...", "diagramBox": null }
  ],
  "correctOptionId": "o1" | "o2" | "o3" | "o4" | null,
  "sprAccepted": null | {
    "display": "e.g. 2/3 (or .6666, .6667)",
    "values": [0.6666666667],
    "rational": [2, 3] | null
  },
  "explanation": "1-2 concise sentences explaining the solution or trap"
}

Rules:
1. STRIP all watermarks completely—including inline tags like "[ bluecorn.org ]", "[ meo ]", and diagonal background text—fixing spacing so words/sentences read naturally.
2. IGNORE all website/app UI clutter (timers, "Provided by Bluecorn", "Exit", "Next", "Question X of Y", "Telegram: ...").
3. Bounding boxes `diagramBox` use normalized 0..1000 coordinates [ymin, xmin, ymax, xmax] ONLY for figures/graphs/diagrams (NOT text or tables—convert data tables to HTML <table>).
4. Set `shuffleOptions` to false if an option says "Both A and B", "All of the above", "Neither", or if `diagramBox` contains baked-in (A)/(B) letters.
5. For MCQ, if the image prints an answer or circles/marks the correct answer, set `correctOptionId`; otherwise solve it accurately and set `correctOptionId`.
6. Return valid JSON only.
""".strip()


def clean_watermarks(text: str | None) -> str:
    if not text:
        return ""
    text = re.sub(r"\[\s*(bluecorn\.org|meo)\s*\]", "", text, flags=re.IGNORECASE)
    text = re.sub(r" +", " ", text)
    return text.strip()


def normalize_text(s: str | None) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def skeleton_text(s: str | None) -> str:
    return re.sub(r"\b\d+(\.\d+)?\b", "#", normalize_text(s))


def get_passage_str(p: Any) -> str:
    if isinstance(p, dict):
        return " ".join(filter(None, [p.get("text"), p.get("text1"), p.get("text2")]))
    return p or ""


def clean_passage_obj(p: Any) -> Any:
    if isinstance(p, dict):
        out = dict(p)
        for k in ("text", "text1", "text2"):
            if out.get(k):
                out[k] = clean_watermarks(out[k])
        return out
    if isinstance(p, str):
        return clean_watermarks(p)
    return p


def crop_box(img: Image.Image, box: list[int] | None, out_path: Path) -> str | None:
    if not box or len(box) != 4:
        return None
    ymin, xmin, ymax, xmax = [max(0, min(1000, int(v))) for v in box]
    if ymax <= ymin + 5 or xmax <= xmin + 5:
        return None
    w, h = img.size
    pad = 10
    left = max(0, int(xmin / 1000 * w) - pad)
    top = max(0, int(ymin / 1000 * h) - pad)
    right = min(w, int(xmax / 1000 * w) + pad)
    bottom = min(h, int(ymax / 1000 * h) + pad)
    crop = img.crop((left, top, right, bottom))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    crop.save(out_path, format="WEBP", quality=88)
    return str(imagehash.phash(crop))


def collect_inputs(input_dir: Path, work_dir: Path) -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []
    for p in sorted(input_dir.rglob("*")):
        if not p.is_file() or "_pdf_pages" in p.parts:
            continue
        ext = p.suffix.lower()
        if ext in {".heic", ".heif"} and pillow_heif is None:
            print(f"[skip] {p.name}: run `pip install pillow-heif` to read HEIC photos")
            continue
        if ext in IMAGE_EXTS:
            items.append((p, "Bluebook"))
        elif ext == ".pdf":
            if fitz is None:
                raise SystemExit(f"PyMuPDF not installed! Run: pip install pymupdf (needed for {p.name})")
            pdf_out = work_dir / "_pdf_pages" / p.stem
            pdf_out.mkdir(parents=True, exist_ok=True)
            doc = fitz.open(p)
            for idx, page in enumerate(doc):
                page_img = pdf_out / f"page_{idx + 1:03d}.png"
                if not page_img.exists():
                    pix = page.get_pixmap(dpi=180)
                    pix.save(page_img)
                items.append((page_img, p.name))
    return items


def extract_from_image(client: genai.Client, model: str, img_path: Path) -> list[dict[str, Any]] | None:
    img = load_image(img_path)
    img.thumbnail((MAX_API_SIDE, MAX_API_SIDE))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    img_part = types.Part.from_bytes(data=buf.getvalue(), mime_type="image/jpeg")

    cfg_kwargs: dict[str, Any] = {"response_mime_type": "application/json"}
    if "3.8" in model:
        cfg_kwargs["thinking_config"] = types.ThinkingConfig(thinking_level="LOW")

    for attempt in range(5):
        try:
            resp = client.models.generate_content(
                model=model,
                contents=[EXTRACTION_PROMPT, img_part],
                config=types.GenerateContentConfig(**cfg_kwargs),
            )
            data = json.loads(resp.text)
            qs = data.get("questions", [])
            return qs if isinstance(qs, list) else []
        except Exception as exc:
            wait = min(30, 2 ** attempt)
            print(f"  retry {attempt + 1}/5 for {img_path.name}: {exc} (wait {wait}s)")
            time.sleep(wait)
    return None

def build_search_text(passage_str: str, prompt: str, opts: list | None, explanation: str | None,
                      skill: str, domain: str, qid: str, sources: list[str]) -> str:
    opt_str = " ".join((o.get("text") or "") for o in (opts or []))
    raw = " ".join([qid, domain, skill, " ".join(sources), passage_str, prompt, opt_str, explanation or ""])
    raw = html.unescape(raw)
    # Strip HTML tags like <u>, <table>, <span...>
    raw = re.sub(r"<[^>]+>", " ", raw)
    # Normalize common LaTeX so both "2/3" and "frac" match
    raw = re.sub(r"\\frac\{([^}]+)\}\{([^}]+)\}", r" \1/\2 ", raw)
    raw = raw.replace("$", " ").replace("{", "").replace("}", "")
    # Normalize curly quotes / dashes to standard keyboard characters
    raw = raw.translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "—": "-", "–": "-"}))
    return re.sub(r"\s+", " ", raw).strip().lower()

def deduplicate_and_build(raw_items: list[dict[str, Any]], crops_dir: Path) -> list[dict[str, Any]]:
    exact_map: dict[str, dict[str, Any]] = {}
    ordered: list[dict[str, Any]] = []
    img_cache_path: Path | None = None
    img_cache_obj: Image.Image | None = None

    for item in raw_items:
        src_img_path = Path(item["_imagePath"])
        source_name = item["_sourceName"]
        prompt_text = clean_watermarks(item.get("prompt"))
        passage_obj = clean_passage_obj(item.get("passage"))
        passage_str = get_passage_str(passage_obj)

        # Load image only if needed for cropping, and reuse across questions on the same page
        needs_crop = bool(item.get("diagramBox")) or any(
            isinstance(o, dict) and o.get("diagramBox") for o in (item.get("options") or [])
        )
        img = None
        if needs_crop:
            if img_cache_path != src_img_path:
                img_cache_obj = load_image(src_img_path)
                img_cache_path = src_img_path
            img = img_cache_obj

        q_phash = ""
        images = []
        if img is not None and item.get("diagramBox"):
            tmp_name = f"tmp_{hashlib.md5((str(src_img_path) + prompt_text).encode()).hexdigest()[:10]}.webp"
            tmp_path = crops_dir / tmp_name
            ph = crop_box(img, item["diagramBox"], tmp_path)
            if ph:
                q_phash = ph
                final_name = f"d_{ph}.webp"
                final_path = crops_dir / final_name
                if not final_path.exists():
                    tmp_path.rename(final_path)
                else:
                    tmp_path.unlink(missing_ok=True)
                images.append({"src": f"crops/{final_name}"})

        opts = item.get("options")
        opt_phashes = []
        if isinstance(opts, list):
            for oi, opt in enumerate(opts):
                opt["text"] = clean_watermarks(opt.get("text"))
                opt_img_src = None
                if img is not None and opt.get("diagramBox"):
                    tmp_o = crops_dir / f"tmpo_{oi}_{hashlib.md5(str(src_img_path).encode()).hexdigest()[:8]}.webp"
                    oph = crop_box(img, opt["diagramBox"], tmp_o)
                    if oph:
                        opt_phashes.append(oph)
                        final_o = crops_dir / f"o_{oph}.webp"
                        if not final_o.exists():
                            tmp_o.rename(final_o)
                        else:
                            tmp_o.unlink(missing_ok=True)
                        opt_img_src = f"crops/o_{oph}.webp"
                opt["image"] = opt_img_src
                opt.pop("diagramBox", None)

        opt_text_sig = "|".join(normalize_text(o.get("text")) for o in (opts or []))
        sig_str = (
            f"{normalize_text(passage_str)}||{normalize_text(prompt_text)}||"
            f"{opt_text_sig}||{q_phash}||{'|'.join(opt_phashes)}"
        )
        qid = "q_" + hashlib.sha1(sig_str.encode("utf-8")).hexdigest()[:8]

        if qid in exact_map:
            existing = exact_map[qid]
            if source_name not in existing["sources"]:
                existing["sources"].append(source_name)
                existing["overlapCount"] = len(existing["sources"])
            continue

        clean_q = {
            "id": qid,
            "section": item.get("section", "Math"),
            "module": item.get("module", "M2"),
            "domain": item.get("domain", "Algebra"),
            "skill": item.get("skill", "General"),
            "difficulty": item.get("difficulty", "Medium"),
            "type": item.get("type", "MCQ"),
            "isTricky": bool(item.get("isTricky", False)),
            "trickyReason": item.get("trickyReason"),
            "overlapCount": 1,
            "sources": [source_name],
            "variantGroupId": None,
            "passage": passage_obj,
            "prompt": prompt_text,
            "images": images,
            "shuffleOptions": bool(item.get("shuffleOptions", True)),
            "options": opts,
            "correctOptionId": item.get("correctOptionId"),
            "sprAccepted": item.get("sprAccepted"),
            "explanation": clean_watermarks(item.get("explanation")) or None,
            "_skeleton": skeleton_text(prompt_text),
        }
        normalize_question(clean_q)
        exact_map[qid] = clean_q
        ordered.append(clean_q)

    # Link twin/variant Math questions (same template, different numbers/diagrams)
    vg_counter = 1
    for i in range(len(ordered)):
        if ordered[i]["section"] != "Math" or ordered[i]["variantGroupId"]:
            continue
        sk_i = ordered[i]["_skeleton"]
        if len(sk_i) < 20:
            continue
        matches = [ordered[i]]
        for j in range(i + 1, len(ordered)):
            if ordered[j]["section"] != "Math" or ordered[j]["variantGroupId"]:
                continue
            ratio = difflib.SequenceMatcher(None, sk_i, ordered[j]["_skeleton"]).ratio()
            if ratio >= 0.84:
                matches.append(ordered[j])
        if len(matches) > 1:
            vg_id = f"vg_{vg_counter:04d}"
            vg_counter += 1
            for m in matches:
                m["variantGroupId"] = vg_id

    for q in ordered:
        q.pop("_skeleton", None)
    return ordered


def load_cache(cache_path: Path) -> dict[str, list[dict[str, Any]]]:
    cache: dict[str, list[dict[str, Any]]] = {}
    if cache_path.exists():
        for line in cache_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                cache[rec["key"]] = rec["qs"]
            except Exception:
                continue
    return cache


def main():
    parser = argparse.ArgumentParser(description="Convert SAT PDFs/photos into questions.json")
    parser.add_argument("--input", default="raw_photos", help="Folder with PDFs/photos (default: raw_photos)")
    parser.add_argument("--output", default="questions.json", help="Output JSON file path")
    parser.add_argument("--crops", default="crops", help="Output directory for cropped diagram WebPs")
    parser.add_argument("--cache", default=".pipeline_cache.jsonl", help="Append-only checkpoint cache")
    parser.add_argument("--model", default="gemini-3.8-flash", help="Gemini Vision model (or gemini-3.5-flash-lite)")
    parser.add_argument("--workers", type=int, default=12, help="Parallel API requests")
    parser.add_argument("--batch", default=None, help="Batch label stored in questions.json")
    parser.add_argument("--from-cache", action="store_true", help="Skip API calls; rebuild from cache")
    parser.add_argument("--replace", action="store_true", help="Do not keep questions already in output file")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY") or ("x" if args.from_cache else None)
    if not api_key:
        raise SystemExit("Please set GEMINI_API_KEY first (https://aistudio.google.com/apikey).")

    input_dir = Path(args.input)
    if not input_dir.is_dir():
        raise SystemExit(f"Input folder not found: {input_dir}")
    crops_dir = Path(args.crops)
    cache_path = Path(args.cache)
    out_path = Path(args.output)

    cache = load_cache(cache_path)
    inputs = collect_inputs(input_dir, input_dir)
    todo = [(p, s) for p, s in inputs if str(p.resolve()) not in cache]
    if args.from_cache:
        todo = []
    print(f"Found {len(inputs)} pages/photos ({len(inputs) - len(todo)} cached, {len(todo)} to process).")

    client = genai.Client(api_key=api_key)
    lock = threading.Lock()
    failed: list[str] = []
    done = 0

    with cache_path.open("a", encoding="utf-8") as cache_file:
        def work(item):
            nonlocal done
            img_path, _ = item
            qs = extract_from_image(client, args.model, img_path)
            with lock:
                done += 1
                if qs is None:
                    failed.append(img_path.name)
                    print(f"[{done}/{len(todo)}] FAILED {img_path.name}")
                else:
                    key = str(img_path.resolve())
                    cache[key] = qs
                    cache_file.write(json.dumps({"key": key, "qs": qs}, ensure_ascii=False) + "\n")
                    cache_file.flush()
                    print(f"[{done}/{len(todo)}] {img_path.name}: {len(qs)} question(s)")

        ex = ThreadPoolExecutor(max_workers=max(1, args.workers))
        try:
            list(ex.map(work, todo))
        except KeyboardInterrupt:
            print("Interrupted - progress is saved; rerun to resume.")
            ex.shutdown(wait=False, cancel_futures=True)
        else:
            ex.shutdown()

    all_extracted: list[dict[str, Any]] = []
    for img_path, source_name in inputs:
        for q in cache.get(str(img_path.resolve()), []):
            q_copy = dict(q)
            q_copy["_imagePath"] = str(img_path)
            q_copy["_sourceName"] = source_name
            all_extracted.append(q_copy)

    new_questions = deduplicate_and_build(all_extracted, crops_dir)

    existing: list[dict[str, Any]] = []
    batch = args.batch
    if out_path.exists() and not args.replace:
        try:
            raw = json.loads(out_path.read_text(encoding="utf-8"))
            existing = raw["questions"] if isinstance(raw, dict) else raw
            if isinstance(raw, dict) and not batch:
                batch = raw.get("batch")
        except Exception:
            existing = []

    merged = dedupe(existing + new_questions)

    out_path.write_text(
        json.dumps(
            {
                "batch": batch or "PDFs",
                "updatedAt": datetime.now().astimezone().isoformat(timespec="seconds"),
                "questions": merged,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"Done! {len(merged)} questions in {out_path} ({len(merged) - len(existing)} net new). Crops in {crops_dir}/.")
    if failed:
        print(f"{len(failed)} page(s) failed - just run the same command again to retry them: {', '.join(failed[:10])}")


if __name__ == "__main__":
    main()