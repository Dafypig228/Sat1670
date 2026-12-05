"""
Batch SAT Image/PDF Extraction & Deduplication Pipeline
Converts a folder of 400+ SAT images (and/or PDFs) into `questions.json` + `crops/*.webp`
compatible with `index.html`.
"""

import argparse
import difflib
import hashlib
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps
import imagehash
from taxonomy import normalize_question, dedupe

try:
    import pillow_heif  # enables iPhone .HEIC/.HEIF photos
    pillow_heif.register_heif_opener()
except ImportError:
    pillow_heif = None

try:
    import fitz  # PyMuPDF (optional, needed only if processing PDFs)
except ImportError:
    fitz = None

from google import genai
from google.genai import types

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".heic", ".heif"}
MAX_API_SIDE = 1800


def load_image(path: Path) -> Image.Image:
    """Open a photo, apply phone rotation (EXIF), convert to RGB."""
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")

EXTRACTION_PROMPT = """
You are an expert Digital SAT question extractor.
Inspect this image carefully. It may contain ONE or MORE SAT questions (or none if it is a cover/blank page).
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
1. Bounding boxes `diagramBox` use normalized 0..1000 coordinates [ymin, xmin, ymax, xmax] ONLY for figures/graphs/diagrams (NOT text or tables—convert tables to HTML <table>).
2. Set `shuffleOptions` to false if an option says "Both A and B", "All of the above", "Neither", or if `diagramBox` contains baked-in (A)/(B) letters.
3. For MCQ, if the image marks/circles the correct answer or has an answer key, set `correctOptionId`; otherwise solve it accurately and set `correctOptionId`.
4. Return valid JSON only.
""".strip()


def normalize_text(s: str) -> str:
    """Normalize prompt/options for stable deduplication."""
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = re.sub(r"\s+", " ", s).strip().lower()
    return s


def skeleton_text(s: str) -> str:
    """Replace numbers with '#' to detect twin/variant templates."""
    return re.sub(r"\b\d+(\.\d+)?\b", "#", normalize_text(s))


def crop_box(img: Image.Image, box: list[int] | None, out_path: Path) -> str | None:
    """Crop normalized [ymin, xmin, ymax, xmax] (0..1000) and compute perceptual hash."""
    if not box or len(box) != 4:
        return None
    ymin, xmin, ymax, xmax = [max(0, min(1000, int(v))) for v in box]
    if ymax <= ymin + 10 or xmax <= xmin + 10:
        return None
    w, h = img.size
    pad = 8
    left = max(0, int(xmin / 1000 * w) - pad)
    top = max(0, int(ymin / 1000 * h) - pad)
    right = min(w, int(xmax / 1000 * w) + pad)
    bottom = min(h, int(ymax / 1000 * h) + pad)
    crop = img.crop((left, top, right, bottom))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    crop.save(out_path, format="WEBP", quality=88)
    return str(imagehash.phash(crop))


def collect_inputs(input_dir: Path, work_dir: Path) -> list[tuple[Path, str]]:
    """Collect image files and render any PDFs into page PNGs."""
    items: list[tuple[Path, str]] = []
    for p in sorted(input_dir.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        if ext in {".heic", ".heif"} and pillow_heif is None:
            print(f"[skip] {p.name}: run `pip install pillow-heif` to read HEIC photos")
            continue
        if ext in IMAGE_EXTS:
            items.append((p, "Bluebook"))
        elif ext == ".pdf":
            if fitz is None:
                print(f"[skip PDF] PyMuPDF not installed, cannot render {p.name}")
                continue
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
    """Call Gemini Vision API with retries and parse JSON. Returns None on failure (not cached)."""
    img = load_image(img_path)
    img.thumbnail((MAX_API_SIDE, MAX_API_SIDE))
    for attempt in range(5):
        try:
            resp = client.models.generate_content(
                model=model,
                contents=[EXTRACTION_PROMPT, img],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                    thinking_config=types.ThinkingConfig(thinking_budget=0),
                ),
            )
            data = json.loads(resp.text)
            qs = data.get("questions", [])
            return qs if isinstance(qs, list) else []
        except Exception as exc:
            wait = 2 ** attempt
            print(f"  retry {attempt + 1}/5 for {img_path.name}: {exc} (wait {wait}s)")
            time.sleep(wait)
    return None


