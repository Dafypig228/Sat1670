# SAT Paper Cram — Website & Batch Workflow

## 1. Publish Live on GitHub Pages (Free Website for Everyone)
1. Create a new repository on [GitHub](https://github.com/new) (e.g., `sat-cram`).
2. Upload/push this folder (raw photos in `raw_photos/` are automatically excluded by `.gitignore` so only the clean website + `questions.json` + `crops/` go online):
   ```bash
   git init
   git add .
   git commit -m "Initial SAT Cram site"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/sat-cram.git
   git push -u origin main
   ```
3. On GitHub, go to **Settings → Pages → Build and deployment**:
   - **Source:** `Deploy from a branch`
   - **Branch:** `main` / `/ (root)` → **Save**
4. Your site will be live at `https://YOUR_USERNAME.github.io/sat-cram/` in ~1 minute.

---

## 2. How Batches Work (Zero Progress Loss)
1. Put your photos inside `raw_photos/` (they stay local and won't be pushed to GitHub).
2. As soon as a batch is converted into `questions.json` + `crops/`, push the update:
   ```bash
   git add questions.json crops/
   git commit -m "Add Batch 1"
   git push
   ```
3. Everyone simply refreshes the website to see the new questions immediately—existing scores, stars, and notes stay safe because every question uses a stable hash ID.

---

## 3. Multi-User PC ↔ Phone Sync (Optional Free Cloud Sync)
1. Create a free project at [Supabase](https://supabase.com).
2. Open **SQL Editor** and run [`supabase_setup.sql`](./supabase_setup.sql).
3. Copy `sync-config.example.json` to `sync-config.json` and paste your **Project URL** and **anon public key**, then commit & push `sync-config.json`.
4. Each user opens `☰ Menu → 🔄 Sync` and enters their own personal **Sync Key** (e.g., `adil-dec-2026`) on their PC and phone—progress merges automatically by newest timestamp!

---

## 4. Local Preview / Optional Auto Pipeline
- **Local preview:** `python -m http.server 8080` → open `http://localhost:8080`
- **Optional Gemini API batch extractor:**
  ```bash
  pip install -r requirements.txt
  set GEMINI_API_KEY=your_key_here
  python pipeline.py --input ./raw_photos --output questions.json --crops crops
  ```