def deduplicate_and_build(raw_items: list[dict[str, Any]], crops_dir: Path) -> list[dict[str, Any]]:
    """Crop diagrams, compute stable content-hash IDs, deduplicate, and link twins."""
    exact_map: dict[str, dict[str, Any]] = {}
    ordered: list[dict[str, Any]] = []

    for item in raw_items:
        src_img_path = Path(item["_imagePath"])
        source_name = item["_sourceName"]
        img = load_image(src_img_path)

        q_phash = ""
        images = []
        if item.get("diagramBox"):
            tmp_name = f"tmp_{hashlib.md5((str(src_img_path) + item.get('prompt', '')).encode()).hexdigest()[:10]}.webp"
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
                opt_img_src = None
                if opt.get("diagramBox"):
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

        opt_text_sig = "|".join(normalize_text(o.get("text", "")) for o in (opts or []))
        sig_str = f"{normalize_text(item.get('prompt', ''))}||{opt_text_sig}||{q_phash}||{'|'.join(opt_phashes)}"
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
            "passage": item.get("passage"),
            "prompt": item.get("prompt", ""),
            "images": images,
            "shuffleOptions": bool(item.get("shuffleOptions", True)),
            "options": opts,
            "correctOptionId": item.get("correctOptionId"),
            "sprAccepted": item.get("sprAccepted"),
            "explanation": item.get("explanation"),
            "_skeleton": skeleton_text(item.get("prompt", "")),
        }
        normalize_question(clean_q)
        exact_map[qid] = clean_q
        ordered.append(clean_q)

    # Link twin/variant questions (similar skeleton text, different numbers/diagrams)
    vg_counter = 1
    for i in range(len(ordered)):
        if ordered[i]["variantGroupId"]:
            continue
        sk_i = ordered[i]["_skeleton"]
        if len(sk_i) < 20:
            continue
        matches = [ordered[i]]
        for j in range(i + 1, len(ordered)):
            if ordered[j]["section"] != ordered[i]["section"]:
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


def main():
    parser = argparse.ArgumentParser(description="Convert SAT photos (HEIC/JPG/PNG/PDF) into questions.json")
    parser.add_argument("--input", default="raw_photos", help="Folder with photos/PDFs (default: raw_photos)")
    parser.add_argument("--output", default="questions.json", help="Output JSON file path")
    parser.add_argument("--crops", default="crops", help="Output directory for cropped diagram WebPs")
    parser.add_argument("--cache", default=".pipeline_cache.json", help="Checkpoint cache file for resuming")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Gemini Vision model name")
    parser.add_argument("--workers", type=int, default=12, help="Parallel API requests")
    parser.add_argument("--batch", default=None, help="Batch label stored in questions.json")
    parser.add_argument("--from-cache", action="store_true", help="Skip API calls; build questions.json from photos already processed")
    parser.add_argument("--replace", action="store_true", help="Do not keep questions already in the output file")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY") or ("x" if args.from_cache else None)
    if not api_key:
        raise SystemExit("Please set GEMINI_API_KEY first (free key: https://aistudio.google.com/apikey).")

    input_dir = Path(args.input)
    if not input_dir.is_dir():
        raise SystemExit(f"Input folder not found: {input_dir}")
    crops_dir = Path(args.crops)
    cache_path = Path(args.cache)
    out_path = Path(args.output)

    cache: dict[str, list[dict[str, Any]]] = {}
    if cache_path.exists():
        cache = json.loads(cache_path.read_text(encoding="utf-8"))

    inputs = collect_inputs(input_dir, input_dir)
    todo = [(p, s) for p, s in inputs if str(p.resolve()) not in cache]
    if args.from_cache:
        todo = []
    print(f"Found {len(inputs)} photos/pages ({len(inputs) - len(todo)} cached, {len(todo)} to process).")

    client = genai.Client(api_key=api_key)
    lock = threading.Lock()
    failed: list[str] = []
    done = 0

    def work(item):
        nonlocal done
        img_path, source_name = item
        qs = extract_from_image(client, args.model, img_path)
        with lock:
            done += 1
            if qs is None:
                failed.append(img_path.name)
                print(f"[{done}/{len(todo)}] FAILED {img_path.name}")
            else:
                cache[str(img_path.resolve())] = qs
                cache_path.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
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

    # Keep previously imported questions (e.g. the RWfull.pdf ones) unless --replace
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
    seen = {q["id"] for q in existing if "id" in q}
    merged = dedupe(existing + [q for q in new_questions if q["id"] not in seen])

    out_path.write_text(
        json.dumps(
            {"batch": batch or "Photos", "updatedAt": datetime.now().astimezone().isoformat(timespec="seconds"), "questions": merged},
            indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Done! {len(merged)} questions in {out_path} ({len(merged) - len(existing)} new). Crops in {crops_dir}/.")
    if failed:
        print(f"{len(failed)} photo(s) failed - just run again to retry them: {', '.join(failed[:10])}")


if __name__ == "__main__":
    main()