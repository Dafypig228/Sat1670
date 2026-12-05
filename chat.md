# Minimalist SAT Prep Web App

---

## You

🎯 The Goal

Build a fast, minimalist Question & Answer website (matching the clean dark-mode
style of your screenshot—not a Digital SAT Bluebook clone) to help you memorize
SAT prediction questions and answers from multiple PDF sources.

⚙️ The Data Pipeline

  - PDFs \rightarrow AI \rightarrow Website: AI extracts questions from
    prediction PDFs into clean text (with LaTeX math and native tables) and
    crops any diagrams/drawings as images.
  - Auto-Deduplication: When AI adds new questions, it automatically excludes
    identical duplicates across PDFs while keeping track of how many sources
    each question appeared in (Overlap Counter).

✅ Everything Collected (Final Feature List)

1. Interface & Layout (Like Your Screenshot)

  - Minimalist Dark Q&A UI: Chunked tabs (1/2 • 26, 2/2 • 25), green/red
    progress bar, clickable numbered grid (1–26), Back / Next buttons, Repeat
    errors only, and Restart set.
  - Mobile-Friendly Thumb Mode: Clean one-handed layout for cramming on your
    phone.
  - Cram Sheet Icon: Toggle to view the active set as a scrollable Q&A sheet
    instead of 1-by-1 cards.

2. SAT Content & Rendering

  - Both SAT Question Types:
      - Multiple Choice (A/B/C/D)
      - SPR / Grid-in (typed Math answers, accepting equivalent forms like 3/4,
        0.75, .75)
  - KaTeX / MathJax: Clean rendering for fractions, roots, exponents, and
    equations.
  - Native Tables: Clean HTML/Markdown data tables instead of messy text or
    blurry crops.
  - Cropped Diagrams & Images:
      - Supported inside both the question prompt and inside A / B / C / D
        answer options.
      - Click-to-Zoom lightbox for small labels/numbers.
      - Smart Dark Mode (background toggle/inversion so white PDF crops don't
        blind you).
  - Module Indicator: Clear M1 / M2 badge on every question.

3. Top Bar: File Control, Grouping & Search

  - Include / Exclude PDF Sources: Toggle specific prediction files on or off.
  - SAT Tagging & Filters: Filter by official SAT domains/skills and by Module
    (M1 / M2).
  - Switchable Tab Grouping: Re-group tabs anytime By Topic, By File, or By
    Overlap.
  - All Mixed Tab: Cross-topic shuffled deck across active files.
  - Mock Module Builder: Build balanced 27 R&W / 22 Math sets from your enabled
    files.
  - Sorting + Overlap Counter: Show how many prediction files a question
    appeared in, and sort by Most Predicted First, shuffled, or default order.
  - Instant Search: Fast keyword search across your loaded questions.

4. Memorization & Persistence

  - Always-Shuffle Answers: A/B/C/D options shuffle every time (tracking the
    answer text, never the letter).
  - Fast Controls Near Назад / Дальше:
      - Show Answer (instant reveal)
      - Auto-Next (auto-advance when correct)
      - Auto Re-Queue (loop missed questions back into the current run)
  - Errors Only + Reset: Повторить только ошибки (repeat only wrong answers) and
    Начать набор заново (reset progress).
  - Saved Progress + Simple Sync: Answers save automatically in browser storage
    if you leave, plus a simple 1-step Cross-Device Sync (PC ↔ Mobile, e.g.,
    copy/paste sync code with zero backend complexity).

what is missing

---

## AI Studio

Your spec is already very strong and cohesive. What’s missing isn’t big flashy features—it’s **edge cases in SAT content, PDF pipeline traps, memorization mechanics, and state/sync architecture** that will break or frustrate you once you actually start cramming hundreds of questions.

Here is everything missing, grouped by where it hits you:

---

### 1. Data Pipeline & SAT Content Blind Spots (High-Risk Bugs)

* **Diagram-Aware Deduplication:** Prediction PDFs often share identical text (*"In the figure above, what is the value of $x$?"*) with **different** geometry diagrams or graphs. Text-only deduplication will falsely merge distinct questions. You also need **merge rules** when two PDFs have the same question, e.g., keeping the cleaner crop, keeping whichever version includes the answer key, or flagging conflicts.
* **Split / Missing / Wrong Answer Keys:** Prediction PDFs notoriously put all answers at the very end of the file (with Q1–27 resetting between M1 and M2), omit answers entirely, or have typos in the key. Missing from your pipeline/UI:
  * Linking end-of-PDF answer keys back to the right module + question number.
  * Storing **`sourceRef` metadata** (`{ file, page, originalNumber }`) on every question so if a crop or answer looks suspicious while cramming, you know exactly which PDF page to check.
  * A quick **Local Override / Flag / Personal Note** button on each question so you can fix a wrong key or jot a quick mnemonic without re-running the AI pipeline.
* **Brief Explanations ("Why is this right?"):** Even when memorizing, seeing a 1–2 line AI/source explanation (formula used, grammar rule, trap warning) after answering—or tucked behind a toggle—prevents rote memorization from failing if the real test tweaks a number.
* **R&W Formatting Edge Cases:** Digital SAT Reading & Writing needs clean rendering for:
  * **Paired passages** (`Text 1` / `Text 2`),
  * **Underlined spans** and `[1]` / `______` blanks (grammar & transitions),
  * **Bulleted Student Notes** (*Rhetorical Synthesis*),
  * **Poetry line breaks**.
* **SPR / Grid-in Validation Rules & Mobile Keypad:** Accepting `3/4`, `0.75`, `.75` isn't enough for Digital SAT SPR:
  * Must support **negative numbers**, **multiple valid answers** (e.g., `8 or -2`, or inequality ranges like `x > 4`), and Digital SAT decimal precision rules (e.g., `2/3` accepts `.6666`, `.6667`, `0.666`, `0.667`, but rejects `.67` or `0.66`; rejects `$`, `%`, commas, and mixed numbers like `3 1/2`).
  * On mobile, standard numeric keyboards (`inputmode="decimal"`) often lack `/` and `-` keys—you’ll want a tiny **custom math strip/pad** (`0–9`, `.`, `/`, `-`) right above or inside the SPR box.
* **Option-Shuffling Traps (`shuffleable: false`):** Your `Always-Shuffle Answers` feature will break if:
  * An answer option says *"Both A and B"*, *"All of the above"*, or *"Neither"*.
  * An AI-cropped option image accidentally includes the baked-in `(A) / (B) / (C) / (D)` label from the PDF.
  * Add a per-question `shuffleOptions: boolean` flag so the AI (or you) can lock order when needed.

---

### 2. Memorization Mechanics (Actually Remembering Before Test Day)

* **3-State Progress for `Auto Re-Queue`:** Right now you only have green/red. If you miss Q5, `Auto Re-Queue` loops it back, and you get it right on try #2—if it overwrites red with green, **"Повторить только ошибки" loses the fact that you struggled with it**. You need 3 states:
  * **Green** (Correct on 1st try)
  * **Amber/Yellow** (Missed, then fixed on retry)
  * **Red** (Still wrong)
* **Re-Queue Delay Spacing:** If `Auto Re-Queue` puts a missed question immediately next or at the very end of a tiny remaining list, you're only using 3-second short-term memory. Re-inserting it **+3 to +5 questions ahead** works far better for retention.
* **Bookmark / Star / "Lucky Guess" Toggle:** Sometimes you guess right and it turns green even though you don't actually know it. A quick **Star / Pin** button + **"Flagged Only"** filter lets you isolate lucky guesses and weak spots without having to intentionally fail them.
* **Multi-Day Mastery Filter ("Hide Mastered / Unseen Only"):** When cramming over several days across hundreds of questions, you need a quick filter for **Unseen**, **Weak / Missed**, or **Mastered** (e.g., 2–3 correct streaks in a row) so you aren't forced to grind questions you already know cold.
* **Interactive Cram Sheet Mode:** In Cram Sheet view, add a toggle for **"Hide Answers (Click to Peek)"** vs **"Show All Answers Highlighted"**—otherwise a scrollable sheet either spoils every answer immediately or doesn't let you test yourself.
* **Desktop Keyboard Shortcuts:** When grinding on PC, clicking with a mouse is slow. Add `1–4` / `A–D` to answer, `Enter`/`→` for Next, `←` for Back, `S` for Show Answer, `F` for Flag.
* **Strikethrough Eliminator:** Right-click (desktop) or small `✕` icon (mobile) on A/B/C/D options to dim/cross out eliminated choices while thinking.

---

### 3. Architecture, State & Sync Traps

* **Stable Content-Hash Question IDs:** **Critical:** If you add a new prediction PDF tomorrow and re-run the AI deduplicator, any array-index IDs (`q_1, q_2...`) will shift and corrupt all your saved `localStorage` progress. Every question needs a deterministic **content-hash ID** (e.g., short 6–8 char hash of normalized text/diagram) generated by the pipeline.
* **Global vs View-Scoped Progress:** Clarify how progress behaves when switching `Tab Grouping` (`By Topic` ↔ `By File` ↔ `By Overlap`) or toggling PDF sources:
  * Answer status should be saved **by Question ID globally**, not per tab/chunk, so re-grouping never wipes your answers.
  * Clarify whether `Начать набор заново` resets **only the active tab/chunk** or **all global progress** (having "Reset this set" vs "Reset all" avoids accidental wipes).
* **Top-Level Section Filter (`R&W` | `Math` | `All`):** You have Domains/Skills and `M1 / M2`, but adding an explicit **R&W / Math** toggle stops Math and Reading domains from cluttering the same filter bar.
* **Sync Code Compression, Merge vs Overwrite, and QR Code:**
  * Uncompressed JSON of 500+ answered questions + notes will produce a giant wall of text that breaks copy/paste or Telegram message limits. Use **compact short IDs + LZ-String/Deflate compression** to keep sync codes small.
  * Decide **Merge vs Overwrite** on import (using per-question timestamps so doing 30 questions on PC and 20 on your phone merges both instead of wiping one).
  * If the compressed payload fits under ~2 KB, adding a **QR Code** modal lets you point your phone camera at your PC screen for instant zero-copy sync.
* **Offline / PWA Support:** Since you plan to cram on mobile in Thumb Mode (transit, hallway outside the test center), caching the app shell + cropped diagram images as a **PWA / Service Worker** prevents broken diagrams on weak Wi-Fi/cellular.

---

### 4. Mock Module Builder & UI Consistency

* **Mock Builder Edge Cases:**
  * What happens if your active PDFs only have 16 unique Math questions instead of 22? (Handle shortages gracefully, and optionally prioritize unseen/weak questions).
  * **Optional "Exam Mode" Toggle** inside Mock Builder: hides instant green/red feedback + explanations until you finish the 27/22 questions, with an optional **32 min (R&W) / 35 min (Math) timer**.
  * Optional **official SAT domain distribution** weighting vs pure random draw.
* **Incremental Data Loading / Backup:** How does the website ingest newly processed PDFs? Keeping a clean versioned JSON structure + downloadable **JSON full backup** protects your personal notes and answer overrides.
* **UI Language Consistency:** Your spec mixes English (`Back / Next`, `Show Answer`) with Russian (`Назад / Дальше`, `Повторить только ошибки`, `Начать набор заново`). Pick one consistent UI language (or a simple RU/EN toggle) while keeping official SAT domains/skills in English.

---

**Top 4 things to lock in before building:**
1. **Deterministic short hash IDs** (so adding new PDFs doesn't break saved progress).
2. **Diagram-aware deduplication + `sourceRef` page tracking + wrong-key override**.
3. **3-state tracking (Green / Amber-Fixed / Red) + Flag/Star** so `Auto Re-Queue` and `Repeat errors` actually work together.
4. **R&W passage formatting + full Digital SAT SPR grading & mobile mini-keypad**.

---

## You

Diagram-Aware Deduplication yes
R&W Formatting Edge Cases yes
SPR / Grid-in Validation Rules & Mobile Keypad yes
Option-Shuffling Traps  yes
3-State Progress for Auto Re-Queue yes
Re-Queue Delay Spacing yes
Stable Content-Hash Question IDs yes
Global vs View-Scoped Progress yes
Top-Level Section Filter (R&W | Math | All) yes

Make so that you can deselect themes. Also make section: You should check these questions. Cuz most of people don't look at math at all, this section will add most catchy or new for sat questions

Offline / PWA Support yes

---

## AI Studio

Awesome — locking all of those in gives you a rock-solid, zero-blindspot blueprint.

Before the full updated spec, here is how your **two new requests** work in practice:

### 1. Theme Deselection (Exclude Mode)
* Instead of only letting you pick *one* topic at a time, every SAT domain/skill/theme renders as a **toggleable filter chip** (all selected by default).
* Tap any theme you already ace or want to skip (e.g., *Linear Equations* or *Transitions*) to **uncheck / exclude** it.
* Excluded themes immediately drop out of your active tabs, **`All Mixed`**, and the **Mock Module Builder**. Includes tiny **`All` / `None`** quick buttons.

### 2. "You Should Check These" Section (`⚡ Must-Check`)
Designed specifically so you don't accidentally ignore Math (or overlook sneaky new R&W patterns) while cramming:
* **Dedicated Top-Level Section / Tab:** Sits right alongside `All Mixed` (with a quick filter inside it like `Math Priority | R&W | All`, defaulting to spotlighting **Math** if you want).
* **AI Pipeline Auto-Flagging (`isMustCheck` + `checkReason`):** During extraction, the AI flags questions that fit high-signal patterns:
  1. **New / Rare SAT Archetypes:** Unfamiliar phrasing, brand-new 2025–2026 Digital SAT styles, or unusual setups.
  2. **Catchy / High-Trap Questions:** Problems that look easy at a glance so students skip them, but hide a classic trap (e.g., solving for $2x+1$ instead of $x$, weird constant $k$/no-solution rules, deceptive graph scales, tricky Desmos setups, subtle R&W logic twists).
  3. **High-Overlap + Tricky:** Appeared across multiple prediction PDFs *and* isn't a routine textbook drill.
* **Non-Spoiling Tag on the Card:** Displays a clean pill like `⚡ Must Check • New Pattern` or `⚡ Must Check • Trap` so you know *why* it's worth stopping for without spoiling the solution.
* **Manual Pin Option:** You can also toggle a question into/out of **Check These** yourself while studying.

---

# 📋 Final Master Spec (v2.0)

### 1. AI Data Pipeline (`PDFs → JSON + Cropped Images`)
* **Structured Extraction:** AI extracts clean text, KaTeX-ready LaTeX math, native HTML/Markdown tables, R&W special formatting (paired passages, underlined spans, `[1]` / `______` blanks, bulleted student notes, poetry line breaks), and crops diagrams/option figures cleanly.
* **Diagram-Aware Deduplication:** Matches questions using **normalized text + answer choices + diagram perceptual hash (pHash)**. Identical prompt text with *different* diagrams (e.g., geometry figures/graphs) stays separate instead of falsely merging.
* **Overlap Counter:** Tracks `sources[]` and `overlapCount` across PDFs.
* **Stable Content-Hash IDs:** Every question gets a deterministic short hash ID (e.g., `q_8f3a19c2`) derived from normalized content + diagram hash. Adding new prediction PDFs later **never shifts IDs or breaks saved progress**.
* **AI Metadata Flags per Question:**
  * `section`: `"RW"` | `"Math"`
  * `module`: `"M1"` | `"M2"`
  * `domain` & `skill` (official Digital SAT themes)
  * `shuffleOptions`: `boolean` (automatically `false` if options say *"All of the above"*, *"Both A and B"*, or contain baked-in `(A)/(B)` letters inside cropped images)
  * `isMustCheck`: `boolean` + `checkReason` tag (e.g., `"New Pattern"`, `"Catchy Trap"`, `"Unusual Math"`)

---

### 2. Interface & Layout (Minimalist Dark Mode + Thumb Mode)
* **Core Card UI:** Matches your clean dark Q&A style — chunked tabs (`1/2 • 26`, `2/2 • 25`), **3-color progress bar** (Green / Amber / Red), clickable numbered question grid, `Back / Next`, `Repeat errors only`, and `Reset set`.
* **Mobile Thumb Mode:** One-handed bottom-reachable navigation, answers, and controls.
* **Cram Sheet Toggle:** Switch the active set into a scrollable Q&A study sheet (with a quick hide/reveal answers toggle).
* **Offline / PWA Support:** Full installable Progressive Web App with cached app shell, fonts/KaTeX, JSON question bank, and cropped diagram assets so it works seamlessly offline (transit / outside test center).

---

### 3. SAT Content & Rendering
* **R&W Formatting Support:** Styled `Text 1` / `Text 2` paired passage blocks, clean underlines for grammar targets, distinct `[1]` / `______` blanks, bulleted rhetorical synthesis notes, and preserved poem line breaks.
* **Multiple Choice (A/B/C/D):** Always shuffles option text/images (never tracking letters), respecting `shuffleOptions: false` when locked.
* **SPR / Grid-In Validation & Mobile Keypad:**
  * Accepts equivalent forms (`3/4`, `0.75`, `.75`), negatives (`-1.5`, `-3/2`), multiple valid answers (e.g., `8` or `-2`), and enforces Digital SAT rounding/truncation precision (e.g., `2/3` accepts `.6666`, `.6667`, `0.666`, `0.667`; rejects `.67` or mixed numbers like `3 1/2`).
  * Built-in **compact math strip/keypad** (`0–9`, `.`, `/`, `-`) on mobile so you never get stuck without `/` or `-`.
* **Diagrams & Tables:** Native tables, Click-to-Zoom lightbox for diagrams (both in prompts and inside options), Smart Dark Mode toggle/inversion for white PDF crops, and M1/M2 badge on every card.

---

### 4. Top Bar: Filtering, Theme Deselection & Special Sections
* **Top-Level Section Filter:** `All` | `R&W` | `Math`
* **Deselect Themes (Exclude Chips):** Multi-toggle theme/skill pills—uncheck any topics you want to hide from your current deck, Mixed mode, and Mock Builder.
* **Include / Exclude PDF Sources:** Toggle specific prediction files on or off, plus M1/M2 filter.
* **`⚡ You Should Check These` Section:** Dedicated tab/mode highlighting catchy, trap-heavy, and novel SAT questions (with a `Math Priority` focus toggle).
* **Switchable Tab Grouping:** Re-group tabs anytime `By Topic`, `By File`, or `By Overlap`.
* **`All Mixed` Tab & `Mock Module Builder`:** Cross-topic shuffled deck + balanced 27 R&W / 22 Math mock builder from your active files & enabled themes.
* **Sorting & Instant Search:** Sort by Most Predicted First, Shuffled, or Default Order; fast keyword search across active questions.

---

### 5. Memorization Engine & Persistence
* **3-State Progress Tracking:**
  * **Green:** Solved correctly on 1st attempt
  * **Amber:** Missed first, then answered correctly on `Auto Re-Queue` retry
  * **Red:** Missed and not yet fixed
* **Smart `Auto Re-Queue` Spacing:** Missed questions re-insert **+3 to +5 questions ahead** in the current queue (instead of immediately next), forcing active recall.
* **Fast Controls Near `Назад / Дальше`:** `Show Answer`, `Auto-Next` (on correct), `Auto Re-Queue`.
* **`Повторить только ошибки` (Repeat Errors Only):** Pulls all **Red + Amber** questions from the active deck so questions you struggled on don't vanish just because you fixed them on try #2.
* **Global vs. View-Scoped Progress:**
  * Answer states save **globally by stable Question ID** in local storage—switching tab groupings (`By Topic` ↔ `By File` ↔ `By Overlap`) or filtering themes never loses your progress.
  * `Начать набор заново` resets only the currently active set/tab (with a separate "Reset All Progress" option in settings).
* **1-Step Cross-Device Sync:** Compact copy/paste sync code (PC ↔ Mobile) with zero backend needed.

---

### Next Step
Everything is now aligned and complete. How do you want to proceed?
1. **Build the website MVP first** (e.g., clean React / Next.js or Vite PWA with sample mock data matching all these specs so you can test the UI & mobile thumb mode right away), **or**
2. **Build the Python AI PDF Extraction & Deduplication Pipeline first** (so you can process your actual prediction PDFs into the exact JSON + cropped diagrams format), **or**
3. **Both together** (JSON schema + Python extractor + PWA frontend).

---

## You

Theme Deselection yes
"You Should Check These" Section  yes

what else we can add

---

## AI Studio

Since your core memorization engine is already tight, the best remaining additions are **high-ROI cramming accelerators**—things that solve real prediction-PDF annoyances and cut wasted time without bloating your minimalist UI.

Here are the highest-value features you could add next:

---

### 1. Smarter Filtering & Prediction Intelligence
* **Difficulty Tagging & Filter (`Easy | Medium | Hard`):** Prediction PDFs always include trivial Q1–Q4 warmups alongside brutal Module 2 killers. Letting AI tag difficulty lets you run **"Hard / M2-Trap Only"** sessions when you don't want to waste time on basics.
* **Twin / Variant Question Linking (`🔗 Similar Setup`):** Prediction PDFs often reuse the *exact same question template* with changed numbers (e.g., PDF A uses $k=5$, PDF B uses $k=7$). Exact duplicates merge into the **Overlap Counter**, while number-tweaked clones get linked with a small `🔗 Variant (2)` pill so you recognize the template on sight.
* **PDF Freshness / Date Weighting:** Tag each PDF batch with a date/priority (e.g., *Nov/Dec 2026* vs *older 2025 banks*) so you can sort or filter **Newest Predictions First**—and feed fresher questions higher into `You Should Check These`.

---

### 2. Faster Memorization & Active Solving
* **1-Line AI Takeaway (`💡 Why / Trap`) + Personal Micro-Note:** Not a long textbook lecture—just a collapsed (or post-answer) 1-sentence punchline (*"Trap: asks for $2x+1$, not $x$"* or *"R&W: comma splice"*), plus a tiny box to save your own 5-word mnemonic.
* **"Lucky Guess" Star (`★`) + Option Eliminator (`✕`):**
  * Tap `★` when you guessed right by luck so it stays in a **"Flagged"** filter without forcing you to mark it wrong.
  * Right-click (desktop) or tap a subtle `✕` (mobile) to dim/cross out eliminated A/B/C/D options while thinking.
* **Multi-Day Mastery Filter (`Unseen Only` / `Hide Mastered`):** Automatically hides questions you’ve answered right **2× in a row** across sessions—crucial once your bank grows to 400+ questions so you only drill your remaining blind spots.
* **Offline Mini-Scratchpad (Math Only) + 1-Tap Desmos Link:** A lightweight translucent/slide-up **finger/mouse scribble pad** built right onto Math cards so you can jot equations on your phone in Thumb Mode without paper (works 100% offline), plus an optional 1-tap **"Open Desmos"** button when online.

---

### 3. Prediction-PDF Quality Control & Test-Day Speed
* **Source Page Reference (`sourceRef`) + Instant Wrong-Key Fixer:** Prediction PDFs *always* contain a few answer-key typos or bad crops. Showing `Source: File_Name.pdf • p.14 #19` lets you verify anything suspicious, and an inline **"Edit Key / Flag Crop"** override fixes wrong answers in 2 taps locally.
* **Auto "Last-Minute Emergency Deck" (`⏱️ 30-Min Cram`):** One button auto-generates a ~25–30 question final sprint prioritizing:
  1. Your **Red & Amber** misses,
  2. **Highest-Overlap** questions across PDFs,
  3. Unseen **`⚡ You Should Check These`** questions.
* **Optional "Exam Mode" + Timer in Mock Builder:** Toggle off instant green/red feedback until you submit all 27 R&W / 22 Math questions, with an optional **32:00 / 35:00** countdown for pacing practice.
* **Desktop Keyboard Shortcuts:** `1–4` / `A–D` to answer, `←` / `→` (or `Enter`) to navigate, `S` to Show Answer, `F` to Flag—makes PC cramming ~3× faster.
* **QR Code + Smart-Merge Sync:** Instead of copying giant text blocks, show a scannable **QR code** on PC for your phone camera, and **merge by timestamp** (so solving 20 questions on your phone never overwrites the 50 you did on PC).

---

### My Top 5 Picks (Best Effort-to-Value Ratio)
If you want to keep the app ultra-clean and avoid feature creep, these 5 give the biggest boost:
1. **`sourceRef` + Wrong-Key Local Fixer** *(saves huge headaches with buggy PDFs)*
2. **Difficulty Filter (`Hard Only`)** *(pairs perfectly with `You Should Check These`)*
3. **1-Line AI Takeaway (`💡 Trap / Rule`)** *(stops fake memorization when numbers change)*
4. **`Unseen / Hide Mastered` + `★ Lucky Guess`** *(keeps multi-day cramming focused)*
5. **Desktop Keyboard Shortcuts + QR Smart-Merge Sync** *(huge daily QoL upgrade)*

Which of these do you want to mark `yes`?

---

## You

Difficulty Tagging & Filter yes
Twin / Variant Question Linking yes

---

## AI Studio

Awesome — those two fit cleanly together and make both the AI pipeline and the UI much smarter without adding clutter.

Here is how those two work in the system, followed by your **locked-in Final Blueprint + JSON Data Contract**:

---

### 1. How the Two New Additions Work

* **Difficulty Tagging & Filter (`Easy` | `Medium` | `Hard`):**
  * **AI Pipeline:** Tags every question `Easy`, `Medium`, or `Hard` based on conceptual steps, trap density, and module position (e.g., late M2 problems).
  * **UI:** Shows a compact badge on every card (`M2 • Hard`), adds multi-toggle `Easy / Medium / Hard` chips to your filter bar (so you can run **Hard Only** or exclude **Easy**), and helps the **Mock Module Builder** build balanced 27 R&W / 22 Math sets.

* **Twin / Variant Question Linking (`🔗 Variant`):**
  * **AI Pipeline (2-Tier Deduplication):**
    1. **Exact Match (Text + Options + Diagram pHash):** Merged into 1 card and increments `overlapCount`.
    2. **Twin / Variant (Same template/setup, tweaked numbers or wording):** Kept as separate practice cards so you still get fresh reps, but linked under a shared `variantGroupId`.
  * **UI:** Displays a clickable `🔗 Variant (2)` pill on the card to inspect or drill its twins back-to-back—plus an optional **"1 per Variant Group"** filter in `All Mixed` / `Mock Builder` when you want fast breadth instead of repeating the same template 3 times.

---

# ✅ Locked-In Final Spec (v3.0)

### 1. AI Extraction & Deduplication Pipeline (`PDF → JSON + Cropped PNGs`)
* **Clean Extraction:** Plain text + KaTeX LaTeX math, native HTML/Markdown tables, R&W special formatting (paired `Text 1 / Text 2`, underlined spans, `[1]` / `______` blanks, bulleted student notes, poetry line breaks), and cropped diagrams (for prompts and options).
* **Diagram-Aware 2-Tier Deduplication:**
  * Identical text + different diagram hash stays separate.
  * Exact matches merge (`sources[]` + `overlapCount`).
  * Number-tweaked clones stay separate and link via `variantGroupId`.
* **Stable Content-Hash IDs:** Deterministic short hash (`q_8f3a19c2`) generated from normalized text + answer + diagram pHash so adding new PDFs never breaks saved progress.
* **Smart AI Flags:** `section` (`RW`/`Math`), `module` (`M1`/`M2`), `domain`, `skill`, `difficulty` (`Easy`/`Medium`/`Hard`), `shuffleOptions` (`false` for *"All of the above"* or baked-in option letters), and `isMustCheck` + `checkReason` for **`You Should Check These`**.

### 2. Core Data Schema (Pipeline ↔ Website Contract)
```json
{
  "id": "q_8f3a19c2",
  "section": "Math",
  "module": "M2",
  "domain": "Algebra",
  "skill": "Linear equations in two variables",
  "difficulty": "Hard",
  "type": "MCQ",
  "isMustCheck": true,
  "checkReason": "Catchy Trap",
  "overlapCount": 3,
  "sources": ["Dec_Pred_1.pdf", "Dec_Pred_2.pdf", "Nov_Bank.pdf"],
  "variantGroupId": "vg_4a91",
  "passage": null,
  "prompt": "If $3x - y = 12$ and $8^x / 2^y = ?$ ...",
  "images": [{ "src": "crops/q_8f3a19c2.png", "darkInvert": true }],
  "shuffleOptions": true,
  "options": [
    { "id": "o1", "text": "$2^{12}$", "image": null },
    { "id": "o2", "text": "$4^4$", "image": null }
  ],
  "correctOptionId": "o1",
  "sprAccepted": null
}
```
*(For `"type": "SPR"`, `options` is `null` and `sprAccepted` holds normalized forms/targets, e.g. `["3/4", "0.75"]` with Digital SAT precision & negative-sign validation.)*

### 3. Website UI, Filtering & Memorization Engine
* **Minimalist Dark UI + Mobile Thumb Mode + Offline PWA:** Chunked tabs (`1/2 • 26`), 3-color progress bar, numbered grid, Cram Sheet toggle (scrollable Q&A sheet), Click-to-Zoom diagram lightbox, Smart Dark Mode inversion.
* **R&W + Math Rendering:** Native tables, KaTeX math, paired/poetry/underlined R&W formatting, A/B/C/D option shuffling (tracking option ID/content, never letter), SPR validator + mobile math keypad (`0–9`, `.`, `/`, `-`).
* **Top Bar & Grouping:**
  * Section filter (`All` | `R&W` | `Math`), `M1` / `M2`, Difficulty (`Easy` | `Medium` | `Hard`), and PDF Source toggles.
  * **Theme Deselection:** Multi-toggle chips to exclude/uncheck topics you want to skip.
  * **`⚡ You Should Check These`:** Dedicated section spotlighting catchy, trap-heavy, and novel SAT questions (especially Math).
  * **Tab Grouping:** Switch anytime `By Topic`, `By File`, or `By Overlap`, plus `All Mixed`, `🔗 Variant` linking, `Mock Module Builder` (27 R&W / 22 Math), Sorting (Most Predicted / Shuffled / Default), and Instant Search.
* **3-State Memorization & Persistence:**
  * **Green** (1st-try correct) / **Amber** (missed, fixed on retry) / **Red** (still wrong).
  * **`Auto Re-Queue` Spacing:** Missed cards re-insert **+3 to +5 cards ahead**.
  * **Controls:** `Show Answer`, `Auto-Next`, `Auto Re-Queue`, `Повторить только ошибки` (pulls **Red + Amber**), `Начать набор заново` (resets active chunk; progress saved **globally by stable Question ID**).
  * **Cross-Device Sync:** 1-step copy/paste sync code (PC ↔ Mobile).

---

### Ready to Build?
Tell me which part you want me to generate first:
1. **The Frontend PWA Website** (clean React + Vite + KaTeX + Tailwind dark-mode Q&A app with sample SAT data so you can use & test it right away), **or**
2. **The Python AI PDF Pipeline** (PDF page parsing, diagram auto-cropping, pHash diagram-aware deduplication, twin linking, and JSON export), **or**
3. **Both together** (project structure + full code for both pipeline and website).

---

## You

create a preview for website

---

## AI Studio

Here is a **complete, interactive single-file website preview** matching your locked-in v3.0 spec. It includes **14 realistic Digital SAT prediction questions** engineered to let you test every feature right away (KaTeX math, native tables, paired R&W passages, poetry, underlined grammar, SPR rational/repeating-decimal validation + mobile math keypad, white-crop SVG diagrams with Smart Dark Mode inversion + Click-to-Zoom, option-shuffling lock, Twin Variants, Theme Deselection, `⚡ You Should Check These`, Mock Module Builder, Cram Sheet view, Thumb Mode, 3-state Auto Re-Queue `+3` spacing, and Copy/Paste Sync).

### How to Open It
1. Copy the code below and save it as **`sat-cram-preview.html`**.
2. Double-click it to open directly in Chrome, Safari, or Edge (no server, npm, or build setup needed).

```html
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="theme-color" content="#0b0f17" />
  <title>SAT Prediction Q&A — Minimalist Preview</title>

  <!-- KaTeX for crisp Math rendering (gracefully falls back if offline) -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>

  <style>
    :root {
      --bg: #0b0f17;
      --surface: #121824;
      --surface-2: #182030;
      --surface-3: #212b40;
      --border: #253047;
      --text: #e6edf7;
      --muted: #8b9bb4;
      --accent: #60a5fa;
      --accent-soft: rgba(96, 165, 250, 0.14);
      --green: #22c55e;
      --green-soft: rgba(34, 197, 94, 0.15);
      --amber: #f59e0b;
      --amber-soft: rgba(245, 158, 11, 0.16);
      --red: #ef4444;
      --red-soft: rgba(239, 68, 68, 0.15);
      --purple: #a78bfa;
      --purple-soft: rgba(167, 139, 250, 0.14);
      --radius: 12px;
    }

    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0; padding: 0;
      background: var(--bg); color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
      font-size: 15px; line-height: 1.5;
    }

    button, input, select, textarea {
      font: inherit; color: inherit;
    }
    button {
      cursor: pointer; border: 1px solid var(--border);
      background: var(--surface-2); border-radius: 9px;
      padding: 7px 12px; transition: all 0.14s ease;
      display: inline-flex; align-items: center; gap: 6px;
    }
    button:hover { background: var(--surface-3); border-color: #364768; }
    button:active { transform: scale(0.98); }
    button:disabled { opacity: 0.42; cursor: not-allowed; transform: none; }
    button.active {
      background: var(--accent-soft); border-color: var(--accent); color: #bfdbfe;
    }
    button.danger { border-color: rgba(239,68,68,0.45); color: #fca5a5; }
    button.danger:hover { background: var(--red-soft); }
    button.must-active {
      background: var(--amber-soft); border-color: var(--amber); color: #fde68a;
    }

    .app-shell {
      max-width: 960px; margin: 0 auto; padding: 14px 14px 90px;
    }

    /* Header & Top Controls */
    .top-header {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 10px; margin-bottom: 12px;
    }
    .brand {
      display: flex; align-items: center; gap: 10px;
    }
    .brand-dot {
      width: 10px; height: 10px; border-radius: 50%;
      background: var(--accent); box-shadow: 0 0 12px var(--accent);
    }
    .brand h1 { margin: 0; font-size: 16px; font-weight: 700; letter-spacing: -0.01em; }
    .brand span { font-size: 12px; color: var(--muted); }

    .header-actions { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .icon-btn { padding: 6px 10px; font-size: 13px; }

    /* Control Panel */
    .panel {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 12px; margin-bottom: 12px;
    }
    .row {
      display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    }
    .row + .row { margin-top: 9px; padding-top: 9px; border-top: 1px solid rgba(255,255,255,0.05); }

    .seg-group {
      display: inline-flex; background: var(--bg); padding: 3px;
      border-radius: 10px; border: 1px solid var(--border); gap: 2px;
    }
    .seg-group button {
      border: none; background: transparent; padding: 5px 10px;
      font-size: 12.5px; border-radius: 7px; color: var(--muted);
    }
    .seg-group button.active {
      background: var(--surface-3); color: var(--text); font-weight: 600;
    }

    .search-box {
      flex: 1; min-width: 180px; position: relative;
    }
    .search-box input {
      width: 100%; background: var(--bg); border: 1px solid var(--border);
      border-radius: 9px; padding: 6px 10px 6px 30px; font-size: 13px;
      outline: none;
    }
    .search-box input:focus { border-color: var(--accent); }
    .search-box::before {
      content: "⌕"; position: absolute; left: 10px; top: 50%;
      transform: translateY(-52%); color: var(--muted); font-size: 15px;
    }

    select.mini-select {
      background: var(--bg); border: 1px solid var(--border);
      border-radius: 9px; padding: 6px 9px; font-size: 12.5px; outline: none;
    }

    .filter-label {
      font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.05em;
      color: var(--muted); margin-right: 4px; font-weight: 600;
    }

    .chip {
      padding: 4px 10px; border-radius: 999px; font-size: 12px;
      border: 1px solid var(--border); background: var(--surface-2);
      color: var(--text); user-select: none;
    }
    .chip.active { background: var(--accent-soft); border-color: var(--accent); color: #dbeafe; }
    .chip.excluded {
      background: transparent; border-style: dashed; border-color: #2f3b52;
      color: #60708b; text-decoration: line-through;
    }
    .chip-action {
      font-size: 11px; padding: 2px 7px; border-radius: 6px; color: var(--muted);
      background: transparent;
    }

    .collapsible-filters { display: none; }
    .collapsible-filters.open { display: block; margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--border); }

    /* Chunked Tabs */
    .tabs-bar {
      display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; margin-bottom: 10px;
      scrollbar-width: thin;
    }
    .tab-pill {
      white-space: nowrap; padding: 6px 12px; border-radius: 10px; font-size: 12.5px;
      background: var(--surface); border: 1px solid var(--border); color: var(--muted);
    }
    .tab-pill.active {
      background: var(--surface-3); border-color: var(--accent); color: var(--text); font-weight: 600;
    }
    .tab-count {
      font-size: 11px; opacity: 0.78; margin-left: 4px;
    }

    /* Progress Bar & Numbered Grid */
    .progress-wrap {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 10px 12px; margin-bottom: 12px;
    }
    .progress-stats {
      display: flex; justify-content: space-between; align-items: center;
      font-size: 12px; color: var(--muted); margin-bottom: 7px; flex-wrap: wrap; gap: 6px;
    }
    .stat-dots { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
    .dot-item { display: inline-flex; align-items: center; gap: 5px; }
    .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
    .dot.g { background: var(--green); }
    .dot.a { background: var(--amber); }
    .dot.r { background: var(--red); }
    .dot.u { background: #3b4761; }

    .tri-bar {
      height: 7px; border-radius: 999px; background: #1e2738;
      overflow: hidden; display: flex; margin-bottom: 10px;
    }
    .tri-seg { height: 100%; transition: width 0.25s ease; }
    .tri-seg.g { background: var(--green); }
    .tri-seg.a { background: var(--amber); }
    .tri-seg.r { background: var(--red); }

    .num-grid {
      display: flex; flex-wrap: wrap; gap: 5px;
    }
    .num-cell {
      width: 32px; height: 30px; padding: 0; justify-content: center;
      font-size: 12px; font-weight: 600; border-radius: 7px;
      background: var(--bg); border: 1px solid var(--border); color: var(--muted);
      position: relative;
    }
    .num-cell.correct { background: var(--green-soft); border-color: rgba(34,197,94,0.55); color: #86efac; }
    .num-cell.fixed { background: var(--amber-soft); border-color: rgba(245,158,11,0.55); color: #fcd34d; }
    .num-cell.wrong { background: var(--red-soft); border-color: rgba(239,68,68,0.55); color: #fca5a5; }
    .num-cell.current {
      box-shadow: 0 0 0 2px var(--accent); border-color: var(--accent); color: #fff;
    }
    .num-cell.must-dot::after {
      content: ""; position: absolute; top: 3px; right: 3px;
      width: 5px; height: 5px; border-radius: 50%; background: var(--amber);
    }

    /* Main Question Card */
    .q-card {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 14px; padding: 16px; margin-bottom: 12px;
    }
    .q-meta {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 8px; margin-bottom: 12px; padding-bottom: 10px;
      border-bottom: 1px solid rgba(255,255,255,0.06);
    }
    .badge-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .badge {
      font-size: 11.5px; padding: 3px 8px; border-radius: 6px; font-weight: 600;
      background: var(--surface-3); border: 1px solid var(--border); color: var(--text);
    }
    .badge.m1 { color: #93c5fd; border-color: rgba(96,165,250,0.35); }
    .badge.m2 { color: #c4b5fd; border-color: rgba(167,139,250,0.35); }
    .badge.diff-Easy { color: #86efac; background: rgba(34,197,94,0.1); border-color: rgba(34,197,94,0.3); }
    .badge.diff-Medium { color: #fde68a; background: rgba(245,158,11,0.1); border-color: rgba(245,158,11,0.3); }
    .badge.diff-Hard { color: #fca5a5; background: rgba(239,68,68,0.1); border-color: rgba(239,68,68,0.3); }
    .badge.must {
      background: var(--amber-soft); border-color: rgba(245,158,11,0.5); color: #fde68a;
    }
    .badge.overlap {
      background: rgba(56,189,248,0.12); border-color: rgba(56,189,248,0.35); color: #7dd3fc;
    }
    .badge.variant-btn {
      cursor: pointer; background: var(--purple-soft); border-color: rgba(167,139,250,0.45); color: #ddd6fe;
    }
    .badge.variant-btn:hover { background: rgba(167,139,250,0.24); }
    .badge.lock { color: #cbd5e1; font-size: 11px; }

    .q-sources {
      font-size: 11.5px; color: var(--muted); margin-bottom: 10px;
    }

    /* R&W Formatting */
    .rw-passage {
      background: #0d131f; border: 1px solid var(--border);
      border-radius: 10px; padding: 12px 14px; margin-bottom: 14px;
      font-size: 14.5px; line-height: 1.65; color: #dbe5f4;
    }
    .rw-paired {
      display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px;
    }
    @media (max-width: 680px) {
      .rw-paired { grid-template-columns: 1fr; }
    }
    .rw-text-box {
      background: #0d131f; border: 1px solid var(--border);
      border-radius: 10px; padding: 11px 13px; font-size: 14px; line-height: 1.6;
    }
    .rw-text-label {
      font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
      color: var(--accent); margin-bottom: 5px;
    }
    .rw-poetry { white-space: pre-line; font-family: Georgia, "Times New Roman", serif; font-size: 15px; }
    .rw-notes ul { margin: 6px 0 0; padding-left: 18px; }
    .rw-notes li { margin-bottom: 5px; }
    .q-prompt u { text-decoration-thickness: 2px; text-underline-offset: 3px; text-decoration-color: var(--accent); }
    .rw-passage u { text-decoration-thickness: 2px; text-underline-offset: 3px; text-decoration-color: var(--accent); }
    .blank-slot {
      display: inline-block; min-width: 64px; border-bottom: 2px solid var(--accent);
      text-align: center; font-weight: 600; color: var(--accent); padding: 0 4px;
    }

    .q-prompt {
      font-size: 15.5px; line-height: 1.62; margin-bottom: 14px;
    }

    /* Native Table */
    .q-card table, .cram-item table {
      width: 100%; border-collapse: collapse; margin: 12px 0;
      font-size: 13.5px; background: #0d131f; border-radius: 8px; overflow: hidden;
    }
    .q-card th, .q-card td, .cram-item th, .cram-item td {
      border: 1px solid var(--border); padding: 7px 10px; text-align: center;
    }
    .q-card th, .cram-item th {
      background: var(--surface-3); font-weight: 600; color: #dbeafe;
    }

    /* Diagrams + Smart Dark Mode */
    .diagram-wrap {
      margin: 12px 0; text-align: center;
    }
    .diagram-box {
      display: inline-block; position: relative; max-width: 100%;
      border: 1px solid var(--border); border-radius: 10px; overflow: hidden;
      background: #ffffff; cursor: zoom-in;
    }
    .diagram-box img {
      display: block; max-width: 100%; max-height: 270px; margin: 0 auto;
      transition: filter 0.2s ease;
    }
    body.smart-dark-crops .diagram-box { background: #141b29; }
    body.smart-dark-crops .diagram-box img,
    body.smart-dark-crops .opt-img {
      filter: invert(0.91) hue-rotate(180deg) contrast(1.06);
    }
    .zoom-hint {
      position: absolute; bottom: 6px; right: 6px;
      background: rgba(11,15,23,0.75); color: #fff;
      font-size: 11px; padding: 2px 7px; border-radius: 6px;
      pointer-events: none;
    }

    /* Options */
    .options-list {
      display: grid; gap: 9px;
    }
    .options-grid-2 {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    @media (max-width: 600px) {
      .options-grid-2 { grid-template-columns: 1fr; }
    }

    .opt-btn {
      width: 100%; text-align: left; justify-content: flex-start; align-items: center;
      padding: 11px 13px; border-radius: 11px; background: var(--surface-2);
      border: 1px solid var(--border); gap: 11px; min-height: 48px;
      position: relative;
    }
    .opt-btn:hover:not(:disabled) { border-color: #465a82; background: #1c263a; }
    .opt-letter {
      width: 26px; height: 26px; border-radius: 7px; flex-shrink: 0;
      display: inline-flex; align-items: center; justify-content: center;
      background: var(--bg); border: 1px solid var(--border);
      font-weight: 700; font-size: 12.5px; color: var(--muted);
    }
    .opt-content { flex: 1; display: flex; flex-direction: column; gap: 6px; }
    .opt-img-wrap {
      position: relative; display: inline-block; max-width: 190px;
      background: #fff; border-radius: 7px; overflow: hidden; border: 1px solid var(--border);
    }
    body.smart-dark-crops .opt-img-wrap { background: #141b29; }
    .opt-img { display: block; width: 100%; height: auto; }
    .opt-zoom-btn {
      position: absolute; top: 4px; right: 4px; padding: 2px 6px; font-size: 11px;
      background: rgba(11,15,23,0.78); color: #fff; border: none; border-radius: 5px;
    }

    .opt-btn.opt-correct {
      background: var(--green-soft); border-color: var(--green); color: #ecfdf5;
    }
    .opt-btn.opt-correct .opt-letter { background: var(--green); color: #052e16; border-color: var(--green); }
    .opt-btn.opt-wrong {
      background: var(--red-soft); border-color: var(--red); color: #fef2f2;
    }
    .opt-btn.opt-wrong .opt-letter { background: var(--red); color: #fff; border-color: var(--red); }

    /* SPR Grid-in */
    .spr-box {
      background: #0d131f; border: 1px solid var(--border);
      border-radius: 12px; padding: 14px;
    }
    .spr-input-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .spr-input {
      flex: 1; min-width: 160px; max-width: 240px;
      background: var(--surface); border: 1.5px solid var(--border);
      border-radius: 10px; padding: 10px 13px; font-size: 18px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; letter-spacing: 0.04em;
      outline: none;
    }
    .spr-input:focus { border-color: var(--accent); }
    .spr-input.valid-ok { border-color: var(--green); background: var(--green-soft); }
    .spr-input.valid-bad { border-color: var(--red); background: var(--red-soft); }
    .spr-rules { font-size: 12px; color: var(--muted); margin-top: 8px; }
    .spr-keypad {
      display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px;
      margin-top: 10px; max-width: 340px;
    }
    .spr-keypad button {
      justify-content: center; padding: 9px 4px; font-weight: 600; font-size: 15px;
      background: var(--surface-2);
    }

    .feedback-banner {
      margin-top: 12px; padding: 10px 12px; border-radius: 10px;
      font-size: 13.5px; display: flex; align-items: center; justify-content: space-between;
      flex-wrap: wrap; gap: 8px;
    }
    .feedback-banner.ok { background: var(--green-soft); border: 1px solid rgba(34,197,94,0.45); color: #bbf7d0; }
    .feedback-banner.retry { background: var(--amber-soft); border: 1px solid rgba(245,158,11,0.45); color: #fde68a; }
    .feedback-banner.err { background: var(--red-soft); border: 1px solid rgba(239,68,68,0.45); color: #fecaca; }
    .feedback-banner.info { background: var(--accent-soft); border: 1px solid rgba(96,165,250,0.45); color: #dbeafe; }

    /* Bottom Action Controls */
    .controls-bar {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 11px 12px;
      display: flex; flex-direction: column; gap: 10px;
    }
    .nav-row {
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }
    .nav-main { display: flex; gap: 8px; flex: 1; }
    .nav-main button { flex: 1; justify-content: center; padding: 10px 14px; font-weight: 600; }
    .btn-primary { background: var(--accent-soft); border-color: var(--accent); color: #dbeafe; }

    .toggles-row {
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
      font-size: 12.5px; color: var(--muted);
    }
    .toggle-pill {
      display: inline-flex; align-items: center; gap: 6px; cursor: pointer; user-select: none;
    }
    .toggle-pill input { accent-color: var(--accent); width: 15px; height: 15px; cursor: pointer; }

    /* Thumb Mode Dock */
    body.thumb-mode .app-shell { padding-bottom: 138px; }
    body.thumb-mode .controls-bar {
      position: fixed; left: 50%; transform: translateX(-50%);
      bottom: 10px; width: calc(100% - 20px); max-width: 932px;
      z-index: 40; box-shadow: 0 10px 35px rgba(0,0,0,0.65);
      background: rgba(18, 24, 36, 0.96); backdrop-filter: blur(10px);
    }

    /* Cram Sheet View */
    .cram-header {
      display: flex; justify-content: space-between; align-items: center;
      flex-wrap: wrap; gap: 8px; margin-bottom: 10px;
    }
    .cram-item {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 12px; padding: 14px; margin-bottom: 10px;
    }
    .cram-answer-box {
      margin-top: 10px; padding: 8px 11px; border-radius: 8px;
      background: var(--green-soft); border: 1px solid rgba(34,197,94,0.35);
      font-size: 13.5px; color: #bbf7d0;
    }
    .cram-answer-box.hidden-ans {
      background: var(--surface-2); border-color: var(--border); color: var(--muted); cursor: pointer;
    }

    /* Modals */
    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(5, 8, 14, 0.8);
      backdrop-filter: blur(4px); z-index: 80;
      display: none; align-items: center; justify-content: center; padding: 16px;
    }
    .modal-backdrop.open { display: flex; }
    .modal-card {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 14px; max-width: 620px; width: 100%; max-height: 88vh;
      overflow-y: auto; padding: 16px; box-shadow: 0 20px 50px rgba(0,0,0,0.65);
    }
    .modal-head {
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid var(--border);
    }
    .modal-head h2 { margin: 0; font-size: 16px; }
    .lightbox-img {
      display: block; max-width: 100%; max-height: 75vh; margin: 0 auto;
      background: #fff; border-radius: 10px; padding: 8px;
    }
    body.smart-dark-crops .lightbox-img {
      background: #141b29; filter: invert(0.91) hue-rotate(180deg) contrast(1.06);
    }

    textarea.sync-area {
      width: 100%; min-height: 92px; background: var(--bg);
      border: 1px solid var(--border); border-radius: 9px; padding: 9px;
      font-family: ui-monospace, monospace; font-size: 12px; margin: 8px 0;
    }

    .empty-state {
      text-align: center; padding: 38px 18px; background: var(--surface);
      border: 1px dashed var(--border); border-radius: 14px; color: var(--muted);
    }
  </style>
</head>
<body class="smart-dark-crops">
  <div class="app-shell">
    <!-- Top Header -->
    <div class="top-header">
      <div class="brand">
        <span class="brand-dot"></span>
        <div>
          <h1>SAT Prediction Cram</h1>
          <span id="bankSummary">14 Demo Questions • 4 PDFs</span>
        </div>
      </div>

      <div class="header-actions">
        <button id="btnMustCheckMode" class="icon-btn" title="Catchy, high-trap, or new SAT questions">⚡ Check These</button>
        <button id="btnMockModal" class="icon-btn">🧪 Mock Builder</button>
        <button id="btnCramToggle" class="icon-btn">📄 Cram Sheet</button>
        <button id="btnThumbToggle" class="icon-btn">👍 Thumb</button>
        <button id="btnDarkCrop" class="icon-btn active" title="Invert white PDF diagram crops">🌙 Smart Crop</button>
        <button id="btnSyncModal" class="icon-btn">🔄 Sync</button>
      </div>
    </div>

    <!-- Top Control Panel -->
    <div class="panel">
      <div class="row">
        <div class="seg-group" id="sectionFilter">
          <button data-sec="ALL" class="active">All</button>
          <button data-sec="RW">R&amp;W</button>
          <button data-sec="Math">Math</button>
        </div>

        <div class="seg-group" id="groupMode">
          <button data-grp="byTopic" class="active">By Topic</button>
          <button data-grp="byFile">By File</button>
          <button data-grp="byOverlap">By Overlap</button>
          <button data-grp="allMixed">All Mixed</button>
        </div>

        <div class="search-box">
          <input id="searchInput" type="text" placeholder="Search questions, skills, PDFs..." />
        </div>

        <select id="sortSelect" class="mini-select">
          <option value="default">Sort: Default</option>
          <option value="overlap">Sort: Most Predicted First</option>
          <option value="shuffle">Sort: Shuffled</option>
        </select>

        <button id="btnToggleFilters" class="icon-btn">🎛️ Filters</button>
      </div>

      <!-- Collapsible Filters: Sources, Modules, Difficulty, Theme Deselection -->
      <div class="collapsible-filters open" id="filtersDrawer">
        <div class="row">
          <span class="filter-label">PDF Sources:</span>
          <div id="sourceChips" class="row" style="gap:6px;"></div>
        </div>
        <div class="row">
          <span class="filter-label">Module:</span>
          <div id="moduleChips" class="row" style="gap:6px;"></div>
          <span class="filter-label" style="margin-left:10px;">Difficulty:</span>
          <div id="diffChips" class="row" style="gap:6px;"></div>
          <label class="toggle-pill" style="margin-left:auto; font-size:12px;">
            <input type="checkbox" id="chkUniqueVariant" /> 1 per Variant Group
          </label>
        </div>
        <div class="row">
          <span class="filter-label">Themes (click to deselect):</span>
          <div id="themeChips" class="row" style="gap:6px; flex:1;"></div>
          <button class="chip-action" id="btnThemesAll">All</button>
          <button class="chip-action" id="btnThemesNone">None</button>
        </div>
      </div>
    </div>

    <!-- Chunked Tabs -->
    <div class="tabs-bar" id="tabsBar"></div>

    <!-- Progress Bar + Numbered Grid -->
    <div class="progress-wrap" id="progressWrap">
      <div class="progress-stats">
        <span id="tabTitleLabel">Set</span>
        <div class="stat-dots" id="statDots"></div>
      </div>
      <div class="tri-bar" id="triBar"></div>
      <div class="num-grid" id="numGrid"></div>
    </div>

    <!-- Active View Area (Card Mode or Cram Sheet Mode) -->
    <div id="mainView"></div>

    <!-- Bottom Controls (Visible in Card Mode) -->
    <div class="controls-bar" id="controlsBar">
      <div class="nav-row">
        <div class="nav-main">
          <button id="btnBack">← Назад</button>
          <button id="btnShowAns">👁 Show Answer</button>
          <button id="btnNext" class="btn-primary">Дальше →</button>
        </div>
      </div>
      <div class="toggles-row">
        <div style="display:flex; gap:14px; flex-wrap:wrap;">
          <label class="toggle-pill"><input type="checkbox" id="chkAutoNext" /> Auto-Next</label>
          <label class="toggle-pill"><input type="checkbox" id="chkAutoRequeue" checked /> Auto Re-Queue (+3 cards)</label>
        </div>
        <div style="display:flex; gap:7px; flex-wrap:wrap;">
          <button id="btnRepeatErrors" class="icon-btn">🔁 Повторить только ошибки</button>
          <button id="btnResetSet" class="icon-btn danger">↺ Начать набор заново</button>
        </div>
      </div>
    </div>
  </div>

  <!-- Zoom Lightbox Modal -->
  <div class="modal-backdrop" id="zoomModal">
    <div class="modal-card" style="max-width:740px;">
      <div class="modal-head">
        <h2>Diagram Zoom</h2>
        <button onclick="closeModal('zoomModal')">✕ Close</button>
      </div>
      <img id="zoomImg" class="lightbox-img" alt="Zoomed Diagram" />
    </div>
  </div>

  <!-- Twin Variants Modal -->
  <div class="modal-backdrop" id="variantModal">
    <div class="modal-card">
      <div class="modal-head">
        <h2>🔗 Twin / Variant Questions</h2>
        <button onclick="closeModal('variantModal')">✕ Close</button>
      </div>
      <div id="variantModalBody"></div>
    </div>
  </div>

  <!-- Mock Module Builder Modal -->
  <div class="modal-backdrop" id="mockModal">
    <div class="modal-card">
      <div class="modal-head">
        <h2>🧪 Mock Module Builder</h2>
        <button onclick="closeModal('mockModal')">✕ Close</button>
      </div>
      <p style="font-size:13px; color:var(--muted); margin-top:0;">
        Builds a balanced mock deck from your currently enabled PDF sources and active themes (official targets: <strong>27 R&amp;W</strong> / <strong>22 Math</strong>).
      </p>
      <div style="display:grid; gap:10px; margin:12px 0;">
        <div class="row">
          <span class="filter-label">Target Section:</span>
          <select id="mockSection" class="mini-select">
            <option value="RW">R&amp;W Module (Target: 27)</option>
            <option value="Math">Math Module (Target: 22)</option>
            <option value="Both">Combined R&amp;W + Math</option>
          </select>
        </div>
        <div class="row">
          <span class="filter-label">Priority:</span>
          <select id="mockStrategy" class="mini-select">
            <option value="balanced">Balanced Easy / Med / Hard</option>
            <option value="hard">Prefer Hard + Must-Check</option>
            <option value="unseen">Prefer Unseen / Weak First</option>
          </select>
        </div>
      </div>
      <div style="display:flex; justify-content:flex-end; gap:8px;">
        <button onclick="closeModal('mockModal')">Cancel</button>
        <button class="btn-primary" id="btnBuildMock">Build Mock Set</button>
      </div>
    </div>
  </div>

  <!-- Cross-Device Sync Modal -->
  <div class="modal-backdrop" id="syncModal">
    <div class="modal-card">
      <div class="modal-head">
        <h2>🔄 1-Step Cross-Device Sync</h2>
        <button onclick="closeModal('syncModal')">✕ Close</button>
      </div>
      <p style="font-size:13px; color:var(--muted); margin-top:0;">
        Copy this code from PC and paste on Mobile (or vice versa) to sync your 3-state progress with zero backend.
      </p>
      <label class="filter-label">Your Current Progress Code:</label>
      <textarea id="syncExportBox" class="sync-area" readonly></textarea>
      <div style="display:flex; gap:8px; margin-bottom:14px;">
        <button id="btnCopySync" class="btn-primary">📋 Copy Sync Code</button>
        <button id="btnResetAllGlobal" class="danger">⚠️ Reset All Global Progress</button>
      </div>
      <label class="filter-label">Paste Code to Restore / Merge:</label>
      <textarea id="syncImportBox" class="sync-area" placeholder="Paste sync code here..."></textarea>
      <div style="display:flex; gap:8px; justify-content:flex-end;">
        <button id="btnMergeSync">Merge Into Current</button>
        <button id="btnReplaceSync" class="btn-primary">Overwrite With Code</button>
      </div>
      <div id="syncMsg" style="font-size:12.5px; margin-top:8px; color:var(--green);"></div>
    </div>
  </div>

<script>
// =========================================================
// 1. SAMPLE DATA HELPERS (SVG Diagram Crops -> Data URLs)
// =========================================================
function svgCrop(inner, w = 320, h = 200) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
    <rect width="100%" height="100%" fill="#ffffff"/>
    ${inner}
  </svg>`;
  return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
}

const DIAG_PARABOLA = svgCrop(`
  <g stroke="#d1d5db" stroke-width="1">
    <line x1="40" y1="20" x2="40" y2="180"/><line x1="80" y1="20" x2="80" y2="180"/>
    <line x1="120" y1="20" x2="120" y2="180"/><line x1="160" y1="20" x2="160" y2="180"/>
    <line x1="200" y1="20" x2="200" y2="180"/><line x1="240" y1="20" x2="240" y2="180"/>
    <line x1="20" y1="50" x2="290" y2="50"/><line x1="20" y1="90" x2="290" y2="90"/>
    <line x1="20" y1="130" x2="290" y2="130"/><line x1="20" y1="170" x2="290" y2="170"/>
  </g>
  <line x1="120" y1="12" x2="120" y2="188" stroke="#111827" stroke-width="2"/>
  <line x1="15" y1="130" x2="295" y2="130" stroke="#111827" stroke-width="2"/>
  <path d="M 95 25 Q 160 225 225 25" fill="none" stroke="#1d4ed8" stroke-width="2.8"/>
  <circle cx="160" cy="125" r="4" fill="#dc2626"/>
  <text x="165" y="122" font-family="Arial" font-size="12" font-weight="bold" fill="#111">Vertex (2, -4)</text>
  <text x="282" y="145" font-family="Arial" font-size="12" fill="#111">x</text>
  <text x="106" y="22" font-family="Arial" font-size="12" fill="#111">y</text>
`);

const DIAG_TRIANGLE = svgCrop(`
  <polygon points="45,165 255,165 185,42" fill="none" stroke="#111827" stroke-width="2.5"/>
  <line x1="115" y1="103" x2="220" y2="103" stroke="#2563eb" stroke-width="2" stroke-dasharray="5,4"/>
  <text x="135" y="183" font-family="Arial" font-size="13" fill="#111">18</text>
  <text x="155" y="97" font-family="Arial" font-size="13" fill="#2563eb">DE = 6</text>
  <text x="32" y="175" font-family="Arial" font-size="13" font-weight="bold" fill="#111">A</text>
  <text x="260" y="175" font-family="Arial" font-size="13" font-weight="bold" fill="#111">C</text>
  <text x="183" y="34" font-family="Arial" font-size="13" font-weight="bold" fill="#111">B</text>
  <text x="100" y="100" font-family="Arial" font-size="12" fill="#111">D</text>
  <text x="225" y="100" font-family="Arial" font-size="12" fill="#111">E</text>
`);

function makeMiniGraph(slope, intercept, label) {
  const x1 = 15, x2 = 165;
  const yAt = (x) => 60 - ((x - 90) / 22) * slope * 20 - intercept * 14;
  return svgCrop(`
    <line x1="90" y1="8" x2="90" y2="112" stroke="#374151" stroke-width="1.5"/>
    <line x1="12" y1="60" x2="168" y2="60" stroke="#374151" stroke-width="1.5"/>
    <line x1="${x1}" y1="${yAt(x1)}" x2="${x2}" y2="${yAt(x2)}" stroke="#2563eb" stroke-width="2.6"/>
    <text x="12" y="18" font-family="Arial" font-size="11" fill="#4b5563">${label}</text>
  `, 180, 120);
}

// =========================================================
// 2. SAMPLE QUESTION BANK (Covers 100% of v3.0 Spec)
// =========================================================
const QUESTIONS = [
  {
    id: "q_8f3a19c2",
    section: "Math",
    module: "M2",
    domain: "Algebra",
    skill: "Systems of linear equations (no solution)",
    difficulty: "Hard",
    type: "MCQ",
    isMustCheck: true,
    checkReason: "Catchy Trap",
    overlapCount: 4,
    sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
    variantGroupId: "vg_nosol_01",
    passage: null,
    prompt: "In the system of equations below, $k$ and $p$ are constants. If the system has <strong>no solution</strong>, what is the value of $p$?<br/><br/>$$\\frac{3}{4}x - \\frac{1}{2}y = 12$$<br/>$$kx - 4y = p$$<br/><em>(Given $k = 6$)</em>",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "Any real number except $96$", image: null },
      { id: "o2", text: "$96$ only", image: null },
      { id: "o3", text: "Any real number except $12$", image: null },
      { id: "o4", text: "$0$", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_91b2e4d0",
    section: "Math",
    module: "M2",
    domain: "Algebra",
    skill: "Systems of linear equations (no solution)",
    difficulty: "Hard",
    type: "MCQ",
    isMustCheck: true,
    checkReason: "Twin Variant",
    overlapCount: 2,
    sources: ["Dec_Pred_B.pdf", "Global_Bank_D.pdf"],
    variantGroupId: "vg_nosol_01",
    passage: null,
    prompt: "In the system of equations below, $a$ and $b$ are constants. If the system has <strong>infinitely many solutions</strong>, what is the value of $a + b$?<br/><br/>$$2x - 5y = 7$$<br/>$$ax - 15y = b$$",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "$27$", image: null },
      { id: "o2", text: "$21$", image: null },
      { id: "o3", text: "$6$", image: null },
      { id: "o4", text: "$15$", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_3c7d91a4",
    section: "Math",
    module: "M1",
    domain: "Advanced Math",
    skill: "Quadratic graphs & vertex form",
    difficulty: "Medium",
    type: "MCQ",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 3,
    sources: ["Dec_Pred_A.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
    variantGroupId: null,
    passage: null,
    prompt: "The graph of $y = 2(x - h)^2 + k$ is shown in the $xy$-plane. What is the value of $y$ when $x = 5$?",
    images: [{ src: DIAG_PARABOLA }],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "$14$", image: null },
      { id: "o2", text: "$18$", image: null },
      { id: "o3", text: "$10$", image: null },
      { id: "o4", text: "$22$", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_5e2a88c1",
    section: "Math",
    module: "M2",
    domain: "Geometry & Trig",
    skill: "Similar triangles & ratios",
    difficulty: "Hard",
    type: "SPR",
    isMustCheck: true,
    checkReason: "New Pattern",
    overlapCount: 3,
    sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf"],
    variantGroupId: null,
    passage: null,
    prompt: "In $\\triangle ABC$, $\\overline{DE} \\parallel \\overline{AC}$. Given $AC = 18$, $DE = 6$, and the area of $\\triangle ABC$ is $6$, what is the area of $\\triangle DBE$? <em>(Accepts fraction or Digital SAT repeating decimal precision.)</em>",
    images: [{ src: DIAG_TRIANGLE }],
    shuffleOptions: false,
    options: null,
    correctOptionId: null,
    sprAccepted: {
      display: "2/3 (or .6666, .6667, 0.666, 0.667)",
      values: [2 / 3],
      rational: [2, 3]
    }
  },
  {
    id: "q_7a1c02f9",
    section: "Math",
    module: "M1",
    domain: "Algebra",
    skill: "Absolute value equations",
    difficulty: "Easy",
    type: "SPR",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 2,
    sources: ["Dec_Pred_A.pdf", "Global_Bank_D.pdf"],
    variantGroupId: null,
    passage: null,
    prompt: "If $|x - 3| = 5$, what is one possible value of $x$?",
    images: [],
    shuffleOptions: false,
    options: null,
    correctOptionId: null,
    sprAccepted: {
      display: "8 or -2",
      values: [8, -2],
      rational: null
    }
  },
  {
    id: "q_4d90b3e7",
    section: "Math",
    module: "M2",
    domain: "Problem-Solving & Data",
    skill: "Mean, median & frequency tables",
    difficulty: "Medium",
    type: "MCQ",
    isMustCheck: true,
    checkReason: "Math Table Trap",
    overlapCount: 2,
    sources: ["Dec_Pred_B.pdf", "Nov_Leak_C.pdf"],
    variantGroupId: null,
    passage: null,
    prompt: "The table summarizes the distribution of scores for $25$ students. If a student with score $100$ is removed, how does the <strong>median</strong> compare to the <strong>mean</strong>?<table><thead><tr><th>Score</th><th>70</th><th>80</th><th>90</th><th>100</th></tr></thead><tbody><tr><td>Students</td><td>4</td><td>9</td><td>8</td><td>4</td></tr></tbody></table>",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "The median stays $80$, while the mean decreases.", image: null },
      { id: "o2", text: "Both the median and the mean decrease.", image: null },
      { id: "o3", text: "The median increases to $85$, while the mean decreases.", image: null },
      { id: "o4", text: "The median stays $80$, while the mean increases.", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_6b41a91e",
    section: "Math",
    module: "M1",
    domain: "Algebra",
    skill: "Linear graphs & inequalities",
    difficulty: "Medium",
    type: "MCQ",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 2,
    sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf"],
    variantGroupId: null,
    passage: null,
    prompt: "Which graph represents the line $y = -2x + 1$ in the $xy$-plane? <em>(Click magnifying icon to zoom any option.)</em>",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "Slope $-2$, y-int $+1$", image: makeMiniGraph(-2, 1, "m=-2, b=1") },
      { id: "o2", text: "Slope $+2$, y-int $+1$", image: makeMiniGraph(2, 1, "m=2, b=1") },
      { id: "o3", text: "Slope $-2$, y-int $-1$", image: makeMiniGraph(-2, -1, "m=-2, b=-1") },
      { id: "o4", text: "Slope $+1$, y-int $-2$", image: makeMiniGraph(1, -2, "m=1, b=-2") }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_c88e12a0",
    section: "Math",
    module: "M2",
    domain: "Advanced Math",
    skill: "Equivalent expressions & roots",
    difficulty: "Hard",
    type: "MCQ",
    isMustCheck: true,
    checkReason: "Unusual Math",
    overlapCount: 3,
    sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf"],
    variantGroupId: null,
    passage: null,
    prompt: "Given $f(x) = x^2 - 6x + 11$, which of the following statements must be true for all real $x$?<br/><strong>I.</strong> $f(x) \\ge 2$<br/><strong>II.</strong> $f(x)$ has two real zeros",
    images: [],
    shuffleOptions: false, // Option-Shuffling Guard!
    options: [
      { id: "o1", text: "I only", image: null },
      { id: "o2", text: "II only", image: null },
      { id: "o3", text: "Both I and II", image: null },
      { id: "o4", text: "Neither I nor II", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_1f92c7b3",
    section: "RW",
    module: "M2",
    domain: "Craft & Structure",
    skill: "Cross-Text Connections",
    difficulty: "Hard",
    type: "MCQ",
    isMustCheck: true,
    checkReason: "Cross-Text Twist",
    overlapCount: 4,
    sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
    variantGroupId: null,
    passage: {
      format: "paired",
      text1: "Urban planner Elena Vance argues that expanding downtown pedestrian-only zones immediately boosts retail revenue by increasing casual foot traffic past storefronts.",
      text2: "Economist Tariq Malik studied 14 mid-sized cities after car-free conversions and found that while foot traffic rose 28%, retail sales dipped 6% during the first year whenever public transit stops remained more than half a mile away."
    },
    prompt: "Based on the texts, how would Malik (Text 2) most likely respond to Vance's claim (Text 1)?",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "He would caution that higher foot traffic does not guarantee immediate revenue gains if transit access is poor.", image: null },
      { id: "o2", text: "He would assert that pedestrian-only zones inevitably reduce total foot traffic.", image: null },
      { id: "o3", text: "He would agree that every mid-sized city sees immediate retail growth after banning cars.", image: null },
      { id: "o4", text: "He would argue that Vance overestimated the distance of downtown transit stops.", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_2a64d5e8",
    section: "RW",
    module: "M1",
    domain: "Standard English Conventions",
    skill: "Boundaries & punctuation",
    difficulty: "Medium",
    type: "MCQ",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 3,
    sources: ["Dec_Pred_A.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
    variantGroupId: null,
    passage: {
      format: "standard",
      text: "Although the deep-sea hydrothermal vents were discovered in <span class='blank-slot'>______</span> biologists still uncover dozens of uncatalogued microbe species near them every year."
    },
    prompt: "Which choice completes the text so that it conforms to the conventions of Standard English?",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "1977,", image: null },
      { id: "o2", text: "1977;", image: null },
      { id: "o3", text: "1977.", image: null },
      { id: "o4", text: "1977", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_3b81f0c5",
    section: "RW",
    module: "M2",
    domain: "Expression of Ideas",
    skill: "Rhetorical Synthesis (Notes)",
    difficulty: "Medium",
    type: "MCQ",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 2,
    sources: ["Dec_Pred_B.pdf", "Global_Bank_D.pdf"],
    variantGroupId: null,
    passage: {
      format: "notes",
      text: "While researching desert architecture, a student took the following notes:<ul><li>Windcatchers (<em>badgirs</em>) are rooftop towers used in Iran for over 3,000 years.</li><li>They funnel cooler high-altitude breezes down into living spaces without electricity.</li><li>Modern engineers are adapting the geometry for passive cooling in low-energy skyscrapers.</li></ul>"
    },
    prompt: "The student wants to emphasize how an ancient design is influencing contemporary building practices. Which choice most effectively uses relevant information from the notes?",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "Engineers today are adapting the 3,000-year-old geometry of Iranian windcatchers to cool modern low-energy skyscrapers passively.", image: null },
      { id: "o2", text: "Windcatchers, also called badgirs, are traditional rooftop towers found in desert regions.", image: null },
      { id: "o3", text: "Without using electricity, windcatchers pull air from high altitudes into living rooms.", image: null },
      { id: "o4", text: "Modern skyscrapers require passive cooling systems when temperatures climb in arid climates.", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_0e55a1d9",
    section: "RW",
    module: "M2",
    domain: "Information & Ideas",
    skill: "Central Ideas & Poetry",
    difficulty: "Hard",
    type: "MCQ",
    isMustCheck: true,
    checkReason: "New Pattern",
    overlapCount: 2,
    sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf"],
    variantGroupId: null,
    passage: {
      format: "poetry",
      text: "The clock upon the station wall\nrefuses midnight's quiet call;\nits rusted hands, locked fast at three,\nkeep afternoon for you and me."
    },
    prompt: "In the poem, what does the <u>broken station clock</u> primarily symbolize?",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "A preserved moment of shared memory unaffected by passing time", image: null },
      { id: "o2", text: "Frustration over delayed train schedules in winter", image: null },
      { id: "o3", text: "The inevitability of aging and forgotten promises", image: null },
      { id: "o4", text: "A warning to hurry before midnight arrives", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_e112b4c7",
    section: "RW",
    module: "M1",
    domain: "Craft & Structure",
    skill: "Words in Context",
    difficulty: "Easy",
    type: "MCQ",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 1,
    sources: ["Nov_Leak_C.pdf"],
    variantGroupId: "vg_voc_01",
    passage: {
      format: "standard",
      text: "Though early critics dismissed her minimalist ceramic bowls as too <span class='blank-slot'>______</span>, museum curators later praised their unadorned lines for letting the raw clay texture shine."
    },
    prompt: "Which choice completes the text with the most logical and precise word?",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "austere", image: null },
      { id: "o2", text: "ornate", image: null },
      { id: "o3", text: "capricious", image: null },
      { id: "o4", text: "lucrative", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  },
  {
    id: "q_f901a3b8",
    section: "RW",
    module: "M1",
    domain: "Craft & Structure",
    skill: "Words in Context",
    difficulty: "Easy",
    type: "MCQ",
    isMustCheck: false,
    checkReason: null,
    overlapCount: 2,
    sources: ["Dec_Pred_A.pdf", "Global_Bank_D.pdf"],
    variantGroupId: "vg_voc_01",
    passage: {
      format: "standard",
      text: "Because the archival manuscript had been stored in a damp cellar, its once vivid ink had become so <span class='blank-slot'>______</span> that researchers needed ultraviolet lamps to decipher the signatures."
    },
    prompt: "Which choice completes the text with the most logical and precise word?",
    images: [],
    shuffleOptions: true,
    options: [
      { id: "o1", text: "faint", image: null },
      { id: "o2", text: "legible", image: null },
      { id: "o3", text: "vibrant", image: null },
      { id: "o4", text: "unanimous", image: null }
    ],
    correctOptionId: "o1",
    sprAccepted: null
  }
];

const ALL_SOURCES = Array.from(new Set(QUESTIONS.flatMap(q => q.sources))).sort();
const ALL_THEMES = Array.from(new Set(QUESTIONS.map(q => q.domain))).sort();
const CHUNK_SIZE = 8; // Preview chunk size (set to 26 in production)

// =========================================================
// 3. STATE MANAGEMENT & PERSISTENCE
// =========================================================
const STORAGE_KEY = "sat_cram_preview_v3";

function loadSaved() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch { return {}; }
}

const saved = loadSaved();
const state = {
  section: "ALL",
  groupMode: "byTopic",
  mustCheckOnly: false,
  search: "",
  sort: "default",
  activeSources: new Set(ALL_SOURCES),
  activeModules: new Set(["M1", "M2"]),
  activeDiffs: new Set(["Easy", "Medium", "Hard"]),
  excludedThemes: new Set(),
  onePerVariant: false,
  cramMode: false,
  cramShowAnswers: false,
  thumbMode: false,
  smartDarkCrops: true,
  autoNext: false,
  autoRequeue: true,
  repeatErrorsMode: false,

  // Global progress by stable Question ID
  progress: saved.progress || {},         // { qId: 'correct' | 'fixed' | 'wrong' }
  missedInRun: saved.missedInRun || {},   // { qId: true }

  // Runtime Tab/Queue state
  tabs: [],
  activeTabId: null,
  activeQueue: [],
  queueIdx: 0,
  revealedCard: false,
  cardFeedback: null,
  shuffledOptionsCache: {},               // { key: [options] }
  mockDeckIds: null,
  mockTitle: "",
  autoNextTimer: null
};

function saveGlobal() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      progress: state.progress,
      missedInRun: state.missedInRun
    }));
  } catch {}
}

// =========================================================
// 4. UTILITIES: SPR VALIDATOR, MATH RENDER, SHUFFLE
// =========================================================
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

function renderMathInContainer(el) {
  if (!el) return;
  if (typeof window.renderMathInElement === "function") {
    try {
      window.renderMathInElement(el, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false }
        ],
        throwOnError: false
      });
    } catch {}
  }
}

function getShuffledOptions(q, visitKey) {
  if (!q.options) return [];
  const cacheKey = `${q.id}_${visitKey}`;
  if (state.shuffledOptionsCache[cacheKey]) return state.shuffledOptionsCache[cacheKey];
  const arr = q.options.slice();
  if (q.shuffleOptions !== false) {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
  }
  state.shuffledOptionsCache[cacheKey] = arr;
  return arr;
}

// Digital SAT SPR Grid-in Validator
function validateSPR(rawInput, sprConfig) {
  const s = rawInput.trim();
  if (!s) return { ok: false, msg: "Enter a number or fraction." };
  if (/[$,%\s]/.test(s)) {
    return { ok: false, msg: "Invalid format: no $, %, commas, spaces, or mixed numbers (e.g. use 7/2 instead of 3 1/2)." };
  }
  const isNeg = s.startsWith("-");
  const maxLen = isNeg ? 6 : 5;
  if (s.length > maxLen) {
    return { ok: false, msg: `Digital SAT limit: max ${maxLen} characters (${isNeg ? "including -" : "positive"}).` };
  }

  // Parse integer, decimal, or fraction a/b
  let val = NaN;
  if (/^-?\d+\/\d+$/.test(s)) {
    const [nStr, dStr] = s.split("/");
    const n = Number(nStr), d = Number(dStr);
    if (d === 0) return { ok: false, msg: "Denominator cannot be 0." };
    val = n / d;
  } else if (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s)) {
    val = Number(s);
  } else {
    return { ok: false, msg: "Only digits, '.', '/', and leading '-' are allowed." };
  }

  // Exact match check against any accepted target
  for (const target of sprConfig.values) {
    if (Math.abs(val - target) < 1e-9) {
      return { ok: true, msg: `Correct! (${sprConfig.display})` };
    }
  }

  // Repeating/non-terminating rational precision check (e.g. 2/3 -> .6666, .6667, 0.666, 0.667)
  if (sprConfig.rational && s.includes(".")) {
    const [num, den] = sprConfig.rational;
    const target = num / den;
    const decPart = s.split(".")[1];
    const hasLeadingZero = /^-?0\./.test(s);
    const requiredDecDigits = hasLeadingZero ? 3 : 4;
    if (decPart.length < requiredDecDigits) {
      return {
        ok: false,
        msg: `Non-terminating decimal must fill all grid spaces (e.g., ${target > 0 ? ".6666 or .6667 or 0.666" : "-.6666"}).`
      };
    }
    const factor = Math.pow(10, decPart.length);
    const trunc = (target >= 0 ? Math.floor(target * factor) : Math.ceil(target * factor)) / factor;
    const round = Math.round(target * factor) / factor;
    if (Math.abs(val - trunc) < 1e-9 || Math.abs(val - round) < 1e-9) {
      return { ok: true, msg: `Correct (SAT decimal rounding/truncation accepted)!` };
    }
  }

  return { ok: false, msg: `Incorrect. Expected: ${sprConfig.display}` };
}

// =========================================================
// 5. FILTERING, GROUPING & TABS
// =========================================================
function getFilteredQuestions() {
  const qStr = state.search.trim().toLowerCase();
  const seenVariants = new Set();

  let list = QUESTIONS.filter(q => {
    if (state.section !== "ALL" && q.section !== state.section) return false;
    if (state.mustCheckOnly && !q.isMustCheck) return false;
    if (!state.activeModules.has(q.module)) return false;
    if (!state.activeDiffs.has(q.difficulty)) return false;
    if (state.excludedThemes.has(q.domain)) return false;
    if (!q.sources.some(src => state.activeSources.has(src))) return false;
    if (qStr) {
      const hay = `${q.prompt} ${q.domain} ${q.skill} ${q.sources.join(" ")} ${q.checkReason || ""} ${q.passage ? JSON.stringify(q.passage) : ""}`.toLowerCase();
      if (!hay.includes(qStr)) return false;
    }
    if (state.onePerVariant && q.variantGroupId) {
      if (seenVariants.has(q.variantGroupId)) return false;
      seenVariants.add(q.variantGroupId);
    }
    return true;
  });

  if (state.sort === "overlap") {
    list.sort((a, b) => b.overlapCount - a.overlapCount);
  } else if (state.sort === "shuffle") {
    list = list.slice().sort(() => Math.random() - 0.5);
  }
  return list;
}

function chunkIntoTabs(baseId, label, ids) {
  if (ids.length <= CHUNK_SIZE) {
    return [{ id: `${baseId}_1`, label, ids }];
  }
  const totalParts = Math.ceil(ids.length / CHUNK_SIZE);
  const out = [];
  for (let i = 0; i < totalParts; i++) {
    const slice = ids.slice(i * CHUNK_SIZE, (i + 1) * CHUNK_SIZE);
    out.push({
      id: `${baseId}_${i + 1}`,
      label: `${label} (${i + 1}/${totalParts})`,
      ids: slice
    });
  }
  return out;
}

function rebuildTabs(preserveCurrent = true) {
  const filtered = getFilteredQuestions();
  let tabs = [];

  if (state.mockDeckIds && state.groupMode === "mock") {
    tabs = chunkIntoTabs("mock", state.mockTitle || "Mock Module", state.mockDeckIds);
  } else if (state.groupMode === "allMixed") {
    const mixed = filtered.slice().sort(() => Math.random() - 0.5).map(q => q.id);
    tabs = chunkIntoTabs("mixed", state.mustCheckOnly ? "⚡ Check These Mixed" : "All Mixed", mixed);
  } else if (state.groupMode === "byTopic") {
    const map = new Map();
    filtered.forEach(q => {
      if (!map.has(q.domain)) map.set(q.domain, []);
      map.get(q.domain).push(q.id);
    });
    for (const [domain, ids] of map.entries()) {
      tabs.push(...chunkIntoTabs("topic_" + domain, domain, ids));
    }
  } else if (state.groupMode === "byFile") {
    ALL_SOURCES.forEach(src => {
      if (!state.activeSources.has(src)) return;
      const ids = filtered.filter(q => q.sources.includes(src)).map(q => q.id);
      if (ids.length) tabs.push(...chunkIntoTabs("file_" + src, src.replace(".pdf", ""), ids));
    });
  } else if (state.groupMode === "byOverlap") {
    const buckets = [
      { key: "4+", label: "4+ PDFs", test: n => n >= 4 },
      { key: "3", label: "3 PDFs", test: n => n === 3 },
      { key: "2", label: "2 PDFs", test: n => n === 2 },
      { key: "1", label: "1 PDF", test: n => n === 1 }
    ];
    buckets.forEach(b => {
      const ids = filtered.filter(q => b.test(q.overlapCount)).map(q => q.id);
      if (ids.length) tabs.push(...chunkIntoTabs("ov_" + b.key, b.label, ids));
    });
  }

  state.tabs = tabs;
  if (!tabs.length) {
    state.activeTabId = null;
    state.activeQueue = [];
    state.queueIdx = 0;
  } else {
    const existing = preserveCurrent && tabs.find(t => t.id === state.activeTabId);
    if (existing) {
      openTab(existing.id, true);
    } else {
      openTab(tabs[0].id, false);
    }
  }
  renderAll();
}

function openTab(tabId, keepQueue = false) {
  const tab = state.tabs.find(t => t.id === tabId);
  if (!tab) return;
  state.activeTabId = tab.id;
  state.repeatErrorsMode = false;
  if (!keepQueue) {
    state.activeQueue = tab.ids.slice();
    state.queueIdx = 0;
    state.revealedCard = false;
    state.cardFeedback = null;
  }
}

// =========================================================
// 6. ANSWERING, 3-STATE PROGRESS & AUTO RE-QUEUE
// =========================================================
function clearAutoNext() {
  if (state.autoNextTimer) {
    clearTimeout(state.autoNextTimer);
    state.autoNextTimer = null;
  }
}

function recordAnswer(qId, isCorrect) {
  if (isCorrect) {
    const wasMissed = state.progress[qId] === "wrong" || state.missedInRun[qId];
    state.progress[qId] = wasMissed ? "fixed" : "correct";
  } else {
    state.missedInRun[qId] = true;
    state.progress[qId] = "wrong";

    // Auto Re-Queue: insert +3 cards ahead (within +3..+5 window) if not already queued ahead
    if (state.autoRequeue) {
      const upcoming = state.activeQueue.slice(state.queueIdx + 1);
      if (!upcoming.includes(qId)) {
        const insertAt = Math.min(state.activeQueue.length, state.queueIdx + 4);
        state.activeQueue.splice(insertAt, 0, qId);
      }
    }
  }
  saveGlobal();
}

function handleMcqClick(qId, optId) {
  clearAutoNext();
  const q = QUESTIONS.find(x => x.id === qId);
  if (!q) return;
  const ok = optId === q.correctOptionId;
  recordAnswer(qId, ok);

  state.revealedCard = true;
  state.cardFeedback = {
    selectedId: optId,
    ok,
    type: ok ? (state.progress[qId] === "fixed" ? "retry" : "ok") : "err",
    msg: ok
      ? (state.progress[qId] === "fixed" ? "Fixed on retry! Marked Amber (reviewable under Repeat Errors)." : "Correct!")
      : (state.autoRequeue ? "Incorrect — re-queued +3 cards ahead in this run." : "Incorrect.")
  };
  renderAll();

  if (ok && state.autoNext && state.queueIdx < state.activeQueue.length - 1) {
    state.autoNextTimer = setTimeout(() => {
      moveCard(1);
    }, 650);
  }
}

function handleSprSubmit(qId) {
  clearAutoNext();
  const q = QUESTIONS.find(x => x.id === qId);
  const input = document.getElementById("sprInputField");
  if (!q || !input) return;

  const res = validateSPR(input.value, q.sprAccepted);
  // Only score once user enters syntactically valid SAT grid-in
  const isSyntaxErr = res.msg.startsWith("Invalid") || res.msg.startsWith("Digital SAT") || res.msg.startsWith("Only") || res.msg.startsWith("Enter") || res.msg.startsWith("Denominator");

  if (!isSyntaxErr) {
    recordAnswer(qId, res.ok);
    state.revealedCard = true;
  }

  state.cardFeedback = {
    sprVal: input.value,
    ok: res.ok,
    type: res.ok ? (state.progress[qId] === "fixed" ? "retry" : "ok") : (isSyntaxErr ? "info" : "err"),
    msg: !res.ok && !isSyntaxErr && state.autoRequeue
      ? `${res.msg} Re-queued +3 cards ahead.`
      : res.msg
  };
  renderAll();

  if (res.ok && state.autoNext && state.queueIdx < state.activeQueue.length - 1) {
    state.autoNextTimer = setTimeout(() => moveCard(1), 700);
  }
}

function moveCard(delta) {
  clearAutoNext();
  const next = state.queueIdx + delta;
  if (next < 0 || next >= state.activeQueue.length) return;
  state.queueIdx = next;
  state.revealedCard = false;
  state.cardFeedback = null;
  renderAll();
}

function jumpToQuestion(qId) {
  clearAutoNext();
  const idx = state.activeQueue.indexOf(qId);
  if (idx !== -1) {
    state.queueIdx = idx;
    state.revealedCard = false;
    state.cardFeedback = null;
    renderAll();
  }
}

// =========================================================
// 7. RENDERING
// =========================================================
function renderFilterChips() {
  // Sources
  document.getElementById("sourceChips").innerHTML = ALL_SOURCES.map(src => {
    const on = state.activeSources.has(src);
    return `<button class="chip ${on ? "active" : "excluded"}" onclick="toggleSource('${src}')">${src.replace(".pdf", "")}</button>`;
  }).join("");

  // Modules
  document.getElementById("moduleChips").innerHTML = ["M1", "M2"].map(m => {
    const on = state.activeModules.has(m);
    return `<button class="chip ${on ? "active" : "excluded"}" onclick="toggleModule('${m}')">${m}</button>`;
  }).join("");

  // Difficulties
  document.getElementById("diffChips").innerHTML = ["Easy", "Medium", "Hard"].map(d => {
    const on = state.activeDiffs.has(d);
    return `<button class="chip ${on ? "active" : "excluded"}" onclick="toggleDiff('${d}')">${d}</button>`;
  }).join("");

  // Themes (Deselect mode)
  document.getElementById("themeChips").innerHTML = ALL_THEMES.map(th => {
    const excluded = state.excludedThemes.has(th);
    return `<button class="chip ${excluded ? "excluded" : "active"}" onclick="toggleTheme('${th}')">${th}</button>`;
  }).join("");
}

function renderTabs() {
  const bar = document.getElementById("tabsBar");
  if (!state.tabs.length) {
    bar.innerHTML = `<div class="tab-pill">No matching sets</div>`;
    return;
  }
  bar.innerHTML = state.tabs.map(t => `
    <button class="tab-pill ${t.id === state.activeTabId ? "active" : ""}" onclick="onTabClick('${t.id}')">
      ${escapeHtml(t.label)} <span class="tab-count">• ${t.ids.length}</span>
    </button>
  `).join("");
}

function renderProgressAndGrid() {
  const wrap = document.getElementById("progressWrap");
  const tab = state.tabs.find(t => t.id === state.activeTabId);
  if (!tab) { wrap.style.display = "none"; return; }
  wrap.style.display = "block";

  const baseIds = tab.ids;
  let g = 0, a = 0, r = 0, u = 0;
  baseIds.forEach(id => {
    const st = state.progress[id];
    if (st === "correct") g++;
    else if (st === "fixed") a++;
    else if (st === "wrong") r++;
    else u++;
  });
  const total = baseIds.length || 1;
  const currentId = state.activeQueue[state.queueIdx];

  document.getElementById("tabTitleLabel").innerHTML =
    `<strong>${escapeHtml(tab.label)}</strong> ${state.repeatErrorsMode ? "· Errors & Retries" : ""} · Card ${state.queueIdx + 1}/${state.activeQueue.length}`;

  document.getElementById("statDots").innerHTML = `
    <span class="dot-item"><span class="dot g"></span>${g}</span>
    <span class="dot-item"><span class="dot a"></span>${a}</span>
    <span class="dot-item"><span class="dot r"></span>${r}</span>
    <span class="dot-item"><span class="dot u"></span>${u}</span>
  `;

  document.getElementById("triBar").innerHTML = `
    <div class="tri-seg g" style="width:${(g / total) * 100}%"></div>
    <div class="tri-seg a" style="width:${(a / total) * 100}%"></div>
    <div class="tri-seg r" style="width:${(r / total) * 100}%"></div>
  `;

  document.getElementById("numGrid").innerHTML = baseIds.map((id, i) => {
    const q = QUESTIONS.find(x => x.id === id);
    const st = state.progress[id] || "";
    const cur = id === currentId ? "current" : "";
    const must = q && q.isMustCheck ? "must-dot" : "";
    return `<button class="num-cell ${st} ${cur} ${must}" onclick="jumpToQuestion('${id}')">${i + 1}</button>`;
  }).join("");
}

function renderPassage(p) {
  if (!p) return "";
  if (p.format === "paired") {
    return `<div class="rw-paired">
      <div class="rw-text-box"><div class="rw-text-label">Text 1</div>${p.text1}</div>
      <div class="rw-text-box"><div class="rw-text-label">Text 2</div>${p.text2}</div>
    </div>`;
  }
  const extraClass = p.format === "poetry" ? "rw-poetry" : (p.format === "notes" ? "rw-notes" : "");
  return `<div class="rw-passage ${extraClass}">${p.text}</div>`;
}

function renderCardView() {
  const main = document.getElementById("mainView");
  const controls = document.getElementById("controlsBar");
  const qId = state.activeQueue[state.queueIdx];
  const q = QUESTIONS.find(x => x.id === qId);

  if (!q) {
    controls.style.display = "none";
    main.innerHTML = `<div class="empty-state">No questions match your current filters. Try re-enabling a PDF source or theme.</div>`;
    return;
  }
  controls.style.display = "flex";

  const variants = q.variantGroupId ? QUESTIONS.filter(x => x.variantGroupId === q.variantGroupId) : [];
  const opts = getShuffledOptions(q, state.queueIdx);
  const hasImgOpts = opts.some(o => o.image);
  const letters = ["A", "B", "C", "D"];

  const badgesHtml = `
    <span class="badge ${q.module.toLowerCase()}">${q.section} • ${q.module}</span>
    <span class="badge diff-${q.difficulty}">${q.difficulty}</span>
    <span class="badge">${escapeHtml(q.domain)}</span>
    <span class="badge overlap">Overlap: ${q.overlapCount} PDF${q.overlapCount > 1 ? "s" : ""}</span>
    ${q.isMustCheck ? `<span class="badge must">⚡ Must Check · ${escapeHtml(q.checkReason || "Trap")}</span>` : ""}
    ${variants.length > 1 ? `<button class="badge variant-btn" onclick="openVariantModal('${q.variantGroupId}', '${q.id}')">🔗 Variant (${variants.length})</button>` : ""}
    ${q.type === "MCQ" && !q.shuffleOptions ? `<span class="badge lock" title="Option order locked">🔒 Fixed Order</span>` : ""}
  `;

  const imgsHtml = (q.images || []).map(im => `
    <div class="diagram-wrap">
      <div class="diagram-box" onclick="openZoom('${im.src}')">
        <img src="${im.src}" alt="Question Diagram"/>
        <span class="zoom-hint">🔍 Zoom</span>
      </div>
    </div>
  `).join("");

  let answerSection = "";
  if (q.type === "MCQ") {
    answerSection = `<div class="options-list ${hasImgOpts ? "options-grid-2" : ""}">
      ${opts.map((opt, idx) => {
        let cls = "";
        if (state.revealedCard) {
          if (opt.id === q.correctOptionId) cls = "opt-correct";
          else if (state.cardFeedback && state.cardFeedback.selectedId === opt.id) cls = "opt-wrong";
        }
        return `<button class="opt-btn ${cls}" onclick="handleMcqClick('${q.id}', '${opt.id}')">
          <span class="opt-letter">${letters[idx]}</span>
          <span class="opt-content">
            ${opt.text ? `<span>${opt.text}</span>` : ""}
            ${opt.image ? `
              <span class="opt-img-wrap">
                <img class="opt-img" src="${opt.image}" alt="Option ${letters[idx]}"/>
                <span class="opt-zoom-btn" onclick="event.stopPropagation(); openZoom('${opt.image}')">🔍</span>
              </span>` : ""}
          </span>
        </button>`;
      }).join("")}
    </div>`;
  } else {
    const prevVal = state.cardFeedback && state.cardFeedback.sprVal ? escapeHtml(state.cardFeedback.sprVal) : "";
    const inpCls = state.cardFeedback ? (state.cardFeedback.ok ? "valid-ok" : "valid-bad") : "";
    answerSection = `<div class="spr-box">
      <div class="spr-input-row">
        <input id="sprInputField" class="spr-input ${inpCls}" type="text" inputmode="decimal"
               placeholder="e.g. 3/4 or .75" value="${prevVal}"
               onkeydown="if(event.key==='Enter') handleSprSubmit('${q.id}')"/>
        <button class="btn-primary" onclick="handleSprSubmit('${q.id}')">Check Answer</button>
      </div>
      <div class="spr-keypad">
        ${["7","8","9","/","⌫","4","5","6","-","C","1","2","3","0","."].map(k =>
          `<button type="button" onclick="sprKey('${k}')">${k}</button>`
        ).join("")}
      </div>
      <div class="spr-rules">
        Accepts fractions &amp; decimals (5 chars positive, 6 chars negative). No mixed numbers, $, %, or commas.
        ${state.revealedCard ? `<div style="margin-top:6px; color:#86efac;"><strong>Accepted:</strong> ${escapeHtml(q.sprAccepted.display)}</div>` : ""}
      </div>
    </div>`;
  }

  const fbHtml = state.cardFeedback ? `
    <div class="feedback-banner ${state.cardFeedback.type}">
      <span>${escapeHtml(state.cardFeedback.msg)}</span>
      <span style="font-size:12px; opacity:0.85;">ID: ${q.id}</span>
    </div>` : "";

  main.innerHTML = `
    <div class="q-card" id="activeCard">
      <div class="q-meta">
        <div class="badge-row">${badgesHtml}</div>
      </div>
      <div class="q-sources">Sources: ${q.sources.map(escapeHtml).join(" · ")} · <em>${escapeHtml(q.skill)}</em></div>
      ${renderPassage(q.passage)}
      <div class="q-prompt">${q.prompt}</div>
      ${imgsHtml}
      ${answerSection}
      ${fbHtml}
    </div>
  `;

  document.getElementById("btnBack").disabled = state.queueIdx === 0;
  document.getElementById("btnNext").disabled = state.queueIdx >= state.activeQueue.length - 1;
  renderMathInContainer(main);
}

function renderCramSheetView() {
  const main = document.getElementById("mainView");
  document.getElementById("controlsBar").style.display = "none";
  const tab = state.tabs.find(t => t.id === state.activeTabId);
  if (!tab || !tab.ids.length) {
    main.innerHTML = `<div class="empty-state">No questions in this view.</div>`;
    return;
  }

  const itemsHtml = tab.ids.map((id, i) => {
    const q = QUESTIONS.find(x => x.id === id);
    if (!q) return "";
    const ansText = q.type === "MCQ"
      ? (q.options.find(o => o.id === q.correctOptionId)?.text || "See highlighted option")
      : q.sprAccepted.display;

    return `<div class="cram-item">
      <div class="badge-row" style="margin-bottom:8px;">
        <span class="badge">#${i + 1}</span>
        <span class="badge ${q.module.toLowerCase()}">${q.section} • ${q.module}</span>
        <span class="badge diff-${q.difficulty}">${q.difficulty}</span>
        ${q.isMustCheck ? `<span class="badge must">⚡ Must Check</span>` : ""}
        <span class="badge overlap">${q.overlapCount} PDFs</span>
      </div>
      ${renderPassage(q.passage)}
      <div class="q-prompt" style="margin-bottom:8px;">${q.prompt}</div>
      ${(q.images || []).map(im => `<div class="diagram-wrap"><div class="diagram-box" onclick="openZoom('${im.src}')"><img src="${im.src}" alt="Diagram"/></div></div>`).join("")}
      <div class="cram-answer-box ${state.cramShowAnswers ? "" : "hidden-ans"}"
           onclick="if(!state.cramShowAnswers){ this.classList.remove('hidden-ans'); this.innerHTML='<strong>Answer:</strong> ' + this.dataset.ans; }"
           data-ans="${escapeHtml(ansText)}">
        ${state.cramShowAnswers ? `<strong>Answer:</strong> ${ansText}` : "Tap to peek answer"}
      </div>
    </div>`;
  }).join("");

  main.innerHTML = `
    <div class="cram-header">
      <strong>📄 Cram Sheet: ${escapeHtml(tab.label)} (${tab.ids.length})</strong>
      <button onclick="state.cramShowAnswers = !state.cramShowAnswers; renderAll();">
        ${state.cramShowAnswers ? "🙈 Hide All Answers" : "👁 Show All Answers"}
      </button>
    </div>
    ${itemsHtml}
  `;
  renderMathInContainer(main);
}

function renderAll() {
  renderFilterChips();
  renderTabs();
  renderProgressAndGrid();
  if (state.cramMode) renderCramSheetView();
  else renderCardView();
}

// =========================================================
// 8. INTERACTIONS & MODALS
// =========================================================
function sprKey(k) {
  const inp = document.getElementById("sprInputField");
  if (!inp) return;
  if (k === "C") inp.value = "";
  else if (k === "⌫") inp.value = inp.value.slice(0, -1);
  else if (k === "-") {
    inp.value = inp.value.startsWith("-") ? inp.value.slice(1) : "-" + inp.value;
  } else {
    inp.value += k;
  }
  inp.focus();
}

function toggleSource(src) {
  if (state.activeSources.has(src)) {
    if (state.activeSources.size > 1) state.activeSources.delete(src);
  } else state.activeSources.add(src);
  rebuildTabs(false);
}
function toggleModule(m) {
  if (state.activeModules.has(m)) {
    if (state.activeModules.size > 1) state.activeModules.delete(m);
  } else state.activeModules.add(m);
  rebuildTabs(false);
}
function toggleDiff(d) {
  if (state.activeDiffs.has(d)) {
    if (state.activeDiffs.size > 1) state.activeDiffs.delete(d);
  } else state.activeDiffs.add(d);
  rebuildTabs(false);
}
function toggleTheme(th) {
  if (state.excludedThemes.has(th)) state.excludedThemes.delete(th);
  else state.excludedThemes.add(th);
  rebuildTabs(false);
}
function onTabClick(tabId) {
  clearAutoNext();
  openTab(tabId, false);
  renderAll();
}

function openZoom(src) {
  document.getElementById("zoomImg").src = src;
  document.getElementById("zoomModal").classList.add("open");
}
function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

function openVariantModal(vgId, currentQId) {
  const twins = QUESTIONS.filter(q => q.variantGroupId === vgId);
  const body = document.getElementById("variantModalBody");
  body.innerHTML = twins.map((q, idx) => `
    <div style="padding:10px; border:1px solid var(--border); border-radius:10px; margin-bottom:9px; background:var(--bg);">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
        <strong>Twin ${idx + 1} · ${q.id === currentQId ? "(Current)" : q.module + " • " + q.difficulty}</strong>
        ${q.id !== currentQId ? `<button class="icon-btn" onclick="jumpToVariant('${q.id}')">Open Twin →</button>` : ""}
      </div>
      <div style="font-size:13.5px;">${q.prompt}</div>
    </div>
  `).join("");
  renderMathInContainer(body);
  document.getElementById("variantModal").classList.add("open");
}

function jumpToVariant(qId) {
  closeModal("variantModal");
  for (const t of state.tabs) {
    if (t.ids.includes(qId)) {
      openTab(t.id, false);
      jumpToQuestion(qId);
      return;
    }
  }
  state.groupMode = "allMixed";
  rebuildTabs(false);
  jumpToQuestion(qId);
}

// =========================================================
// 9. EVENT LISTENERS
// =========================================================
document.querySelectorAll("#sectionFilter button").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll("#sectionFilter button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    state.section = btn.dataset.sec;
    rebuildTabs(false);
  };
});

document.querySelectorAll("#groupMode button").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll("#groupMode button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    state.groupMode = btn.dataset.grp;
    state.mockDeckIds = null;
    rebuildTabs(false);
  };
});

document.getElementById("btnMustCheckMode").onclick = function () {
  state.mustCheckOnly = !state.mustCheckOnly;
  this.classList.toggle("must-active", state.mustCheckOnly);
  rebuildTabs(false);
};

document.getElementById("searchInput").oninput = (e) => {
  state.search = e.target.value;
  rebuildTabs(false);
};
document.getElementById("sortSelect").onchange = (e) => {
  state.sort = e.target.value;
  rebuildTabs(false);
};
document.getElementById("chkUniqueVariant").onchange = (e) => {
  state.onePerVariant = e.target.checked;
  rebuildTabs(false);
};
document.getElementById("btnToggleFilters").onclick = () => {
  document.getElementById("filtersDrawer").classList.toggle("open");
};
document.getElementById("btnThemesAll").onclick = () => {
  state.excludedThemes.clear();
  rebuildTabs(false);
};
document.getElementById("btnThemesNone").onclick = () => {
  ALL_THEMES.forEach(t => state.excludedThemes.add(t));
  rebuildTabs(false);
};

document.getElementById("btnCramToggle").onclick = function () {
  state.cramMode = !state.cramMode;
  this.classList.toggle("active", state.cramMode);
  renderAll();
};
document.getElementById("btnThumbToggle").onclick = function () {
  state.thumbMode = !state.thumbMode;
  document.body.classList.toggle("thumb-mode", state.thumbMode);
  this.classList.toggle("active", state.thumbMode);
};
document.getElementById("btnDarkCrop").onclick = function () {
  state.smartDarkCrops = !state.smartDarkCrops;
  document.body.classList.toggle("smart-dark-crops", state.smartDarkCrops);
  this.classList.toggle("active", state.smartDarkCrops);
};

document.getElementById("btnBack").onclick = () => moveCard(-1);
document.getElementById("btnNext").onclick = () => moveCard(1);
document.getElementById("btnShowAns").onclick = () => {
  const q = QUESTIONS.find(x => x.id === state.activeQueue[state.queueIdx]);
  if (!q) return;
  state.revealedCard = true;
  state.cardFeedback = {
    ok: true,
    type: "info",
    msg: q.type === "MCQ"
      ? "Answer revealed (progress unchanged until you select an option)."
      : `Accepted SPR: ${q.sprAccepted.display}`
  };
  renderAll();
};

document.getElementById("chkAutoNext").onchange = (e) => state.autoNext = e.target.checked;
document.getElementById("chkAutoRequeue").onchange = (e) => state.autoRequeue = e.target.checked;

// Repeat Errors Only (pulls Red + Amber from active tab)
document.getElementById("btnRepeatErrors").onclick = () => {
  const tab = state.tabs.find(t => t.id === state.activeTabId);
  if (!tab) return;
  const errIds = tab.ids.filter(id => state.progress[id] === "wrong" || state.progress[id] === "fixed");
  if (!errIds.length) {
    state.cardFeedback = { type: "info", msg: "No Red (missed) or Amber (retry-fixed) questions in this tab yet!" };
    renderAll();
    return;
  }
  state.repeatErrorsMode = true;
  state.activeQueue = errIds;
  state.queueIdx = 0;
  state.revealedCard = false;
  state.cardFeedback = null;
  renderAll();
};

// Reset Active Set Only (keeps global progress in other sets intact)
document.getElementById("btnResetSet").onclick = () => {
  const tab = state.tabs.find(t => t.id === state.activeTabId);
  if (!tab) return;
  tab.ids.forEach(id => {
    delete state.progress[id];
    delete state.missedInRun[id];
  });
  saveGlobal();
  openTab(tab.id, false);
  renderAll();
};

// Mock Module Builder
document.getElementById("btnMockModal").onclick = () => {
  document.getElementById("mockModal").classList.add("open");
};
document.getElementById("btnBuildMock").onclick = () => {
  const sec = document.getElementById("mockSection").value;
  const strat = document.getElementById("mockStrategy").value;
  const pool = getFilteredQuestions().filter(q => sec === "Both" ? true : q.section === sec);

  if (strat === "hard") {
    pool.sort((a, b) => (b.difficulty === "Hard" ? 1 : 0) - (a.difficulty === "Hard" ? 1 : 0) || (b.isMustCheck ? 1 : 0) - (a.isMustCheck ? 1 : 0));
  } else if (strat === "unseen") {
    const rank = id => !state.progress[id] ? 0 : (state.progress[id] === "wrong" ? 1 : 2);
    pool.sort((a, b) => rank(a.id) - rank(b.id));
  } else {
    pool.sort(() => Math.random() - 0.5);
  }

  const targetCount = sec === "RW" ? 27 : (sec === "Math" ? 22 : 49);
  const picked = pool.slice(0, targetCount).map(q => q.id);

  state.mockDeckIds = picked;
  state.mockTitle = `🧪 Mock ${sec} (${picked.length}/${targetCount})`;
  state.groupMode = "mock";
  document.querySelectorAll("#groupMode button").forEach(b => b.classList.remove("active"));
  closeModal("mockModal");
  rebuildTabs(false);
};

// Sync Modal
document.getElementById("btnSyncModal").onclick = () => {
  const payload = { v: 3, p: state.progress, m: state.missedInRun, ts: Date.now() };
  const code = btoa(unescape(encodeURIComponent(JSON.stringify(payload))));
  document.getElementById("syncExportBox").value = code;
  document.getElementById("syncMsg").textContent = "";
  document.getElementById("syncModal").classList.add("open");
};
document.getElementById("btnCopySync").onclick = async () => {
  const box = document.getElementById("syncExportBox");
  box.select();
  try { await navigator.clipboard.writeText(box.value); } catch {}
  document.getElementById("syncMsg").textContent = "Copied sync code to clipboard!";
};
document.getElementById("btnResetAllGlobal").onclick = () => {
  state.progress = {};
  state.missedInRun = {};
  saveGlobal();
  closeModal("syncModal");
  rebuildTabs(false);
};
function importSync(mergeMode) {
  try {
    const raw = document.getElementById("syncImportBox").value.trim();
    const parsed = JSON.parse(decodeURIComponent(escape(atob(raw))));
    if (!parsed || typeof parsed.p !== "object") throw new Error("Invalid code");
    if (mergeMode) {
      state.progress = { ...state.progress, ...parsed.p };
      state.missedInRun = { ...state.missedInRun, ...(parsed.m || {}) };
    } else {
      state.progress = parsed.p;
      state.missedInRun = parsed.m || {};
    }
    saveGlobal();
    document.getElementById("syncMsg").textContent = mergeMode ? "Merged progress successfully!" : "Overwrote progress from sync code!";
    rebuildTabs(true);
  } catch {
    document.getElementById("syncMsg").textContent = "Invalid sync code — please verify your paste.";
  }
}
document.getElementById("btnMergeSync").onclick = () => importSync(true);
document.getElementById("btnReplaceSync").onclick = () => importSync(false);

// Close modals on backdrop click
document.querySelectorAll(".modal-backdrop").forEach(m => {
  m.addEventListener("click", (e) => {
    if (e.target === m) m.classList.remove("open");
  });
});

// Init on load (and re-render KaTeX once scripts finish)
window.addEventListener("DOMContentLoaded", () => {
  rebuildTabs(false);
  setTimeout(() => renderMathInContainer(document.getElementById("mainView")), 250);
});
</script>
</body>
</html>
```

---

### Quick Guided Test Inside the Preview
Once you open `sat-cram-preview.html`:
* Click **Q1 (`M2 • Hard • ⚡ Must Check`)**, pick a wrong option first -> watch it mark **Red** and **Auto Re-Queue +3 cards ahead**; solve it right when it returns -> watch it turn **Amber**, and verify **`🔁 Повторить только ошибки`** pulls both **Red + Amber** cards.
* Click **`🔗 Variant (2)`** on Q1 to jump straight to its number-tweaked twin variant.
* Try **Q4 (SPR `2/3`)** -> test `.66` (rejected with exact SAT precision explanation) vs `.6666` / `.6667` / `0.666` / `2/3` (accepted!).
* Toggle **`🌙 Smart Crop`**, click any diagram to **Zoom**, toggle **`👍 Thumb`** on mobile width, click **`⚡ Check These`**, and click themes in **`Filters`** to strike-through/deselect topics.

Want to tweak anything in this UI/layout, or build the **Python AI PDF-to-JSON + Diagram Cropper pipeline** next so you can feed your real prediction PDFs into it?

---

## You

1. The Visual Design System (Warm Sticker & Paper Aesthetic)
Replace the dark, high-density dashboard styling with a warm, physical stationery feel:
Color Palette:
Canvas / Desk Background: Warm parchment #F7EBDA with a subtle 28px dot pattern (#DFC5A8), plus optional square-grid (#EBD7C0) or blank background toggles.
Cards, Floating Bars & Modals: Creamy off-white #FFF9F0.
Borders & Ink: Deep cocoa/espresso #4A2E1E for all borders (2px solid), primary dark text #2A1D16, and muted warm brown #6E5A4C for secondary labels.
Secondary Chips & Dividers: Soft cream #F6E6D0 for pills/segmented track backgrounds, and dashed dividers #EAD8C6 inside modals and drawers.
Primary Accent / Highlights: Butterscotch gold #EBC27A (with #D9A45A subtle inner bottom bevel on primary action buttons).
3-State Progress Colors (all framed with 2px solid #4A2E1E):
First-try Correct: Pastel mint #C9F2B5.
Fixed on Retry: Butterscotch gold #EBC27A.
Missed / Wrong: Soft coral #FFD3D3.
Typography & Tactile Geometry:
Use Fredoka (weights 400, 500, 600, with a rounded system sans fallback) for all UI text and cards, keeping KaTeX for math formulas and tabular numerals for counters/timers.
Use generous rounded corners (18px–26px on cards, modals, and floating toolbars; 12px–16px on buttons and options; full pill radius on tags and filter chips).
Replace soft blurred shadows with crisp solid offset bottom shadows (0 3px 0 #4A2E1E on floating bars and primary buttons, 0 4px 0 #4A2E1E on cards and modals, 0 2px 0 #4A2E1E on small tiles and option chips).
Physical Micro-Interactions:
Use a smooth "settle" easing curve (cubic-bezier(.22, .8, .3, 1)) rather than bouncy springs.
On press, buttons and option chips should translate down 2px with a subtle vertical squash onto their hard shadow (collapsing the shadow).
Give new question cards a soft drop-in landing transition, right answers a gentle lift, wrong answers a brief horizontal/squash shake, and modals a soft fade-and-settle—all disabled automatically when prefers-reduced-motion is active.
Diagrams Without Color-Inversion Hacks:
Remove the dark-mode "Smart Crop" inversion toggle. Because cards are now warm cream/white paper, white-background PDF crops blend naturally as-is. Frame diagrams in a clean 2px solid #4A2E1E rounded box, and restyle the zoom lightbox as a matching cream-and-espresso modal.
2. Intuitive Screen Hierarchy (Decluttering the Workspace)
Right now, the app stacks a header, a multi-row filter panel, PDF/module/difficulty/theme chips, a tab strip, a progress bar, a number grid, the question card, and a bottom control bar all on screen at once. That forces the user to scan too much chrome before reading a single question.
Re-organize the screen around one centered Question Card with open desk space, pushing controls into floating corner/edge capsules (50px tall rounded bars with 2px solid #4A2E1E and 0 3px 0 #4A2E1E):
Top-Left Capsule (Navigation + Picker Trigger):
Put the compact brand mark, a Prev arrow button, a central two-line status pill (small muted text for the active set/collection + bold text for the current topic and question number + chevron), and a Next arrow button.
Clicking the central status pill opens the Question & Filter Picker Modal.
Top-Right Capsule (Primary Modes & Menu):
Show only the top-level study switches: ⚡ Check These, 📄 Cram Sheet, 🧪 Mock Builder, and a ☰ Menu button.
Tuck secondary utilities (Sync, Repeat Errors Only, Reset Set, Auto-Next, Auto Re-Queue, background dot/grid/blank toggle) into the Menu popover or a clean tabbed Settings modal.
Dedicated Question & Filter Picker Modal:
Move all heavy filtering out of the main screen and into this modal:
Top row: live Search / Jump-to-number input, a Random button, and a Close button.
Filter rows: clickable pill chips for Domains/Themes (deselect mode), PDF Sources, and Modules (M1/M2), plus segmented pill bars (#F6E6D0 track with bordered cream active tab) for Section (All / R&W / Math), Difficulty, Status (Any / Unseen / Wrong / Starred), Grouping (By Topic / By File / By Overlap / All Mixed), Sort, and 1 per Variant.
Bottom area: grouped, scrollable grid of compact numbered tiles (44px tall, 2px border) colored by Mint / Butterscotch / Coral / White so the user can see progress across every set and jump straight to any question, paired with a small legend at the bottom.
Compact Set Strip (Optional on Main View):
Instead of a bulky progress panel above the card, show at most a slim row of tiny numbered square slots (30px × 30px, Mint/Butterscotch/Coral, with a small corner dot on Must-Check questions) inside or beside the top bar so jumping within the active chunk stays effortless without crowding the question.
Bottom Floating Capsule (Primary Actions):
Keep Back, Show Answer, and Check / Next in one floating bottom-center capsule with 40px–44px touch targets and tiny printed shortcut keycaps on the buttons. Because the edge capsules are already thumb-friendly on phones and tablets, remove the separate "Thumb Mode" toggle that jumps the layout around.
Consistent Sub-Views & Cards:
Question Card: Use a tilted cream pill badge (rotate(-2deg)) for the domain/topic, crisp bordered pills for difficulty/overlap/Must-Check/Twin Variants, cream sub-cards with dashed dividers for R&W passages/poetry/paired texts/notes, full-width pill option rows (50px min-height) with circular A/B/C/D letter badges and ✓/✕ indicators, and a chunky sticker keypad for Math grid-ins.
Cram Sheet & Utility Modals: Restyle the Cram Sheet items as stacked cream sticker cards with butterscotch-tinted answer drawers, and convert Mock Builder, Twin Variants, and Cross-Device Sync into matching cream-and-espresso modals with dashed row dividers (2px dashed #EAD8C6) and pill toggles.
3. Clean, Modular Code Architecture
Right now, ai_studio_code mixes sample data, business rules, persistent state, ephemeral UI flags, HTML template strings, and inline onclick="..." calls inside a single script. Make it clean and maintainable by separating it into four strict layers with one-way dependencies:
Pure Domain & Rules Layer (world/ or domain/):
Rule: Zero DOM access (document, window) and zero global state mutation.
Move all data logic here as pure functions that accept inputs and return plain arrays/objects:
Filtering by section, PDF source, module, difficulty, theme exclusion, search query, Must-Check, and 1 per Variant.
Grouping (byTopic, byFile, byOverlap, allMixed), sorting, and chunking into fixed-size tabs.
Mock Module selection logic (balanced, hard/must-check priority, unseen/weak first).
Digital SAT SPR grid-in validator (validateSPR) and deterministic/cached option shuffling.
Core Infrastructure Layer (core/):
Isolate localStorage persistence, cross-device sync payload encoding/decoding/merging, saved user preferences, DOM lookup helpers, HTML escaping, and KaTeX auto-render wrappers.
Split the giant state object into three separate structures:
Preferences (persisted): autoNext, autoRequeue, onePerVariant, background grid choice.
Progress (persisted): the 3-state map keyed by stable question ID (correct / fixed / wrong) and missedInRun.
Session State (ephemeral, in-memory only): active tab ID, active queue (including +3 re-queued cards), current queue index, revealed state, current feedback banner, option-shuffle cache, and active timers.
Self-Contained View Controllers (desk/ or ui/):
Split each UI surface into its own factory module (e.g., Question Card view, Question & Filter Picker modal, Cram Sheet view, Set Progress bar, Utility modals).
Dependency Injection: Never let a view module reach out to global variables or mutate state directly. When creating each view, pass it a small interface of getters and callbacks (for example: onSelectOption, onSubmitSpr, onNavigate, onFilterChange, onResetSet).
Eliminate Inline onclick="..." Attributes: Stop concatenating function calls into HTML template strings. Render clean data-* attributes (data-opt-id, data-q-id, data-tab-id, data-theme) and attach event listeners cleanly inside each view module via event delegation. This eliminates escaping bugs and keeps functions off window.
Thin App Coordinator (app.js):
Keep the main entry file strictly for booting: loading questions, restoring Preferences and Progress, instantiating the view controllers, routing callbacks between the pure Domain layer and the Views, and registering global keyboard shortcuts (with active-input focus checks so shortcuts never trigger while typing in Search or SPR fields).
Keep CSS and JS in separate files (styles.css + ES modules via type="module") during development; only bundle into a single HTML file at the end if single-file distribution is specifically required.

I also can't understand what thumb or cram sheet or check these means just by looking at them. I would probably skip them if I didn't know what they are

---

## AI Studio

I rebuilt the entire app to match your **Warm Sticker & Paper** design system, decluttered workspace hierarchy, and strict 4-layer ES module architecture (`domain/` → `core/` → `ui/` → `app.js`).

### Solving the Confusing Labels
To make every button self-explanatory at a glance (with zero guesswork):
* **Thumb Mode** → **Removed** (the floating top and bottom edge capsules are already naturally thumb-reachable on phones).
* **Check These** → Renamed **`Tricky & New`** *(tooltip + card banner: "High-trap & unfamiliar SAT questions — especially Math")*.
* **Cram Sheet** → Renamed **`Q&A List`** *(tooltip: "View all questions and answers on one scrollable page")*.
* **Mock Builder** → Renamed **`Build Mock`** *(tooltip: "Create a balanced 27 R&W / 22 Math practice set")*.

---

### Project File Structure
Create a folder named `sat-cram/` with these files:

```text
sat-cram/
├── index.html
├── styles.css
├── app.js
├── domain/
│   ├── questions.js
│   ├── filters.js
│   ├── spr.js
│   └── shuffle.js
├── core/
│   ├── storage.js
│   ├── sync.js
│   └── dom.js
└── ui/
    ├── capsules.js
    ├── questionCard.js
    ├── pickerModal.js
    ├── listView.js
    └── modals.js
```

---

### 1. `index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="theme-color" content="#F7EBDA" />
  <title>SAT Paper Cram — Warm Sticker Q&A</title>

  <!-- Fredoka rounded typography + KaTeX math rendering -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600&display=swap" rel="stylesheet" />

  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>

  <link rel="stylesheet" href="./styles.css" />
</head>
<body class="bg-dots">
  <div class="desk-shell">
    <!-- Top Floating Corner Capsules -->
    <header class="top-capsules">
      <div class="capsule capsule-left" id="topLeftCapsule"></div>
      <div class="capsule capsule-right" id="topRightCapsule"></div>
    </header>

    <!-- Slim Compact Set Strip (30px numbered squares) -->
    <nav class="compact-strip-wrap" id="compactStrip"></nav>

    <!-- Centered Workspace (Question Card OR Q&A List View) -->
    <main class="workspace-center" id="workspaceCenter"></main>

    <!-- Floating Bottom Capsule (Primary Actions) -->
    <footer class="bottom-capsule-wrap" id="bottomCapsuleWrap"></footer>
  </div>

  <!-- Question & Filter Picker Modal -->
  <div class="modal-backdrop" id="pickerModal" aria-hidden="true"></div>

  <!-- Menu & Settings Popover / Modal -->
  <div class="modal-backdrop" id="menuModal" aria-hidden="true"></div>

  <!-- Diagram Zoom Lightbox Modal -->
  <div class="modal-backdrop" id="zoomModal" aria-hidden="true"></div>

  <!-- Twin / Variant Modal -->
  <div class="modal-backdrop" id="variantModal" aria-hidden="true"></div>

  <!-- Build Mock Modal -->
  <div class="modal-backdrop" id="mockModal" aria-hidden="true"></div>

  <!-- Cross-Device Sync Modal -->
  <div class="modal-backdrop" id="syncModal" aria-hidden="true"></div>

  <script type="module" src="./app.js"></script>
</body>
</html>
```

---

### 2. `styles.css`

```css
:root {
  --desk: #F7EBDA;
  --dot: #DFC5A8;
  --grid-line: #EBD7C0;
  --paper: #FFF9F0;
  --cream: #F6E6D0;
  --dashed: #EAD8C6;
  --ink: #4A2E1E;
  --text: #2A1D16;
  --muted: #6E5A4C;
  --gold: #EBC27A;
  --gold-bevel: #D9A45A;
  --mint: #C9F2B5;
  --coral: #FFD3D3;
  --lavender: #EAE0FF;

  --ease-settle: cubic-bezier(.22, .8, .3, 1);
  --shadow-tile: 0 2px 0 var(--ink);
  --shadow-bar: 0 3px 0 var(--ink);
  --shadow-card: 0 4px 0 var(--ink);
}

* {
  box-sizing: border-box;
  -webkit-tap-highlight-color: transparent;
}

html, body {
  margin: 0;
  padding: 0;
  min-height: 100%;
  font-family: "Fredoka", ui-rounded, "SF Pro Rounded", "Nunito", system-ui, -apple-system, sans-serif;
  font-weight: 400;
  color: var(--text);
  background-color: var(--desk);
  font-size: 16px;
  line-height: 1.5;
}

/* Desk Background Patterns */
body.bg-dots {
  background-image: radial-gradient(var(--dot) 1.75px, transparent 1.75px);
  background-size: 28px 28px;
}
body.bg-grid {
  background-image:
    linear-gradient(to right, var(--grid-line) 1.5px, transparent 1.5px),
    linear-gradient(to bottom, var(--grid-line) 1.5px, transparent 1.5px);
  background-size: 28px 28px;
}
body.bg-blank {
  background-image: none;
}

.tabular {
  font-variant-numeric: tabular-nums;
}

button, input, select, textarea {
  font: inherit;
  color: inherit;
}

/* Tactile Sticker Button Base */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  border: 2px solid var(--ink);
  border-radius: 14px;
  background: var(--paper);
  color: var(--text);
  font-weight: 500;
  padding: 7px 13px;
  min-height: 40px;
  cursor: pointer;
  box-shadow: var(--shadow-tile);
  transition: transform 140ms var(--ease-settle), box-shadow 140ms var(--ease-settle), background-color 140ms var(--ease-settle);
  user-select: none;
}
.btn:hover:not(:disabled) {
  background: var(--cream);
}
.btn:active:not(:disabled) {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}
.btn:disabled {
  opacity: 0.42;
  cursor: not-allowed;
}
.btn.btn-primary {
  background: var(--gold);
  box-shadow: inset 0 -3px 0 var(--gold-bevel), var(--shadow-bar);
  font-weight: 600;
}
.btn.btn-primary:hover:not(:disabled) {
  background: #f0ca86;
}
.btn.btn-primary:active:not(:disabled) {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: inset 0 -1px 0 var(--gold-bevel), 0 0 0 var(--ink);
}
.btn.btn-active {
  background: var(--gold);
}
.btn.btn-danger {
  background: var(--coral);
}
.btn-icon {
  min-width: 38px;
  padding: 6px 10px;
}

/* Desk Layout */
.desk-shell {
  max-width: 1080px;
  margin: 0 auto;
  padding: 16px 16px 104px;
}

/* Floating Edge Capsules (50px tall) */
.top-capsules {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.capsule {
  min-height: 50px;
  background: var(--paper);
  border: 2px solid var(--ink);
  border-radius: 25px;
  box-shadow: var(--shadow-bar);
  padding: 5px 8px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.capsule-left {
  max-width: 100%;
}

.brand-sticker {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--gold);
  border: 2px solid var(--ink);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
  flex-shrink: 0;
}

.nav-arrow {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 2px solid var(--ink);
  background: var(--cream);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  cursor: pointer;
  box-shadow: var(--shadow-tile);
  transition: transform 140ms var(--ease-settle), box-shadow 140ms var(--ease-settle);
  flex-shrink: 0;
}
.nav-arrow:active:not(:disabled) {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}
.nav-arrow:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.status-trigger {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  padding: 2px 12px;
  border-radius: 16px;
  border: 2px solid transparent;
  background: transparent;
  cursor: pointer;
  text-align: left;
  min-width: 150px;
  transition: background-color 140ms var(--ease-settle), border-color 140ms var(--ease-settle);
}
.status-trigger:hover {
  background: var(--cream);
  border-color: var(--ink);
}
.status-sub {
  font-size: 11px;
  line-height: 1.1;
  color: var(--muted);
  font-weight: 500;
}
.status-main {
  font-size: 14px;
  line-height: 1.25;
  color: var(--text);
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 5px;
}

.capsule-right {
  flex-wrap: wrap;
}
.cap-mode-btn {
  border: 2px solid transparent;
  background: transparent;
  border-radius: 999px;
  padding: 6px 12px;
  font-size: 13.5px;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  transition: all 140ms var(--ease-settle);
}
.cap-mode-btn:hover {
  background: var(--cream);
}
.cap-mode-btn.active {
  background: var(--gold);
  border-color: var(--ink);
  box-shadow: var(--shadow-tile);
  font-weight: 600;
}
.cap-mode-btn:active {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}

/* Slim Compact Set Strip (30x30 squares) */
.compact-strip-wrap {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}
.compact-strip {
  display: inline-flex;
  flex-wrap: wrap;
  justify-content: center;
  align-items: center;
  gap: 6px;
  background: rgba(255, 249, 240, 0.72);
  border: 2px solid var(--ink);
  border-radius: 18px;
  padding: 6px 10px;
  box-shadow: var(--shadow-tile);
}
.slot-sq {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  border: 2px solid var(--ink);
  background: var(--paper);
  font-size: 12px;
  font-weight: 600;
  color: var(--text);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
  box-shadow: var(--shadow-tile);
  transition: transform 130ms var(--ease-settle), box-shadow 130ms var(--ease-settle);
}
.slot-sq:active {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}
.slot-sq.state-correct { background: var(--mint); }
.slot-sq.state-fixed { background: var(--gold); }
.slot-sq.state-wrong { background: var(--coral); }
.slot-sq.current {
  outline: 3px solid var(--ink);
  outline-offset: 1px;
  transform: translateY(-2px);
}
.slot-sq.has-tricky::after {
  content: "";
  position: absolute;
  top: 2px;
  right: 2px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--ink);
}

/* Centered Question Card */
.workspace-center {
  max-width: 720px;
  margin: 0 auto;
}

.q-card {
  background: var(--paper);
  border: 2px solid var(--ink);
  border-radius: 24px;
  box-shadow: var(--shadow-card);
  padding: 22px 24px 24px;
  animation: cardSettle 230ms var(--ease-settle);
}

@keyframes cardSettle {
  from {
    opacity: 0;
    transform: translateY(-10px) scale(0.985);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.q-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 2px dashed var(--dashed);
}

.q-badges {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 11px;
  border-radius: 999px;
  border: 2px solid var(--ink);
  background: var(--cream);
  font-size: 12.5px;
  font-weight: 500;
  color: var(--text);
}
.pill.tilted-topic {
  background: var(--paper);
  font-weight: 600;
  transform: rotate(-2deg);
  box-shadow: var(--shadow-tile);
}
.pill.diff-Easy { background: var(--mint); }
.pill.diff-Medium { background: var(--cream); }
.pill.diff-Hard { background: var(--coral); }
.pill.tricky-pill { background: var(--gold); font-weight: 600; }
.pill.variant-pill {
  background: var(--lavender);
  cursor: pointer;
  box-shadow: var(--shadow-tile);
  transition: transform 130ms var(--ease-settle), box-shadow 130ms var(--ease-settle);
}
.pill.variant-pill:active {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}

.star-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 2px solid var(--ink);
  background: var(--paper);
  font-size: 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: var(--shadow-tile);
  transition: transform 130ms var(--ease-settle), box-shadow 130ms var(--ease-settle);
}
.star-btn.starred {
  background: var(--gold);
}
.star-btn:active {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}

.q-meta-sub {
  font-size: 12.5px;
  color: var(--muted);
  margin-bottom: 12px;
}

.mode-callout {
  background: #FFF3D8;
  border: 2px dashed var(--ink);
  border-radius: 14px;
  padding: 8px 12px;
  font-size: 13px;
  color: var(--text);
  margin-bottom: 14px;
}

/* R&W Sub-Cards */
.rw-subcard {
  background: var(--cream);
  border: 2px solid var(--ink);
  border-radius: 16px;
  padding: 13px 15px;
  margin-bottom: 14px;
  font-size: 15px;
  line-height: 1.62;
}
.rw-paired-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 14px;
}
@media (max-width: 660px) {
  .rw-paired-grid { grid-template-columns: 1fr; }
}
.rw-text-box {
  background: var(--cream);
  border: 2px solid var(--ink);
  border-radius: 16px;
  padding: 12px 14px;
  font-size: 14.5px;
  line-height: 1.58;
}
.rw-text-tag {
  display: inline-block;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  background: var(--paper);
  border: 2px solid var(--ink);
  border-radius: 999px;
  padding: 1px 8px;
  margin-bottom: 6px;
}
.rw-poetry {
  white-space: pre-line;
  font-style: italic;
}
.rw-notes ul {
  margin: 6px 0 0;
  padding-left: 18px;
}
.rw-notes li { margin-bottom: 4px; }
.rw-subcard u, .q-prompt u {
  text-decoration-thickness: 2px;
  text-underline-offset: 3px;
  text-decoration-color: var(--ink);
}
.blank-slot {
  display: inline-block;
  min-width: 64px;
  border-bottom: 2px solid var(--ink);
  text-align: center;
  font-weight: 600;
  padding: 0 5px;
}

.q-prompt {
  font-size: 16.5px;
  line-height: 1.62;
  margin-bottom: 16px;
}

/* Native Data Tables */
.q-card table, .cram-card table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
  background: var(--paper);
  border: 2px solid var(--ink);
  border-radius: 12px;
  overflow: hidden;
  font-size: 14px;
}
.q-card th, .q-card td, .cram-card th, .cram-card td {
  border: 1.5px solid var(--ink);
  padding: 7px 10px;
  text-align: center;
}
.q-card th, .cram-card th {
  background: var(--cream);
  font-weight: 600;
}

/* Clean White-Paper Diagrams (Zero Inversion Hacks) */
.diagram-wrap {
  margin: 14px 0;
  text-align: center;
}
.diagram-frame {
  display: inline-block;
  position: relative;
  max-width: 100%;
  background: #FFFFFF;
  border: 2px solid var(--ink);
  border-radius: 16px;
  padding: 8px;
  box-shadow: var(--shadow-tile);
  cursor: zoom-in;
}
.diagram-frame img {
  display: block;
  max-width: 100%;
  max-height: 260px;
  margin: 0 auto;
}
.zoom-pill {
  position: absolute;
  bottom: 8px;
  right: 8px;
  background: var(--paper);
  border: 2px solid var(--ink);
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 9px;
  pointer-events: none;
}

/* Pill Option Rows */
.options-stack {
  display: grid;
  gap: 10px;
}
.options-grid-2 {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}
@media (max-width: 600px) {
  .options-grid-2 { grid-template-columns: 1fr; }
}

.option-row {
  width: 100%;
  min-height: 50px;
  padding: 10px 14px;
  border-radius: 16px;
  border: 2px solid var(--ink);
  background: var(--paper);
  box-shadow: var(--shadow-tile);
  display: flex;
  align-items: center;
  gap: 12px;
  text-align: left;
  cursor: pointer;
  transition: transform 150ms var(--ease-settle), box-shadow 150ms var(--ease-settle), background-color 150ms var(--ease-settle);
}
.option-row:hover:not(:disabled) {
  background: var(--cream);
}
.option-row:active:not(:disabled) {
  transform: translateY(2px) scaleY(0.98);
  box-shadow: 0 0 0 var(--ink);
}
.option-badge {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 2px solid var(--ink);
  background: var(--cream);
  font-weight: 600;
  font-size: 13px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.option-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 15px;
}
.option-status {
  font-weight: 600;
  font-size: 16px;
  flex-shrink: 0;
}
.opt-img-box {
  position: relative;
  display: inline-block;
  max-width: 190px;
  background: #FFFFFF;
  border: 2px solid var(--ink);
  border-radius: 10px;
  overflow: hidden;
  padding: 4px;
}
.opt-img-box img {
  display: block;
  width: 100%;
  height: auto;
}
.opt-zoom-tag {
  position: absolute;
  top: 4px;
  right: 4px;
  background: var(--paper);
  border: 1.5px solid var(--ink);
  border-radius: 999px;
  padding: 1px 6px;
  font-size: 11px;
  font-weight: 600;
  cursor: zoom-in;
}

.option-row.is-correct {
  background: var(--mint);
  animation: optLift 240ms var(--ease-settle);
}
.option-row.is-correct .option-badge {
  background: var(--paper);
}
.option-row.is-wrong {
  background: var(--coral);
  animation: optShake 280ms var(--ease-settle);
}
.option-row.is-wrong .option-badge {
  background: var(--paper);
}

@keyframes optLift {
  0% { transform: translateY(0); }
  50% { transform: translateY(-3px); }
  100% { transform: translateY(0); }
}
@keyframes optShake {
  0% { transform: translateX(0); }
  25% { transform: translateX(-5px) scaleY(0.98); }
  55% { transform: translateX(5px) scaleY(0.98); }
  80% { transform: translateX(-3px); }
  100% { transform: translateX(0); }
}

/* SPR Chunky Sticker Keypad */
.spr-card {
  background: var(--cream);
  border: 2px solid var(--ink);
  border-radius: 18px;
  padding: 14px;
}
.spr-top {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.spr-input {
  flex: 1;
  min-width: 160px;
  max-width: 240px;
  background: var(--paper);
  border: 2px solid var(--ink);
  border-radius:

---

## You

noo. make it in one file

---

## AI Studio

Got it — **one single `.html` file** that you can save and double-click immediately, with the **Warm Sticker & Paper** aesthetic, the **decluttered floating-capsule layout**, **self-explanatory button labels** (`Tricky & New`, `Q&A List`, `Build Mock`), and the **4-layer modular code structure** (`Domain` → `Core` → `UI` → `App`) cleanly separated inside `<script>` with zero inline `onclick="..."` calls.

Save this as **`sat-cram-warm.html`** and open it in any browser:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <meta name="theme-color" content="#F7EBDA" />
  <title>SAT Paper Cram — Warm Sticker Q&A</title>

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>

  <style>
    :root {
      --desk: #F7EBDA;
      --dot: #DFC5A8;
      --grid: #EBD7C0;
      --paper: #FFF9F0;
      --cream: #F6E6D0;
      --dashed: #EAD8C6;
      --ink: #4A2E1E;
      --text: #2A1D16;
      --muted: #6E5A4C;
      --gold: #EBC27A;
      --gold-bevel: #D9A45A;
      --mint: #C9F2B5;
      --coral: #FFD3D3;
      --lilac: #EAE0FF;
      --ease: cubic-bezier(.22, .8, .3, 1);
      --sh-tile: 0 2px 0 var(--ink);
      --sh-bar: 0 3px 0 var(--ink);
      --sh-card: 0 4px 0 var(--ink);
    }

    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0; padding: 0; min-height: 100%;
      font-family: "Fredoka", ui-rounded, "SF Pro Rounded", system-ui, sans-serif;
      color: var(--text); background-color: var(--desk); font-size: 16px; line-height: 1.5;
    }
    body.bg-dots { background-image: radial-gradient(var(--dot) 1.7px, transparent 1.7px); background-size: 28px 28px; }
    body.bg-grid {
      background-image: linear-gradient(to right, var(--grid) 1.5px, transparent 1.5px), linear-gradient(to bottom, var(--grid) 1.5px, transparent 1.5px);
      background-size: 28px 28px;
    }
    body.bg-blank { background-image: none; }

    .tabular { font-variant-numeric: tabular-nums; }
    button, input, select, textarea { font: inherit; color: inherit; }

    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 7px;
      border: 2px solid var(--ink); border-radius: 14px; background: var(--paper);
      font-weight: 500; padding: 7px 13px; min-height: 40px; cursor: pointer;
      box-shadow: var(--sh-tile); user-select: none;
      transition: transform 140ms var(--ease), box-shadow 140ms var(--ease), background-color 140ms var(--ease);
    }
    .btn:hover:not(:disabled) { background: var(--cream); }
    .btn:active:not(:disabled) { transform: translateY(2px) scaleY(0.98); box-shadow: 0 0 0 var(--ink); }
    .btn:disabled { opacity: 0.42; cursor: not-allowed; }
    .btn.primary { background: var(--gold); box-shadow: inset 0 -3px 0 var(--gold-bevel), var(--sh-bar); font-weight: 600; }
    .btn.primary:hover:not(:disabled) { background: #f1ca85; }
    .btn.primary:active:not(:disabled) { transform: translateY(2px) scaleY(0.98); box-shadow: inset 0 -1px 0 var(--gold-bevel), 0 0 0 var(--ink); }
    .btn.danger { background: var(--coral); }

    .keycap {
      font-size: 11px; font-weight: 600; padding: 1px 6px; border-radius: 6px;
      border: 1.5px solid var(--ink); background: var(--cream); color: var(--muted);
    }
    @media (max-width: 640px) { .keycap { display: none; } }

    .desk-shell { max-width: 1060px; margin: 0 auto; padding: 14px 14px 104px; }

    /* Floating Edge Capsules */
    .top-capsules {
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 12px;
    }
    .capsule {
      min-height: 50px; background: var(--paper); border: 2px solid var(--ink);
      border-radius: 25px; box-shadow: var(--sh-bar); padding: 4px 8px;
      display: inline-flex; align-items: center; gap: 6px; max-width: 100%;
    }
    .brand-dot {
      width: 34px; height: 34px; border-radius: 50%; background: var(--gold);
      border: 2px solid var(--ink); display: inline-flex; align-items: center; justify-content: center;
      font-weight: 600; font-size: 13px; flex-shrink: 0;
    }
    .nav-circle {
      width: 34px; height: 34px; border-radius: 50%; border: 2px solid var(--ink);
      background: var(--cream); display: inline-flex; align-items: center; justify-content: center;
      font-weight: 600; cursor: pointer; box-shadow: var(--sh-tile); flex-shrink: 0;
      transition: transform 130ms var(--ease), box-shadow 130ms var(--ease);
    }
    .nav-circle:active:not(:disabled) { transform: translateY(2px) scaleY(0.98); box-shadow: 0 0 0 var(--ink); }
    .nav-circle:disabled { opacity: 0.4; cursor: not-allowed; }

    .status-pill {
      border: 2px solid transparent; background: transparent; border-radius: 16px;
      padding: 3px 10px; text-align: left; cursor: pointer; min-width: 145px;
      display: flex; flex-direction: column; justify-content: center;
      transition: background-color 130ms var(--ease), border-color 130ms var(--ease);
    }
    .status-pill:hover { background: var(--cream); border-color: var(--ink); }
    .status-sub { font-size: 11px; color: var(--muted); font-weight: 500; line-height: 1.1; }
    .status-main { font-size: 14px; font-weight: 600; line-height: 1.25; display: flex; align-items: center; gap: 4px; }

    .cap-btn {
      border: 2px solid transparent; background: transparent; border-radius: 999px;
      padding: 6px 11px; font-size: 13.5px; font-weight: 500; cursor: pointer;
      display: inline-flex; align-items: center; gap: 5px;
      transition: transform 130ms var(--ease), box-shadow 130ms var(--ease), background-color 130ms var(--ease);
    }
    .cap-btn:hover { background: var(--cream); }
    .cap-btn.active { background: var(--gold); border-color: var(--ink); box-shadow: var(--sh-tile); font-weight: 600; }
    .cap-btn:active { transform: translateY(2px) scaleY(0.98); box-shadow: 0 0 0 var(--ink); }

    /* Compact Set Strip (30x30 squares) */
    .strip-wrap { display: flex; justify-content: center; margin-bottom: 14px; }
    .compact-strip {
      display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 6px;
      background: rgba(255,249,240,0.8); border: 2px solid var(--ink);
      border-radius: 16px; padding: 6px 10px; box-shadow: var(--sh-tile);
    }
    .slot-sq {
      width: 30px; height: 30px; border-radius: 9px; border: 2px solid var(--ink);
      background: var(--paper); font-size: 12px; font-weight: 600; cursor: pointer;
      display: inline-flex; align-items: center; justify-content: center; position: relative;
      box-shadow: var(--sh-tile); transition: transform 130ms var(--ease), box-shadow 130ms var(--ease);
    }
    .slot-sq:active { transform: translateY(2px) scaleY(0.98); box-shadow: 0 0 0 var(--ink); }
    .slot-sq.st-correct { background: var(--mint); }
    .slot-sq.st-fixed { background: var(--gold); }
    .slot-sq.st-wrong { background: var(--coral); }
    .slot-sq.current { outline: 3px solid var(--ink); outline-offset: 1px; transform: translateY(-2px); }
    .slot-sq.tricky-dot::after {
      content: ""; position: absolute; top: 2px; right: 2px; width: 6px; height: 6px; border-radius: 50%; background: var(--ink);
    }

    /* Centered Card */
    .workspace { max-width: 720px; margin: 0 auto; }
    .q-card {
      background: var(--paper); border: 2px solid var(--ink); border-radius: 24px;
      box-shadow: var(--sh-card); padding: 20px 22px 22px; animation: cardLand 220ms var(--ease);
    }
    @keyframes cardLand {
      from { opacity: 0; transform: translateY(-8px) scale(0.985); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    .q-head {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 8px; margin-bottom: 12px; padding-bottom: 12px; border-bottom: 2px dashed var(--dashed);
    }
    .badges { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }
    .pill {
      display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px;
      border-radius: 999px; border: 2px solid var(--ink); background: var(--cream);
      font-size: 12.5px; font-weight: 500;
    }
    .pill.topic-tilt { background: var(--paper); font-weight: 600; transform: rotate(-2deg); box-shadow: var(--sh-tile); }
    .pill.diff-Easy { background: var(--mint); }
    .pill.diff-Hard { background: var(--coral); }
    .pill.tricky { background: var(--gold); font-weight: 600; }
    .pill.variant { background: var(--lilac); cursor: pointer; box-shadow: var(--sh-tile); }
    .pill.variant:active { transform: translateY(2px); box-shadow: 0 0 0 var(--ink); }

    .star-btn {
      width: 34px; height: 34px; border-radius: 50%; border: 2px solid var(--ink);
      background: var(--paper); cursor: pointer; font-size: 16px; box-shadow: var(--sh-tile);
      display: inline-flex; align-items: center; justify-content: center;
    }
    .star-btn.on { background: var(--gold); }
    .star-btn:active { transform: translateY(2px); box-shadow: 0 0 0 var(--ink); }

    .q-sub { font-size: 12.5px; color: var(--muted); margin-bottom: 10px; }
    .tricky-note {
      background: #FFF3D8; border: 2px dashed var(--ink); border-radius: 14px;
      padding: 7px 12px; font-size: 13px; margin-bottom: 12px;
    }

    /* R&W Subcards & Tables */
    .rw-box {
      background: var(--cream); border: 2px solid var(--ink); border-radius: 16px;
      padding: 12px 14px; margin-bottom: 14px; font-size: 15px; line-height: 1.62;
    }
    .rw-paired { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
    @media (max-width: 650px) { .rw-paired { grid-template-columns: 1fr; } }
    .rw-tag {
      display: inline-block; font-size: 11px; font-weight: 600; text-transform: uppercase;
      background: var(--paper); border: 2px solid var(--ink); border-radius: 999px; padding: 1px 8px; margin-bottom: 5px;
    }
    .rw-poetry { white-space: pre-line; font-style: italic; }
    .rw-notes ul { margin: 6px 0 0; padding-left: 18px; }
    .rw-box u, .q-prompt u { text-decoration-thickness: 2px; text-underline-offset: 3px; }
    .blank-slot { display: inline-block; min-width: 60px; border-bottom: 2px solid var(--ink); text-align: center; font-weight: 600; }

    .q-prompt { font-size: 16.5px; line-height: 1.6; margin-bottom: 14px; }

    .q-card table, .cram-card table {
      width: 100%; border-collapse: collapse; margin: 12px 0;
      background: var(--paper); border: 2px solid var(--ink); font-size: 14px;
    }
    .q-card th, .q-card td, .cram-card th, .cram-card td { border: 1.5px solid var(--ink); padding: 7px 10px; text-align: center; }
    .q-card th, .cram-card th { background: var(--cream); font-weight: 600; }

    /* Diagrams (Natural White Paper) */
    .diagram-wrap { margin: 12px 0; text-align: center; }
    .diagram-box {
      display: inline-block; position: relative; max-width: 100%; background: #FFFFFF;
      border: 2px solid var(--ink); border-radius: 16px; padding: 8px;
      box-shadow: var(--sh-tile); cursor: zoom-in;
    }
    .diagram-box img { display: block; max-width: 100%; max-height: 250px; margin: 0 auto; }
    .zoom-chip {
      position: absolute; bottom: 8px; right: 8px; background: var(--paper);
      border: 2px solid var(--ink); border-radius: 999px; font-size: 11px; font-weight: 600; padding: 2px 8px; pointer-events: none;
    }

    /* Options */
    .opts-stack { display: grid; gap: 10px; }
    .opts-2col { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    @media (max-width: 600px) { .opts-2col { grid-template-columns: 1fr; } }

    .opt-row {
      width: 100%; min-height: 50px; padding: 10px 14px; border-radius: 16px;
      border: 2px solid var(--ink); background: var(--paper); box-shadow: var(--sh-tile);
      display: flex; align-items: center; gap: 11px; text-align: left; cursor: pointer;
      transition: transform 140ms var(--ease), box-shadow 140ms var(--ease), background-color 140ms var(--ease);
    }
    .opt-row:hover { background: var(--cream); }
    .opt-row:active { transform: translateY(2px) scaleY(0.98); box-shadow: 0 0 0 var(--ink); }
    .opt-circle {
      width: 30px; height: 30px; border-radius: 50%; border: 2px solid var(--ink);
      background: var(--cream); font-weight: 600; font-size: 13px; flex-shrink: 0;
      display: inline-flex; align-items: center; justify-content: center;
    }
    .opt-body { flex: 1; display: flex; flex-direction: column; gap: 6px; }
    .opt-img-box {
      position: relative; display: inline-block; max-width: 185px; background: #FFF;
      border: 2px solid var(--ink); border-radius: 10px; padding: 4px;
    }
    .opt-img-box img { display: block; width: 100%; height: auto; }
    .opt-zoom {
      position: absolute; top: 4px; right: 4px; background: var(--paper);
      border: 1.5px solid var(--ink); border-radius: 999px; font-size: 11px; padding: 1px 6px; cursor: zoom-in;
    }
    .opt-mark { font-weight: 600; font-size: 16px; }

    .opt-row.is-correct { background: var(--mint); animation: liftOk 240ms var(--ease); }
    .opt-row.is-wrong { background: var(--coral); animation: shakeBad 280ms var(--ease); }
    .opt-row.is-correct .opt-circle, .opt-row.is-wrong .opt-circle { background: var(--paper); }

    @keyframes liftOk { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
    @keyframes shakeBad {
      0%,100% { transform: translateX(0); }
      25% { transform: translateX(-5px) scaleY(0.98); }
      60% { transform: translateX(5px) scaleY(0.98); }
    }

    /* SPR Sticker Keypad */
    .spr-box { background: var(--cream); border: 2px solid var(--ink); border-radius: 18px; padding: 14px; }
    .spr-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .spr-input {
      flex: 1; min-width: 150px; max-width: 230px; background: var(--paper);
      border: 2px solid var(--ink); border-radius: 12px; padding: 8px 12px;
      font-size: 18px; font-family: ui-monospace, monospace; outline: none;
    }
    .spr-input.ok { background: var(--mint); }
    .spr-input.bad { background: var(--coral); }
    .spr-pad { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; margin-top: 10px; max-width: 330px; }
    .spr-pad button { min-height: 40px; border-radius: 12px; border: 2px solid var(--ink); background: var(--paper); font-weight: 600; cursor: pointer; box-shadow: var(--sh-tile); }
    .spr-pad button:active { transform: translateY(2px); box-shadow: 0 0 0 var(--ink); }
    .spr-hint { font-size: 12px; color: var(--muted); margin-top: 8px; }

    .feedback {
      margin-top: 14px; padding: 10px 13px; border-radius: 14px; border: 2px solid var(--ink);
      font-size: 14px; font-weight: 500; display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    }
    .feedback.ok { background: var(--mint); }
    .feedback.retry { background: var(--gold); }
    .feedback.err { background: var(--coral); }
    .feedback.info { background: var(--cream); }

    /* Floating Bottom Capsule */
    .bottom-wrap {
      position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
      z-index: 35; width: calc(100% - 24px); max-width: 560px; display: flex; justify-content: center;
    }
    .bottom-capsule {
      width: 100%; min-height: 54px; background: var(--paper); border: 2px solid var(--ink);
      border-radius: 26px; box-shadow: var(--sh-bar); padding: 6px 8px;
      display: flex; align-items: center; gap: 8px;
    }
    .bottom-capsule .btn { flex: 1; min-height: 42px; border-radius: 18px; }

    /* Q&A List View */
    .list-head {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 12px;
    }
    .cram-card {
      background: var(--paper); border: 2px solid var(--ink); border-radius: 20px;
      box-shadow: var(--sh-card); padding: 16px 18px; margin-bottom: 12px;
    }
    .cram-drawer {
      margin-top: 10px; padding: 9px 13px; border-radius: 14px; border: 2px solid var(--ink);
      background: #FDEAC3; font-size: 14px; cursor: pointer;
    }
    .cram-drawer.closed { background: var(--cream); color: var(--muted); }

    /* Modals */
    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(42, 29, 22, 0.45);
      z-index: 70; display: none; align-items: center; justify-content: center; padding: 14px;
    }
    .modal-backdrop.open { display: flex; animation: fadeBg 160ms var(--ease); }
    @keyframes fadeBg { from { opacity: 0; } to { opacity: 1; } }

    .modal-card {
      background: var(--paper); border: 2px solid var(--ink); border-radius: 24px;
      box-shadow: var(--sh-card); width: 100%; max-width: 720px; max-height: 88vh;
      overflow-y: auto; padding: 18px 20px; animation: modalSettle 200ms var(--ease);
    }
    @keyframes modalSettle { from { opacity: 0; transform: translateY(10px) scale(0.98); } to { opacity: 1; transform: translateY(0) scale(1); } }

    .modal-head {
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      padding-bottom: 10px; margin-bottom: 12px; border-bottom: 2px dashed var(--dashed);
    }
    .modal-head h2 { margin: 0; font-size: 18px; font-weight: 600; }

    .dashed-row {
      padding: 10px 0; border-bottom: 2px dashed var(--dashed);
      display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    }
    .dashed-row:last-child { border-bottom: none; }
    .row-label { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); min-width: 88px; }

    /* Segmented Pill Bars & Chips */
    .seg-bar {
      display: inline-flex; flex-wrap: wrap; background: var(--cream);
      border: 2px solid var(--ink); border-radius: 999px; padding: 3px; gap: 2px;
    }
    .seg-bar button {
      border: 2px solid transparent; background: transparent; border-radius: 999px;
      padding: 4px 11px; font-size: 13px; font-weight: 500; cursor: pointer;
    }
    .seg-bar button.active { background: var(--paper); border-color: var(--ink); font-weight: 600; }

    .chip {
      border: 2px solid var(--ink); border-radius: 999px; padding: 4px 11px;
      font-size: 13px; font-weight: 500; cursor: pointer; background: var(--gold);
      box-shadow: var(--sh-tile);
    }
    .chip:active { transform: translateY(2px); box-shadow: 0 0 0 var(--ink); }
    .chip.off { background: var(--paper); color: var(--muted); text-decoration: line-through; box-shadow: none; }

    /* Picker Grid Tiles (44px tall) */
    .picker-group { margin-top: 12px; }
    .picker-group-title { font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 6px; }
    .picker-grid { display: flex; flex-wrap: wrap; gap: 8px; }
    .picker-tile {
      min-width: 48px; height: 44px; padding: 0 10px; border-radius: 13px;
      border: 2px solid var(--ink); background: var(--paper); font-weight: 600;
      cursor: pointer; box-shadow: var(--sh-tile); position: relative;
      display: inline-flex; align-items: center; justify-content: center; gap: 4px;
    }
    .picker-tile:active { transform: translateY(2px); box-shadow: 0 0 0 var(--ink); }
    .picker-tile.st-correct { background: var(--mint); }
    .picker-tile.st-fixed { background: var(--gold); }
    .picker-tile.st-wrong { background: var(--coral); }
    .picker-tile.current { outline: 3px solid var(--ink); outline-offset: 1px; }

    .legend { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 14px; padding-top: 10px; border-top: 2px dashed var(--dashed); font-size: 12.5px; color: var(--muted); }
    .leg-dot { width: 12px; height: 12px; border-radius: 4px; border: 2px solid var(--ink); display: inline-block; vertical-align: middle; margin-right: 4px; }

    .search-input {
      flex: 1; min-width: 170px; border: 2px solid var(--ink); border-radius: 14px;
      background: var(--cream); padding: 7px 12px; outline: none;
    }
    .search-input:focus { background: var(--paper); }

    .lightbox-img { display: block; max-width: 100%; max-height: 72vh; margin: 0 auto; background: #FFF; border: 2px solid var(--ink); border-radius: 16px; padding: 8px; }
    textarea.sync-box { width: 100%; min-height: 82px; border: 2px solid var(--ink); border-radius: 14px; background: var(--cream); padding: 9px; font-family: ui-monospace, monospace; font-size: 12px; margin: 6px 0; }
    .empty-card { text-align: center; padding: 36px 20px; background: var(--paper); border: 2px dashed var(--ink); border-radius: 22px; color: var(--muted); }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation: none !important; transition: none !important; }
    }
  </style>
</head>
<body class="bg-dots">
  <div class="desk-shell">
    <header class="top-capsules">
      <div class="capsule" id="topLeftCapsule"></div>
      <div class="capsule" id="topRightCapsule"></div>
    </header>
    <nav class="strip-wrap" id="compactStrip"></nav>
    <main class="workspace" id="workspaceCenter"></main>
  </div>
  <footer class="bottom-wrap" id="bottomWrap"></footer>

  <div class="modal-backdrop" id="pickerModal"></div>
  <div class="modal-backdrop" id="menuModal"></div>
  <div class="modal-backdrop" id="zoomModal"></div>
  <div class="modal-backdrop" id="variantModal"></div>
  <div class="modal-backdrop" id="mockModal"></div>
  <div class="modal-backdrop" id="syncModal"></div>

<script>
(() => {
  "use strict";

  // =========================================================================
  // LAYER 1: DOMAIN (Pure data, filtering, grouping, SPR rules — ZERO DOM)
  // =========================================================================
  const svgCrop = (inner, w = 320, h = 195) =>
    "data:image/svg+xml;charset=utf-8," + encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><rect width="100%" height="100%" fill="#ffffff"/>${inner}</svg>`
    );

  const DIAG_PARABOLA = svgCrop(`
    <g stroke="#e5e7eb" stroke-width="1">
      <line x1="40" y1="15" x2="40" y2="180"/><line x1="80" y1="15" x2="80" y2="180"/>
      <line x1="120" y1="15" x2="120" y2="180"/><line x1="160" y1="15" x2="160" y2="180"/>
      <line x1="200" y1="15" x2="200" y2="180"/><line x1="240" y1="15" x2="240" y2="180"/>
      <line x1="20" y1="45" x2="290" y2="45"/><line x1="20" y1="85" x2="290" y2="85"/>
      <line x1="20" y1="125" x2="290" y2="125"/><line x1="20" y1="165" x2="290" y2="165"/>
    </g>
    <line x1="120" y1="10" x2="120" y2="185" stroke="#111" stroke-width="2"/>
    <line x1="15" y1="125" x2="295" y2="125" stroke="#111" stroke-width="2"/>
    <path d="M 95 22 Q 160 220 225 22" fill="none" stroke="#1d4ed8" stroke-width="2.8"/>
    <circle cx="160" cy="121" r="4" fill="#dc2626"/>
    <text x="166" y="118" font-family="Arial" font-size="12" font-weight="bold" fill="#111">Vertex (2, -4)</text>
  `);

  const DIAG_TRIANGLE = svgCrop(`
    <polygon points="45,165 255,165 185,38" fill="none" stroke="#111" stroke-width="2.5"/>
    <line x1="115" y1="101" x2="220" y2="101" stroke="#2563eb" stroke-width="2.2" stroke-dasharray="5,4"/>
    <text x="135" y="182" font-family="Arial" font-size="13" fill="#111">AC = 18</text>
    <text x="148" y="95" font-family="Arial" font-size="13" fill="#2563eb">DE = 6</text>
    <text x="30" y="172" font-family="Arial" font-size="13" font-weight="bold">A</text>
    <text x="260" y="172" font-family="Arial" font-size="13" font-weight="bold">C</text>
    <text x="183" y="30" font-family="Arial" font-size="13" font-weight="bold">B</text>
    <text x="98" y="98" font-family="Arial" font-size="12">D</text>
    <text x="225" y="98" font-family="Arial" font-size="12">E</text>
  `);

  const miniLine = (m, b, lbl) => {
    const yAt = x => 55 - ((x - 85) / 20) * m * 18 - b * 12;
    return svgCrop(`
      <line x1="85" y1="8" x2="85" y2="105" stroke="#374151" stroke-width="1.5"/>
      <line x1="10" y1="55" x2="160" y2="55" stroke="#374151" stroke-width="1.5"/>
      <line x1="15" y1="${yAt(15)}" x2="155" y2="${yAt(155)}" stroke="#2563eb" stroke-width="2.6"/>
      <text x="10" y="17" font-family="Arial" font-size="11" fill="#4b5563">${lbl}</text>
    `, 170, 112);
  };

  const QUESTIONS = [
    {
      id: "q_8f3a19c2", section: "Math", module: "M2", domain: "Algebra",
      skill: "Systems (no solution)", difficulty: "Hard", type: "MCQ",
      isTricky: true, trickyReason: "Catchy Math Trap", overlapCount: 4,
      sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
      variantGroupId: "vg_nosol", passage: null,
      prompt: "In the system below, $k=6$ and $p$ is a constant. If the system has <strong>no solution</strong>, which must be true of $p$?<br/><br/>$$\\frac{3}{4}x - \\frac{1}{2}y = 12$$<br/>$$kx - 4y = p$$",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "Any real number except $96$", image: null },
        { id: "o2", text: "$96$ only", image: null },
        { id: "o3", text: "Any real number except $12$", image: null },
        { id: "o4", text: "$0$", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_91b2e4d0", section: "Math", module: "M2", domain: "Algebra",
      skill: "Systems (infinite solutions)", difficulty: "Hard", type: "MCQ",
      isTricky: true, trickyReason: "Twin Variant", overlapCount: 2,
      sources: ["Dec_Pred_B.pdf", "Global_Bank_D.pdf"],
      variantGroupId: "vg_nosol", passage: null,
      prompt: "In the system below, $a$ and $b$ are constants. If the system has <strong>infinitely many solutions</strong>, what is $a + b$?<br/><br/>$$2x - 5y = 7$$<br/>$$ax - 15y = b$$",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "$27$", image: null },
        { id: "o2", text: "$21$", image: null },
        { id: "o3", text: "$6$", image: null },
        { id: "o4", text: "$15$", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_3c7d91a4", section: "Math", module: "M1", domain: "Advanced Math",
      skill: "Quadratic vertex form", difficulty: "Medium", type: "MCQ",
      isTricky: false, trickyReason: null, overlapCount: 3,
      sources: ["Dec_Pred_A.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
      variantGroupId: null, passage: null,
      prompt: "The graph of $y = 2(x - h)^2 + k$ is shown. What is the value of $y$ when $x = 5$?",
      images: [{ src: DIAG_PARABOLA }], shuffleOptions: true,
      options: [
        { id: "o1", text: "$14$", image: null },
        { id: "o2", text: "$18$", image: null },
        { id: "o3", text: "$10$", image: null },
        { id: "o4", text: "$22$", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_5e2a88c1", section: "Math", module: "M2", domain: "Geometry & Trig",
      skill: "Similar triangles & area ratio", difficulty: "Hard", type: "SPR",
      isTricky: true, trickyReason: "New SAT Pattern", overlapCount: 3,
      sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf"],
      variantGroupId: null, passage: null,
      prompt: "In $\\triangle ABC$, $\\overline{DE} \\parallel \\overline{AC}$. If $AC=18$, $DE=6$, and $\\text{Area}(\\triangle ABC)=6$, what is $\\text{Area}(\\triangle DBE)$?",
      images: [{ src: DIAG_TRIANGLE }], shuffleOptions: false, options: null, correctOptionId: null,
      sprAccepted: { display: "2/3 (or .6666, .6667, 0.666, 0.667)", values: [2 / 3], rational: [2, 3] }
    },
    {
      id: "q_7a1c02f9", section: "Math", module: "M1", domain: "Algebra",
      skill: "Absolute value equations", difficulty: "Easy", type: "SPR",
      isTricky: false, trickyReason: null, overlapCount: 2,
      sources: ["Dec_Pred_A.pdf", "Global_Bank_D.pdf"],
      variantGroupId: null, passage: null,
      prompt: "If $|x - 3| = 5$, what is one possible value of $x$?",
      images: [], shuffleOptions: false, options: null, correctOptionId: null,
      sprAccepted: { display: "8 or -2", values: [8, -2], rational: null }
    },
    {
      id: "q_4d90b3e7", section: "Math", module: "M2", domain: "Problem-Solving & Data",
      skill: "Frequency tables & median", difficulty: "Medium", type: "MCQ",
      isTricky: true, trickyReason: "Table Outlier Trap", overlapCount: 2,
      sources: ["Dec_Pred_B.pdf", "Nov_Leak_C.pdf"],
      variantGroupId: null, passage: null,
      prompt: "The table summarizes $25$ student scores. If one score of $100$ is removed, how do the median and mean change?<table><thead><tr><th>Score</th><th>70</th><th>80</th><th>90</th><th>100</th></tr></thead><tbody><tr><td>Count</td><td>4</td><td>9</td><td>8</td><td>4</td></tr></tbody></table>",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "The median stays $80$, while the mean decreases.", image: null },
        { id: "o2", text: "Both the median and mean decrease.", image: null },
        { id: "o3", text: "The median rises to $85$, while the mean decreases.", image: null },
        { id: "o4", text: "The median stays $80$, while the mean increases.", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_6b41a91e", section: "Math", module: "M1", domain: "Algebra",
      skill: "Linear graphs", difficulty: "Medium", type: "MCQ",
      isTricky: false, trickyReason: null, overlapCount: 2,
      sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf"],
      variantGroupId: null, passage: null,
      prompt: "Which graph shows the line $y = -2x + 1$ in the $xy$-plane?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "Slope $-2$, y-int $+1$", image: miniLine(-2, 1, "m=-2, b=1") },
        { id: "o2", text: "Slope $+2$, y-int $+1$", image: miniLine(2, 1, "m=2, b=1") },
        { id: "o3", text: "Slope $-2$, y-int $-1$", image: miniLine(-2, -1, "m=-2, b=-1") },
        { id: "o4", text: "Slope $+1$, y-int $-2$", image: miniLine(1, -2, "m=1, b=-2") }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_c88e12a0", section: "Math", module: "M2", domain: "Advanced Math",
      skill: "Quadratic vertex & zeros", difficulty: "Hard", type: "MCQ",
      isTricky: true, trickyReason: "Unusual Math Check", overlapCount: 3,
      sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf"],
      variantGroupId: null, passage: null,
      prompt: "For $f(x) = x^2 - 6x + 11$, which statement(s) must hold for all real $x$?<br/><strong>I.</strong> $f(x) \\ge 2$<br/><strong>II.</strong> $f(x)$ has two real zeros",
      images: [], shuffleOptions: false,
      options: [
        { id: "o1", text: "I only", image: null },
        { id: "o2", text: "II only", image: null },
        { id: "o3", text: "Both I and II", image: null },
        { id: "o4", text: "Neither I nor II", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_1f92c7b3", section: "RW", module: "M2", domain: "Craft & Structure",
      skill: "Cross-Text Connections", difficulty: "Hard", type: "MCQ",
      isTricky: true, trickyReason: "Cross-Text Twist", overlapCount: 4,
      sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
      variantGroupId: null,
      passage: {
        format: "paired",
        text1: "Urban planner Elena Vance argues that expanding pedestrian-only zones immediately boosts retail revenue by raising foot traffic past storefronts.",
        text2: "Economist Tariq Malik studied 14 cities after car-free conversions and found foot traffic rose 28%, yet sales fell 6% in year one whenever transit stops were over half a mile away."
      },
      prompt: "Based on the texts, how would Malik (Text 2) most likely respond to Vance (Text 1)?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "Higher foot traffic does not guarantee immediate revenue gains when transit access is poor.", image: null },
        { id: "o2", text: "Pedestrian-only zones inevitably reduce total foot traffic.", image: null },
        { id: "o3", text: "Every city sees immediate retail growth after banning cars.", image: null },
        { id: "o4", text: "Vance overestimated how close downtown transit stops are.", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_2a64d5e8", section: "RW", module: "M1", domain: "Standard English Conventions",
      skill: "Clause boundaries", difficulty: "Medium", type: "MCQ",
      isTricky: false, trickyReason: null, overlapCount: 3,
      sources: ["Dec_Pred_A.pdf", "Nov_Leak_C.pdf", "Global_Bank_D.pdf"],
      variantGroupId: null,
      passage: {
        format: "standard",
        text: "Although deep-sea hydrothermal vents were discovered in <span class='blank-slot'>______</span> biologists still uncover dozens of uncatalogued microbe species nearby each year."
      },
      prompt: "Which choice completes the text so that it conforms to Standard English conventions?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "1977,", image: null },
        { id: "o2", text: "1977;", image: null },
        { id: "o3", text: "1977.", image: null },
        { id: "o4", text: "1977", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_3b81f0c5", section: "RW", module: "M2", domain: "Expression of Ideas",
      skill: "Rhetorical Synthesis", difficulty: "Medium", type: "MCQ",
      isTricky: false, trickyReason: null, overlapCount: 2,
      sources: ["Dec_Pred_B.pdf", "Global_Bank_D.pdf"],
      variantGroupId: null,
      passage: {
        format: "notes",
        text: "A student took notes on desert architecture:<ul><li>Windcatchers (<em>badgirs</em>) are rooftop towers used in Iran for over 3,000 years.</li><li>They funnel cooler high-altitude breezes indoors without electricity.</li><li>Modern engineers adapt their geometry for low-energy skyscrapers.</li></ul>"
      },
      prompt: "The student wants to emphasize how an ancient design influences modern building practices. Which choice uses the notes most effectively?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "Engineers today adapt the 3,000-year-old geometry of Iranian windcatchers to passively cool modern skyscrapers.", image: null },
        { id: "o2", text: "Windcatchers, also called badgirs, are traditional rooftop towers in desert regions.", image: null },
        { id: "o3", text: "Without using electricity, windcatchers pull high-altitude air into rooms.", image: null },
        { id: "o4", text: "Modern skyscrapers need cooling systems when temperatures climb in arid climates.", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_0e55a1d9", section: "RW", module: "M2", domain: "Information & Ideas",
      skill: "Poetry & symbolism", difficulty: "Hard", type: "MCQ",
      isTricky: true, trickyReason: "New Poetry Style", overlapCount: 2,
      sources: ["Dec_Pred_A.pdf", "Dec_Pred_B.pdf"],
      variantGroupId: null,
      passage: {
        format: "poetry",
        text: "The clock upon the station wall\nrefuses midnight's quiet call;\nits rusted hands, locked fast at three,\nkeep afternoon for you and me."
      },
      prompt: "In the poem, what does the <u>broken station clock</u> primarily symbolize?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "A preserved moment of shared memory untouched by passing time", image: null },
        { id: "o2", text: "Frustration over delayed train schedules", image: null },
        { id: "o3", text: "Forgotten promises as years go by", image: null },
        { id: "o4", text: "A warning to hurry before midnight", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_e112b4c7", section: "RW", module: "M1", domain: "Craft & Structure",
      skill: "Words in Context", difficulty: "Easy", type: "MCQ",
      isTricky: false, trickyReason: null, overlapCount: 1,
      sources: ["Nov_Leak_C.pdf"], variantGroupId: "vg_voc",
      passage: {
        format: "standard",
        text: "Though early critics dismissed her minimalist bowls as too <span class='blank-slot'>______</span>, curators later praised their unadorned lines for letting raw clay shine."
      },
      prompt: "Which choice completes the text with the most logical and precise word?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "austere", image: null },
        { id: "o2", text: "ornate", image: null },
        { id: "o3", text: "capricious", image: null },
        { id: "o4", text: "lucrative", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    },
    {
      id: "q_f901a3b8", section: "RW", module: "M1", domain: "Craft & Structure",
      skill: "Words in Context", difficulty: "Easy", type: "MCQ",
      isTricky: false, trickyReason: null, overlapCount: 2,
      sources: ["Dec_Pred_A.pdf", "Global_Bank_D.pdf"], variantGroupId: "vg_voc",
      passage: {
        format: "standard",
        text: "Stored in a damp cellar, the manuscript's once vivid ink had become so <span class='blank-slot'>______</span> that researchers needed ultraviolet lamps to read it."
      },
      prompt: "Which choice completes the text with the most logical and precise word?",
      images: [], shuffleOptions: true,
      options: [
        { id: "o1", text: "faint", image: null },
        { id: "o2", text: "legible", image: null },
        { id: "o3", text: "vibrant", image: null },
        { id: "o4", text: "unanimous", image: null }
      ],
      correctOptionId: "o1", sprAccepted: null
    }
  ];

  const ALL_SOURCES = Array.from(new Set(QUESTIONS.flatMap(q => q.sources))).sort();
  const ALL_THEMES = Array.from(new Set(QUESTIONS.map(q => q.domain))).sort();
  const CHUNK_SIZE = 8; // Preview chunk size (26 in full production)

  const Domain = {
    filterQuestions(questions, f, progressStates, starredMap) {
      const qStr = (f.search || "").trim().toLowerCase();
      const seenVariants = new Set();

      const out = questions.filter(q => {
        if (f.section !== "ALL" && q.section !== f.section) return false;
        if (f.trickyOnly && !q.isTricky) return false;
        if (f.difficulty !== "ALL" && q.difficulty !== f.difficulty) return false;
        if (!f.modules.has(q.module)) return false;
        if (f.excludedThemes.has(q.domain)) return false;
        if (!q.sources.some(s => f.sources.has(s))) return false;

        const st = progressStates[q.id];
        if (f.status === "Unseen" && st) return false;
        if (f.status === "Wrong" && st !== "wrong" && st !== "fixed") return false;
        if (f.status === "Starred" && !starredMap[q.id]) return false;

        if (qStr && !/^\d+$/.test(qStr)) {
          const hay = `${q.prompt} ${q.domain} ${q.skill} ${q.sources.join(" ")} ${q.trickyReason || ""} ${q.passage ? JSON.stringify(q.passage) : ""}`.toLowerCase();
          if (!hay.includes(qStr)) return false;
        }
        if (f.onePerVariant && q.variantGroupId) {
          if (seenVariants.has(q.variantGroupId)) return false;
          seenVariants.add(q.variantGroupId);
        }
        return true;
      });

      if (f.sort === "overlap") {
        out.sort((a, b) => b.overlapCount - a.overlapCount);
      } else if (f.sort === "shuffle") {
        for (let i = out.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [out[i], out[j]] = [out[j], out[i]];
        }
      }
      return out;
    },

    chunkIds(baseId, label, ids) {
      if (ids.length <= CHUNK_SIZE) return [{ id: `${baseId}_1`, label, ids }];
      const parts = Math.ceil(ids.length / CHUNK_SIZE);
      return Array.from({ length: parts }, (_, i) => ({
        id: `${baseId}_${i + 1}`,
        label: `${label} (${i + 1}/${parts})`,
        ids: ids.slice(i * CHUNK_SIZE, (i + 1) * CHUNK_SIZE)
      }));
    },

    buildTabs(filtered, groupMode, activeSources, mockDeck, trickyOnly) {
      if (mockDeck && groupMode === "mock") {
        return Domain.chunkIds("mock", mockDeck.title, mockDeck.ids);
      }
      if (groupMode === "allMixed") {
        const ids = filtered.map(q => q.id);
        return Domain.chunkIds("mixed", trickyOnly ? "Tricky & New Mixed" : "All Mixed", ids);
      }
      if (groupMode === "byTopic") {
        const map = new Map();
        filtered.forEach(q => {
          if (!map.has(q.domain)) map.set(q.domain, []);
          map.get(q.domain).push(q.id);
        });
        const tabs = [];
        for (const [dom, ids] of map.entries()) tabs.push(...Domain.chunkIds("top_" + dom, dom, ids));
        return tabs;
      }
      if (groupMode === "byFile") {
        const tabs = [];
        ALL_SOURCES.forEach(src => {
          if (!activeSources.has(src)) return;
          const ids = filtered.filter(q => q.sources.includes(src)).map(q => q.id);
          if (ids.length) tabs.push(...Domain.chunkIds("file_" + src, src.replace(".pdf", ""), ids));
        });
        return tabs;
      }
      if (groupMode === "byOverlap") {
        const buckets = [
          ["4+", "4+ PDFs", n => n >= 4],
          ["3", "3 PDFs", n => n === 3],
          ["2", "2 PDFs", n => n === 2],
          ["1", "1 PDF", n => n === 1]
        ];
        const tabs = [];
        buckets.forEach(([k, lbl, fn]) => {
          const ids = filtered.filter(q => fn(q.overlapCount)).map(q => q.id);
          if (ids.length) tabs.push(...Domain.chunkIds("ov_" + k, lbl, ids));
        });
        return tabs;
      }
      return [];
    },

    pickMockIds(questions, targetSection, strategy, progressStates) {
      const pool = questions.filter(q => targetSection === "Both" ? true : q.section === targetSection);
      if (strategy === "hard") {
        pool.sort((a, b) => (b.difficulty === "Hard" ? 1 : 0) - (a.difficulty === "Hard" ? 1 : 0) || (b.isTricky ? 1 : 0) - (a.isTricky ? 1 : 0));
      } else if (strategy === "unseen") {
        const rank = id => !progressStates[id] ? 0 : (progressStates[id] === "wrong" ? 1 : 2);
        pool.sort((a, b) => rank(a.id) - rank(b.id));
      } else {
        for (let i = pool.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [pool[i], pool[j]] = [pool[j], pool[i]];
        }
      }
      const limit = targetSection === "RW" ? 27 : (targetSection === "Math" ? 22 : 49);
      return pool.slice(0, limit).map(q => q.id);
    },

    shuffleOptions(options, allowShuffle) {
      if (!options) return [];
      const copy = options.slice();
      if (allowShuffle !== false) {
        for (let i = copy.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [copy[i], copy[j]] = [copy[j], copy[i]];
        }
      }
      return copy;
    },

    validateSPR(raw, spr) {
      const s = String(raw || "").trim();
      if (!s) return { ok: false, syntax: true, msg: "Enter an answer first." };
      if (/[$,%\s]/.test(s)) return { ok: false, syntax: true, msg: "No $, %, commas, spaces, or mixed numbers (use 7/2 instead of 3 1/2)." };
      const isNeg = s.startsWith("-");
      const maxLen = isNeg ? 6 : 5;
      if (s.length > maxLen) return { ok: false, syntax: true, msg: `Max ${maxLen} characters (${isNeg ? "including -" : "positive"}).` };

      let val = NaN;
      if (/^-?\d+\/\d+$/.test(s)) {
        const [n, d] = s.split("/").map(Number);
        if (d === 0) return { ok: false, syntax: true, msg: "Denominator cannot be 0." };
        val = n / d;
      } else if (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s)) {
        val = Number(s);
      } else {
        return { ok: false, syntax: true, msg: "Use only digits, '.', '/', and leading '-'." };
      }

      for (const target of spr.values) {
        if (Math.abs(val - target) < 1e-9) return { ok: true, syntax: false, msg: `Correct! (${spr.display})` };
      }
      if (spr.rational && s.includes(".")) {
        const target = spr.rational[0] / spr.rational[1];
        const dec = s.split(".")[1];
        const req = /^-?0\./.test(s) ? 3 : 4;
        if (dec.length < req) return { ok: false, syntax: true, msg: "Non-terminating decimal must fill all spaces (e.g. .6666, .6667, or 0.666)." };
        const f = Math.pow(10, dec.length);
        const trunc = (target >= 0 ? Math.floor(target * f) : Math.ceil(target * f)) / f;
        const round = Math.round(target * f) / f;
        if (Math.abs(val - trunc) < 1e-9 || Math.abs(val - round) < 1e-9) {
          return { ok: true, syntax: false, msg: "Correct! (SAT decimal precision accepted)" };
        }
      }
      return { ok: false, syntax: false, msg: `Incorrect. Expected: ${spr.display}` };
    }
  };

  // =========================================================================
  // LAYER 2: CORE INFRASTRUCTURE (Storage, Sync, DOM/KaTeX Helpers)
  // =========================================================================
  const PREFS_KEY = "sat_paper_prefs_v1";
  const PROG_KEY = "sat_paper_prog_v1";

  const Core = {
    loadPrefs() {
      const def = { autoNext: false, autoRequeue: true, onePerVariant: false, bgMode: "dots" };
      try { return { ...def, ...(JSON.parse(localStorage.getItem(PREFS_KEY)) || {}) }; } catch { return def; }
    },
    savePrefs(prefs) {
      try { localStorage.setItem(PREFS_KEY, JSON.stringify(prefs)); } catch {}
    },
    loadProgress() {
      const def = { states: {}, missedInRun: {}, starred: {} };
      try { return { ...def, ...(JSON.parse(localStorage.getItem(PROG_KEY)) || {}) }; } catch { return def; }
    },
    saveProgress(prog) {
      try { localStorage.setItem(PROG_KEY, JSON.stringify(prog)); } catch {}
    },
    encodeSync(prog) {
      return btoa(unescape(encodeURIComponent(JSON.stringify({ v: 1, ...prog, ts: Date.now() }))));
    },
    decodeSync(code) {
      const p = JSON.parse(decodeURIComponent(escape(atob(code.trim()))));
      if (!p || typeof p.states !== "object") throw new Error("Invalid code");
      return { states: p.states || {}, missedInRun: p.missedInRun || {}, starred: p.starred || {} };
    },
    esc(s) {
      return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
    },
    renderMath(el) {
      if (!el || typeof window.renderMathInElement !== "function") return;
      try {
        window.renderMathInElement(el, {
          delimiters: [{ left: "$$", right: "$$", display: true }, { left: "$", right: "$", display: false }],
          throwOnError: false
        });
      } catch {}
    }
  };

  // =========================================================================
  // LAYER 3: UI VIEW CONTROLLERS (Dependency-injected, data-* event delegation)
  // =========================================================================
  function createCapsulesView(refs, cb) {
    refs.left.addEventListener("click", (e) => {
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "prev") cb.onMove(-1);
      else if (act === "next") cb.onMove(1);
      else if (act === "picker") cb.onOpenPicker();
    });

    refs.right.addEventListener("click", (e) => {
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "tricky") cb.onToggleTricky();
      else if (act === "list") cb.onToggleList();
      else if (act === "mock") cb.onOpenMock();
      else if (act === "menu") cb.onOpenMenu();
    });

    refs.bottom.addEventListener("click", (e) => {
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "back") cb.onMove(-1);
      else if (act === "show") cb.onShowAnswer();
      else if (act === "next") cb.onMove(1);
    });

    return {
      render(vm) {
        refs.left.innerHTML = `
          <span class="brand-dot">SAT</span>
          <button class="nav-circle" data-act="prev" ${vm.canPrev ? "" : "disabled"} title="Previous question">←</button>
          <button class="status-pill" data-act="picker" title="Open Question & Filter Picker">
            <span class="status-sub">${Core.esc(vm.setLabel)}</span>
            <span class="status-main tabular">${Core.esc(vm.topicLabel)} · ${vm.posLabel} ▾</span>
          </button>
          <button class="nav-circle" data-act="next" ${vm.canNext ? "" : "disabled"} title="Next question">→</button>
        `;

        refs.right.innerHTML = `
          <button class="cap-btn ${vm.trickyOnly ? "active" : ""}" data-act="tricky" title="High-trap & unfamiliar SAT questions (especially Math)">⚡ Tricky &amp; New</button>
          <button class="cap-btn ${vm.listMode ? "active" : ""}" data-act="list" title="View all questions and answers on one scrollable page">📄 Q&amp;A List</button>
          <button class="cap-btn" data-act="mock" title="Create a balanced 27 R&amp;W / 22 Math practice set">🧪 Build Mock</button>
          <button class="cap-btn" data-act="menu" title="Settings, Repeat Errors, Reset & Sync">☰ Menu</button>
        `;

        refs.bottomWrap.style.display = vm.listMode || !vm.hasCard ? "none" : "flex";
        refs.bottom.innerHTML = `
          <button class="btn" data-act="back" ${vm.canPrev ? "" : "disabled"}>← Back <span class="keycap">←</span></button>
          <button class="btn" data-act="show">👁 Show <span class="keycap">S</span></button>
          <button class="btn primary" data-act="next" ${vm.canNext ? "" : "disabled"}>Next → <span class="keycap">→</span></button>
        `;
      }
    };
  }

  function createCompactStripView(el, cb) {
    el.addEventListener("click", (e) => {
      const qId = e.target.closest("[data-qid]")?.dataset.qid;
      if (qId) cb.onJump(qId);
    });
    return {
      render(items, currentId, progressStates) {
        if (!items.length) { el.innerHTML = ""; return; }
        el.innerHTML = `<div class="compact-strip">
          ${items.map((q, i) => {
            const st = progressStates[q.id] ? `st-${progressStates[q.id]}` : "";
            const cur = q.id === currentId ? "current" : "";
            const dot = q.isTricky ? "tricky-dot" : "";
            return `<button class="slot-sq tabular ${st} ${cur} ${dot}" data-qid="${q.id}" title="#${i + 1}: ${Core.esc(q.domain)}">${i + 1}</button>`;
          }).join("")}
        </div>`;
      }
    };
  }

  function renderPassageHTML(p) {
    if (!p) return "";
    if (p.format === "paired") {
      return `<div class="rw-paired">
        <div class="rw-box" style="margin:0"><span class="rw-tag">Text 1</span><div>${p.text1}</div></div>
        <div class="rw-box" style="margin:0"><span class="rw-tag">Text 2</span><div>${p.text2}</div></div>
      </div>`;
    }
    const cls = p.format === "poetry" ? "rw-poetry" : (p.format === "notes" ? "rw-notes" : "");
    return `<div class="rw-box ${cls}">${p.text}</div>`;
  }

  function createQuestionCardView(el, cb) {
    el.addEventListener("click", (e) => {
      const zoomSrc = e.target.closest("[data-zoom]")?.dataset.zoom;
      if (zoomSrc) { e.stopPropagation(); cb.onZoom(zoomSrc); return; }

      const optId = e.target.closest("[data-opt-id]")?.dataset.optId;
      if (optId) { cb.onSelectOption(optId); return; }

      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "star") cb.onToggleStar();
      else if (act === "variants") cb.onOpenVariants(e.target.closest("[data-vg]").dataset.vg);
      else if (act === "spr-submit") {
        const inp = el.querySelector("#sprField");
        cb.onSubmitSpr(inp ? inp.value : "");
      } else if (act === "spr-key") {
        const inp = el.querySelector("#sprField");
        const k = e.target.closest("[data-key]").dataset.key;
        if (!inp) return;
        if (k === "C") inp.value = "";
        else if (k === "⌫") inp.value = inp.value.slice(0, -1);
        else if (k === "-") inp.value = inp.value.startsWith("-") ? inp.value.slice(1) : "-" + inp.value;
        else inp.value += k;
        inp.focus();
      }
    });

    el.addEventListener("keydown", (e) => {
      if (e.target.id === "sprField" && e.key === "Enter") {
        e.preventDefault();
        cb.onSubmitSpr(e.target.value);
      }
    });

    return {
      render(q, vm) {
        if (!q) {
          el.innerHTML = `<div class="empty-card">No questions match these filters. Open the top-left pill to adjust themes or sources.</div>`;
          return;
        }
        const letters = ["A", "B", "C", "D"];
        const hasImgOpts = vm.options.some(o => o.image);

        let answerHtml = "";
        if (q.type === "MCQ") {
          answerHtml = `<div class="opts-stack ${hasImgOpts ? "opts-2col" : ""}">
            ${vm.options.map((opt, i) => {
              let cls = "", mark = "";
              if (vm.revealed) {
                if (opt.id === q.correctOptionId) { cls = "is-correct"; mark = "✓"; }
                else if (vm.feedback?.selectedId === opt.id) { cls = "is-wrong"; mark = "✕"; }
              }
              return `<button class="opt-row ${cls}" data-opt-id="${opt.id}">
                <span class="opt-circle">${letters[i]}</span>
                <span class="opt-body">
                  ${opt.text ? `<span>${opt.text}</span>` : ""}
                  ${opt.image ? `<span class="opt-img-box"><img src="${opt.image}" alt="Option ${letters[i]}"/><span class="opt-zoom" data-zoom="${opt.image}">🔍</span></span>` : ""}
                </span>
                <span class="keycap">${i + 1}</span>
                ${mark ? `<span class="opt-mark">${mark}</span>` : ""}
              </button>`;
            }).join("")}
          </div>`;
        } else {
          const inpCls = vm.feedback ? (vm.feedback.ok ? "ok" : (vm.feedback.type === "info" ? "" : "bad")) : "";
          answerHtml = `<div class="spr-box">
            <div class="spr-row">
              <input id="sprField" class="spr-input ${inpCls}" type="text" inputmode="decimal" placeholder="e.g. 3/4 or .75" value="${Core.esc(vm.feedback?.sprVal || "")}" />
              <button class="btn primary" data-act="spr-submit">Check Answer</button>
            </div>
            <div class="spr-pad">
              ${["7","8","9","/","⌫","4","5","6","-","C","1","2","3","0","."].map(k =>
                `<button type="button" data-act="spr-key" data-key="${k}">${k}</button>`
              ).join("")}
            </div>
            <div class="spr-hint">
              Max 5 chars positive / 6 negative. No mixed numbers, $, %, or commas.
              ${vm.revealed ? `<div style="margin-top:6px;"><strong>Accepted:</strong> ${Core.esc(q.sprAccepted.display)}</div>` : ""}
            </div>
          </div>`;
        }

        el.innerHTML = `<article class="q-card">
          <div class="q-head">
            <div class="badges">
              <span class="pill topic-tilt">${Core.esc(q.domain)}</span>
              <span class="pill">${q.section} · ${q.module}</span>
              <span class="pill diff-${q.difficulty}">${q.difficulty}</span>
              <span class="pill tabular">Overlap: ${q.overlapCount} PDF${q.overlapCount > 1 ? "s" : ""}</span>
              ${q.isTricky ? `<span class="pill tricky">⚡ ${Core.esc(q.trickyReason || "Tricky & New")}</span>` : ""}
              ${vm.variantCount > 1 ? `<button class="pill variant" data-act="variants" data-vg="${q.variantGroupId}">🔗 Twins (${vm.variantCount})</button>` : ""}
              ${q.type === "MCQ" && !q.shuffleOptions ? `<span class="pill">🔒 Fixed Order</span>` : ""}
            </div>
            <button class="star-btn ${vm.starred ? "on" : ""}" data-act="star" title="Star question">${vm.starred ? "★" : "☆"}</button>
          </div>
          <div class="q-sub">${Core.esc(q.skill)} · Sources: ${q.sources.map(Core.esc).join(", ")}</div>
          ${q.isTricky ? `<div class="tricky-note">⚡ <strong>Tricky &amp; New:</strong> High-trap or unfamiliar SAT style worth inspecting carefully.</div>` : ""}
          ${renderPassageHTML(q.passage)}
          <div class="q-prompt">${q.prompt}</div>
          ${(q.images || []).map(im => `<div class="diagram-wrap"><div class="diagram-box" data-zoom="${im.src}"><img src="${im.src}" alt="Diagram"/><span class="zoom-chip">🔍 Zoom</span></div></div>`).join("")}
          ${answerHtml}
          ${vm.feedback ? `<div class="feedback ${vm.feedback.type}"><span>${Core.esc(vm.feedback.msg)}</span><span class="tabular">${q.id}</span></div>` : ""}
        </article>`;

        Core.renderMath(el);
      }
    };
  }

  function createListView(el, cb) {
    el.addEventListener("click", (e) => {
      const zoomSrc = e.target.closest("[data-zoom]")?.dataset.zoom;
      if (zoomSrc) { cb.onZoom(zoomSrc); return; }
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "toggle-all") { cb.onToggleAllAnswers(); return; }
      const drawer = e.target.closest("[data-drawer]");
      if (drawer && drawer.classList.contains("closed")) {
        drawer.classList.remove("closed");
        drawer.innerHTML = `<strong>Answer:</strong> ${drawer.dataset.ans}`;
        Core.renderMath(drawer);
      }
    });

    return {
      render(questions, label, showAll) {
        if (!questions.length) { el.innerHTML = `<div class="empty-card">No questions in this set.</div>`; return; }
        el.innerHTML = `
          <div class="list-head">
            <strong>📄 Q&amp;A List: ${Core.esc(label)} (${questions.length})</strong>
            <button class="btn" data-act="toggle-all">${showAll ? "🙈 Hide Answers" : "👁 Show All Answers"}</button>
          </div>
          ${questions.map((q, i) => {
            const ans = q.type === "MCQ"
              ? (q.options.find(o => o.id === q.correctOptionId)?.text || "See highlighted graph")
              : q.sprAccepted.display;
            return `<div class="cram-card">
              <div class="badges" style="margin-bottom:8px;">
                <span class="pill tabular">#${i + 1}</span>
                <span class="pill">${q.section} · ${q.module}</span>
                <span class="pill diff-${q.difficulty}">${q.difficulty}</span>
                ${q.isTricky ? `<span class="pill tricky">⚡ Tricky &amp; New</span>` : ""}
              </div>
              ${renderPassageHTML(q.passage)}
              <div class="q-prompt" style="margin-bottom:8px;">${q.prompt}</div>
              ${(q.images || []).map(im => `<div class="diagram-wrap"><div class="diagram-box" data-zoom="${im.src}"><img src="${im.src}" alt="Diagram"/></div></div>`).join("")}
              <div class="cram-drawer ${showAll ? "" : "closed"}" data-drawer="1" data-ans="${Core.esc(ans)}">
                ${showAll ? `<strong>Answer:</strong> ${ans}` : "Tap to reveal answer"}
              </div>
            </div>`;
          }).join("")}
        `;
        Core.renderMath(el);
      }
    };
  }

  function createPickerModalView(el, cb) {
    el.addEventListener("click", (e) => {
      if (e.target === el) { cb.onClose(); return; }
      const btn = e.target.closest("[data-act]");
      if (!btn) return;
      const act = btn.dataset.act;
      if (act === "close") cb.onClose();
      else if (act === "random") cb.onRandom();
      else if (act === "sec") cb.onSetFilter("section", btn.dataset.val);
      else if (act === "diff") cb.onSetFilter("difficulty", btn.dataset.val);
      else if (act === "status") cb.onSetFilter("status", btn.dataset.val);
      else if (act === "grp") cb.onSetFilter("groupMode", btn.dataset.val);
      else if (act === "sort") cb.onSetFilter("sort", btn.dataset.val);
      else if (act === "variant1") cb.onToggleOnePerVariant();
      else if (act === "theme") cb.onToggleTheme(btn.dataset.val);
      else if (act === "themes-all") cb.onAllThemes(true);
      else if (act === "themes-none") cb.onAllThemes(false);
      else if (act === "src") cb.onToggleSource(btn.dataset.val);
      else if (act === "mod") cb.onToggleModule(btn.dataset.val);
      else if (act === "jump") cb.onJumpTo(btn.dataset.tabId, btn.dataset.qId);
    });

    el.addEventListener("input", (e) => {
      if (e.target.id === "pickerSearch") cb.onSearch(e.target.value);
    });
    el.addEventListener("keydown", (e) => {
      if (e.target.id === "pickerSearch" && e.key === "Enter" && /^\d+$/.test(e.target.value.trim())) {
        cb.onJumpNumber(Number(e.target.value.trim()));
      }
    });

    return {
      render(vm) {
        if (!vm.open) { el.classList.remove("open"); return; }
        el.classList.add("open");

        const seg = (act, cur, vals) => `<div class="seg-bar">
          ${vals.map(([v, l]) => `<button class="${cur === v ? "active" : ""}" data-act="${act}" data-val="${v}">${l}</button>`).join("")}
        </div>`;

        el.innerHTML = `<div class="modal-card">
          <div class="modal-head">
            <h2>Question &amp; Filter Picker</h2>
            <div style="display:flex; gap:8px;">
              <button class="btn" data-act="random">🎲 Random</button>
              <button class="btn" data-act="close">✕ Close</button>
            </div>
          </div>

          <div class="dashed-row">
            <input id="pickerSearch" class="search-input" type="text" placeholder="Search text/skill OR type # + Enter to jump..." value="${Core.esc(vm.filters.search)}" />
            <button class="btn ${vm.filters.onePerVariant ? "primary" : ""}" data-act="variant1">1 per Variant: ${vm.filters.onePerVariant ? "ON" : "OFF"}</button>
          </div>

          <div class="dashed-row">
            <span class="row-label">Section</span>
            ${seg("sec", vm.filters.section, [["ALL","All"],["RW","R&W"],["Math","Math"]])}
            <span class="row-label" style="min-width:66px; margin-left:8px;">Difficulty</span>
            ${seg("diff", vm.filters.difficulty, [["ALL","All"],["Easy","Easy"],["Medium","Med"],["Hard","Hard"]])}
          </div>

          <div class="dashed-row">
            <span class="row-label">Status</span>
            ${seg("status", vm.filters.status, [["Any","Any"],["Unseen","Unseen"],["Wrong","Wrong/Retry"],["Starred","★ Starred"]])}
            <span class="row-label" style="min-width:42px; margin-left:8px;">Sort</span>
            ${seg("sort", vm.filters.sort, [["default","Default"],["overlap","Most Predicted"],["shuffle","Shuffled"]])}
          </div>

          <div class="dashed-row">
            <span class="row-label">Grouping</span>
            ${seg("grp", vm.groupMode, [["byTopic","By Topic"],["byFile","By File"],["byOverlap","By Overlap"],["allMixed","All Mixed"]])}
          </div>

          <div class="dashed-row">
            <span class="row-label">Modules</span>
            ${["M1","M2"].map(m => `<button class="chip ${vm.filters.modules.has(m) ? "" : "off"}" data-act="mod" data-val="${m}">${m}</button>`).join("")}
            <span class="row-label" style="min-width:74px; margin-left:8px;">PDF Files</span>
            ${ALL_SOURCES.map(s => `<button class="chip ${vm.filters.sources.has(s) ? "" : "off"}" data-act="src" data-val="${s}">${s.replace(".pdf","")}</button>`).join("")}
          </div>

          <div class="dashed-row">
            <span class="row-label">Themes</span>
            <div style="display:flex; flex-wrap:wrap; gap:6px; flex:1;">
              ${ALL_THEMES.map(t => `<button class="chip ${vm.filters.excludedThemes.has(t) ? "off" : ""}" data-act="theme" data-val="${t}">${t}</button>`).join("")}
            </div>
            <button class="btn" style="min-height:32px; padding:3px 9px; font-size:12px;" data-act="themes-all">All</button>
            <button class="btn" style="min-height:32px; padding:3px 9px; font-size:12px;" data-act="themes-none">None</button>
          </div>

          <div>
            ${vm.tabs.length ? vm.tabs.map(t => `
              <div class="picker-group">
                <div class="picker-group-title">${Core.esc(t.label)} (${t.ids.length})</div>
                <div class="picker-grid">
                  ${t.ids.map((id, idx) => {
                    const q = vm.byId[id];
                    const st = vm.states[id] ? `st-${vm.states[id]}` : "";
                    const cur = id === vm.currentId ? "current" : "";
                    return `<button class="picker-tile tabular ${st} ${cur}" data-act="jump" data-tab-id="${t.id}" data-q-id="${id}">
                      ${idx + 1}${q?.isTricky ? "⚡" : ""}
                    </button>`;
                  }).join("")}
                </div>
              </div>
            `).join("") : `<div style="padding:16px 0; color:var(--muted);">No questions match these filters.</div>`}
          </div>

          <div class="legend">
            <span><i class="leg-dot" style="background:var(--mint)"></i>1st Try Correct</span>
            <span><i class="leg-dot" style="background:var(--gold)"></i>Fixed on Retry</span>
            <span><i class="leg-dot" style="background:var(--coral)"></i>Missed</span>
            <span><i class="leg-dot" style="background:var(--paper)"></i>Unseen</span>
            <span>⚡ Tricky &amp; New</span>
          </div>
        </div>`;
      }
    };
  }

  function createUtilityModalsView(els, cb) {
    Object.values(els).forEach(el => {
      el.addEventListener("click", (e) => {
        if (e.target === el) { cb.onCloseAll(); return; }
        const act = e.target.closest("[data-act]")?.dataset.act;
        if (!act) return;
        if (act === "close") cb.onCloseAll();
        else if (act === "bg") cb.onSetBg(e.target.closest("[data-val]").dataset.val);
        else if (act === "pref") cb.onTogglePref(e.target.closest("[data-key]").dataset.key);
        else if (act === "repeat-err") cb.onRepeatErrors();
        else if (act === "reset-set") cb.onResetSet();
        else if (act === "open-sync") cb.onOpenSync();
        else if (act === "build-mock") {
          const sec = els.mock.querySelector("#mockSec").value;
          const strat = els.mock.querySelector("#mockStrat").value;
          cb.onBuildMock(sec, strat);
        }
        else if (act === "jump-twin") cb.onJumpTwin(e.target.closest("[data-qid]").dataset.qid);
        else if (act === "copy-sync") cb.onCopySync(els.sync.querySelector("#syncOut").value);
        else if (act === "merge-sync") cb.onImportSync(els.sync.querySelector("#syncIn").value, true);
        else if (act === "replace-sync") cb.onImportSync(els.sync.querySelector("#syncIn").value, false);
        else if (act === "reset-all") cb.onResetAll();
      });
    });

    return {
      openZoom(src) {
        els.zoom.innerHTML = `<div class="modal-card" style="max-width:740px;">
          <div class="modal-head"><h2>Diagram Zoom</h2><button class="btn" data-act="close">✕ Close</button></div>
          <img class="lightbox-img" src="${src}" alt="Zoomed diagram" />
        </div>`;
        els.zoom.classList.add("open");
      },
      openMenu(prefs) {
        els.menu.innerHTML = `<div class="modal-card" style="max-width:520px;">
          <div class="modal-head"><h2>Menu &amp; Study Settings</h2><button class="btn" data-act="close">✕ Close</button></div>
          <div class="dashed-row">
            <span class="row-label">Paper Desk</span>
            <div class="seg-bar">
              ${[["dots","Dots"],["grid","Square Grid"],["blank","Blank"]].map(([v,l]) =>
                `<button class="${prefs.bgMode === v ? "active" : ""}" data-act="bg" data-val="${v}">${l}</button>`
              ).join("")}
            </div>
          </div>
          <div class="dashed-row" style="justify-content:space-between;">
            <span>Auto-Next when answered right</span>
            <button class="chip ${prefs.autoNext ? "" : "off"}" data-act="pref" data-key="autoNext">${prefs.autoNext ? "ON" : "OFF"}</button>
          </div>
          <div class="dashed-row" style="justify-content:space-between;">
            <span>Auto Re-Queue missed (+3 cards ahead)</span>
            <button class="chip ${prefs.autoRequeue ? "" : "off"}" data-act="pref" data-key="autoRequeue">${prefs.autoRequeue ? "ON" : "OFF"}</button>
          </div>
          <div class="dashed-row" style="justify-content:space-between;">
            <button class="btn" data-act="repeat-err">🔁 Repeat Errors Only</button>
            <button class="btn danger" data-act="reset-set">↺ Reset Current Set</button>
          </div>
          <div class="dashed-row" style="justify-content:space-between;">
            <span>PC ↔ Mobile Sync Code</span>
            <button class="btn primary" data-act="open-sync">🔄 Open Sync</button>
          </div>
        </div>`;
        els.menu.classList.add("open");
      },
      openMock() {
        els.mock.innerHTML = `<div class="modal-card" style="max-width:480px;">
          <div class="modal-head"><h2>🧪 Build Mock Module</h2><button class="btn" data-act="close">✕ Close</button></div>
          <p style="font-size:14px; color:var(--muted); margin-top:0;">Builds a balanced set from your enabled PDF sources and active themes (targets: 27 R&amp;W / 22 Math).</p>
          <div class="dashed-row"><span class="row-label">Section</span>
            <select id="mockSec" class="search-input"><option value="RW">R&amp;W Module (Target 27)</option><option value="Math">Math Module (Target 22)</option><option value="Both">Combined R&amp;W + Math</option></select>
          </div>
          <div class="dashed-row"><span class="row-label">Priority</span>
            <select id="mockStrat" class="search-input"><option value="balanced">Balanced Mix</option><option value="hard">Hard &amp; Tricky First</option><option value="unseen">Unseen &amp; Missed First</option></select>
          </div>
          <div style="display:flex; justify-content:flex-end; gap:8px; margin-top:12px;">
            <button class="btn" data-act="close">Cancel</button>
            <button class="btn primary" data-act="build-mock">Build Mock Set</button>
          </div>
        </div>`;
        els.mock.classList.add("open");
      },
      openVariants(twins, currentId) {
        els.variant.innerHTML = `<div class="modal-card" style="max-width:580px;">
          <div class="modal-head"><h2>🔗 Twin / Variant Questions</h2><button class="btn" data-act="close">✕ Close</button></div>
          ${twins.map((q, i) => `<div class="dashed-row" style="flex-direction:column; align-items:stretch;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong>Twin ${i + 1} · ${q.module} · ${q.difficulty}</strong>
              ${q.id === currentId ? `<span class="pill">Current</span>` : `<button class="btn" data-act="jump-twin" data-qid="${q.id}">Open Twin →</button>`}
            </div>
            <div style="font-size:14px;">${q.prompt}</div>
          </div>`).join("")}
        </div>`;
        Core.renderMath(els.variant);
        els.variant.classList.add("open");
      },
      openSync(code, msg = "") {
        els.sync.innerHTML = `<div class="modal-card" style="max-width:540px;">
          <div class="modal-head"><h2>🔄 1-Step Cross-Device Sync</h2><button class="btn" data-act="close">✕ Close</button></div>
          <div class="dashed-row" style="flex-direction:column; align-items:stretch;">
            <span class="row-label">Your Progress Code</span>
            <textarea id="syncOut" class="sync-box" readonly>${Core.esc(code)}</textarea>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
              <button class="btn primary" data-act="copy-sync">📋 Copy Code</button>
              <button class="btn danger" data-act="reset-all">⚠️ Reset All Progress</button>
            </div>
          </div>
          <div class="dashed-row" style="flex-direction:column; align-items:stretch;">
            <span class="row-label">Paste Code from Other Device</span>
            <textarea id="syncIn" class="sync-box" placeholder="Paste sync code here..."></textarea>
            <div style="display:flex; gap:8px; justify-content:flex-end;">
              <button class="btn" data-act="merge-sync">Merge Progress</button>
              <button class="btn primary" data-act="replace-sync">Overwrite Progress</button>
            </div>
            ${msg ? `<div style="font-size:13px; font-weight:600;">${Core.esc(msg)}</div>` : ""}
          </div>
        </div>`;
        els.sync.classList.add("open");
      },
      closeAll() {
        Object.values(els).forEach(el => el.classList.remove("open"));
      }
    };
  }

  // =========================================================================
  // LAYER 4: THIN APP COORDINATOR (Preferences + Progress + Ephemeral Session)
  // =========================================================================
  const prefs = Core.loadPrefs();
  const progress = Core.loadProgress();
  const byId = Object.fromEntries(QUESTIONS.map(q => [q.id, q]));

  const session = {
    filters: {
      section: "ALL", difficulty: "ALL", status: "Any", sort: "default", search: "",
      sources: new Set(ALL_SOURCES), modules: new Set(["M1", "M2"]), excludedThemes: new Set(),
      trickyOnly: false, onePerVariant: prefs.onePerVariant
    },
    groupMode: "byTopic",
    mockDeck: null,
    tabs: [],
    activeTabId: null,
    queue: [],
    queueIdx: 0,
    revealed: false,
    feedback: null,
    shuffleCache: {},
    listMode: false,
    listShowAll: false,
    pickerOpen: false,
    autoNextTimer: null
  };

  function applyBg() {
    document.body.className = `bg-${prefs.bgMode}`;
  }

  function clearTimer() {
    if (session.autoNextTimer) { clearTimeout(session.autoNextTimer); session.autoNextTimer = null; }
  }

  function rebuildTabs(keepTab = true) {
    const filtered = Domain.filterQuestions(QUESTIONS, session.filters, progress.states, progress.starred);
    session.tabs = Domain.buildTabs(filtered, session.groupMode, session.filters.sources, session.mockDeck, session.filters.trickyOnly);

    const match = keepTab && session.tabs.find(t => t.id === session.activeTabId);
    if (match) {
      session.activeTabId = match.id;
      if (!session.queue.length) session.queue = match.ids.slice();
    } else if (session.tabs.length) {
      openTab(session.tabs[0].id);
    } else {
      session.activeTabId = null;
      session.queue = [];
      session.queueIdx = 0;
    }
    render();
  }

  function openTab(tabId) {
    clearTimer();
    const tab = session.tabs.find(t => t.id === tabId);
    if (!tab) return;
    session.activeTabId = tab.id;
    session.queue = tab.ids.slice();
    session.queueIdx = 0;
    session.revealed = false;
    session.feedback = null;
  }

  function scoreAnswer(qId, ok) {
    if (ok) {
      const wasMissed = progress.states[qId] === "wrong" || progress.missedInRun[qId];
      progress.states[qId] = wasMissed ? "fixed" : "correct";
    } else {
      progress.missedInRun[qId] = true;
      progress.states[qId] = "wrong";
      if (prefs.autoRequeue && !session.queue.slice(session.queueIdx + 1).includes(qId)) {
        session.queue.splice(Math.min(session.queue.length, session.queueIdx + 4), 0, qId);
      }
    }
    Core.saveProgress(progress);
  }

  function getCardOptions(q) {
    if (!q || !q.options) return [];
    const key = `${q.id}_${session.queueIdx}`;
    if (!session.shuffleCache[key]) session.shuffleCache[key] = Domain.shuffleOptions(q.options, q.shuffleOptions);
    return session.shuffleCache[key];
  }

  // Instantiate Views
  const modalEls = {
    zoom: document.getElementById("zoomModal"),
    menu: document.getElementById("menuModal"),
    mock: document.getElementById("mockModal"),
    variant: document.getElementById("variantModal"),
    sync: document.getElementById("syncModal")
  };

  const modalsView = createUtilityModalsView(modalEls, {
    onCloseAll: () => modalsView.closeAll(),
    onSetBg: (bg) => { prefs.bgMode = bg; Core.savePrefs(prefs); applyBg(); modalsView.openMenu(prefs); },
    onTogglePref: (k) => { prefs[k] = !prefs[k]; Core.savePrefs(prefs); modalsView.openMenu(prefs); },
    onRepeatErrors: () => {
      const tab = session.tabs.find(t => t.id === session.activeTabId);
      if (!tab) return;
      const errs = tab.ids.filter(id => progress.states[id] === "wrong" || progress.states[id] === "fixed");
      modalsView.closeAll();
      if (!errs.length) {
        session.feedback = { type: "info", msg: "No wrong or retried questions in this set yet!" };
        render(); return;
      }
      session.queue = errs; session.queueIdx = 0; session.revealed = false; session.feedback = null;
      render();
    },
    onResetSet: () => {
      const tab = session.tabs.find(t => t.id === session.activeTabId);
      if (!tab) return;
      tab.ids.forEach(id => { delete progress.states[id]; delete progress.missedInRun[id]; });
      Core.saveProgress(progress);
      modalsView.closeAll();
      openTab(tab.id);
      render();
    },
    onOpenSync: () => modalsView.openSync(Core.encodeSync(progress)),
    onCopySync: async (val) => {
      try { await navigator.clipboard.writeText(val); } catch {}
      modalsView.openSync(val, "Copied sync code to clipboard!");
    },
    onImportSync: (raw, merge) => {
      try {
        const inc = Core.decodeSync(raw);
        if (merge) {
          progress.states = { ...progress.states, ...inc.states };
          progress.missedInRun = { ...progress.missedInRun, ...inc.missedInRun };
          progress.starred = { ...progress.starred, ...inc.starred };
        } else {
          progress.states = inc.states; progress.missedInRun = inc.missedInRun; progress.starred = inc.starred;
        }
        Core.saveProgress(progress);
        modalsView.openSync(Core.encodeSync(progress), merge ? "Merged progress!" : "Overwrote progress!");
        render();
      } catch {
        modalsView.openSync(Core.encodeSync(progress), "Invalid sync code — check paste.");
      }
    },
    onResetAll: () => {
      progress.states = {}; progress.missedInRun = {}; progress.starred = {};
      Core.saveProgress(progress);
      modalsView.closeAll();
      rebuildTabs(true);
    },
    onBuildMock: (sec, strat) => {
      const ids = Domain.pickMockIds(
        Domain.filterQuestions(QUESTIONS, session.filters, progress.states, progress.starred),
        sec, strat, progress.states
      );
      session.mockDeck = { title: `Mock ${sec} (${ids.length})`, ids };
      session.groupMode = "mock";
      modalsView.closeAll();
      rebuildTabs(false);
    },
    onJumpTwin: (qId) => {
      modalsView.closeAll();
      const tab = session.tabs.find(t => t.ids.includes(qId));
      if (tab) { openTab(tab.id); session.queueIdx = session.queue.indexOf(qId); render(); return; }
      session.groupMode = "allMixed"; rebuildTabs(false);
      const idx = session.queue.indexOf(qId);
      if (idx !== -1) { session.queueIdx = idx; render(); }
    }
  });

  const capsulesView = createCapsulesView({
    left: document.getElementById("topLeftCapsule"),
    right: document.getElementById("topRightCapsule"),
    bottomWrap: document.getElementById("bottomWrap"),
    bottom: document.getElementById("bottomWrap")
  }, {
    onMove: (delta) => {
      clearTimer();
      const next = session.queueIdx + delta;
      if (next < 0 || next >= session.queue.length) return;
      session.queueIdx = next; session.revealed = false; session.feedback = null;
      render();
    },
    onShowAnswer: () => {
      const q = byId[session.queue[session.queueIdx]];
      if (!q) return;
      session.revealed = true;
      session.feedback = {
        type: "info",
        msg: q.type === "MCQ" ? "Answer revealed (pick an option to score it)." : `Accepted: ${q.sprAccepted.display}`
      };
      render();
    },
    onOpenPicker: () => { session.pickerOpen = true; render(); },
    onToggleTricky: () => { session.filters.trickyOnly = !session.filters.trickyOnly; rebuildTabs(false); },
    onToggleList: () => { session.listMode = !session.listMode; render(); },
    onOpenMock: () => modalsView.openMock(),
    onOpenMenu: () => modalsView.openMenu(prefs)
  });

  const stripView = createCompactStripView(document.getElementById("compactStrip"), {
    onJump: (qId) => {
      clearTimer();
      const idx = session.queue.indexOf(qId);
      if (idx !== -1) { session.queueIdx = idx; session.revealed = false; session.feedback = null; render(); }
    }
  });

  const workspaceEl = document.getElementById("workspaceCenter");
  const cardView = createQuestionCardView(workspaceEl, {
    onZoom: (src) => modalsView.openZoom(src),
    onToggleStar: () => {
      const qId = session.queue[session.queueIdx];
      if (!qId) return;
      if (progress.starred[qId]) delete progress.starred[qId];
      else progress.starred[qId] = true;
      Core.saveProgress(progress);
      render();
    },
    onOpenVariants: (vgId) => {
      const qId = session.queue[session.queueIdx];
      modalsView.openVariants(QUESTIONS.filter(q => q.variantGroupId === vgId), qId);
    },
    onSelectOption: (optId) => {
      clearTimer();
      const q = byId[session.queue[session.queueIdx]];
      if (!q) return;
      const ok = optId === q.correctOptionId;
      scoreAnswer(q.id, ok);
      session.revealed = true;
      session.feedback = {
        selectedId: optId, ok,
        type: ok ? (progress.states[q.id] === "fixed" ? "retry" : "ok") : "err",
        msg: ok
          ? (progress.states[q.id] === "fixed" ? "Fixed on retry! Tile turned Butterscotch." : "Correct!")
          : (prefs.autoRequeue ? "Missed — re-queued +3 cards ahead." : "Incorrect.")
      };
      render();
      if (ok && prefs.autoNext && session.queueIdx < session.queue.length - 1) {
        session.autoNextTimer = setTimeout(() => {
          session.queueIdx++; session.revealed = false; session.feedback = null; render();
        }, 620);
      }
    },
    onSubmitSpr: (raw) => {
      clearTimer();
      const q = byId[session.queue[session.queueIdx]];
      if (!q) return;
      const res = Domain.validateSPR(raw, q.sprAccepted);
      if (!res.syntax) { scoreAnswer(q.id, res.ok); session.revealed = true; }
      session.feedback = {
        sprVal: raw, ok: res.ok,
        type: res.ok ? (progress.states[q.id] === "fixed" ? "retry" : "ok") : (res.syntax ? "info" : "err"),
        msg: !res.ok && !res.syntax && prefs.autoRequeue ? `${res.msg} Re-queued +3 cards ahead.` : res.msg
      };
      render();
      if (res.ok && prefs.autoNext && session.queueIdx < session.queue.length - 1) {
        session.autoNextTimer = setTimeout(() => {
          session.queueIdx++; session.revealed = false; session.feedback = null; render();
        }, 650);
      }
    }
  });

  const listView = createListView(workspaceEl, {
    onZoom: (src) => modalsView.openZoom(src),
    onToggleAllAnswers: () => { session.listShowAll = !session.listShowAll; render(); }
  });

  const pickerView = createPickerModalView(document.getElementById("pickerModal"), {
    onClose: () => { session.pickerOpen = false; render(); },
    onRandom: () => {
      if (!session.tabs.length) return;
      const t = session.tabs[Math.floor(Math.random() * session.tabs.length)];
      openTab(t.id);
      session.queueIdx = Math.floor(Math.random() * session.queue.length);
      session.pickerOpen = false;
      render();
    },
    onSetFilter: (k, v) => {
      if (k === "groupMode") { session.groupMode = v; session.mockDeck = null; }
      else session.filters[k] = v;
      rebuildTabs(false);
    },
    onToggleOnePerVariant: () => {
      session.filters.onePerVariant = !session.filters.onePerVariant;
      prefs.onePerVariant = session.filters.onePerVariant;
      Core.savePrefs(prefs);
      rebuildTabs(false);
    },
    onToggleTheme: (th) => {
      if (session.filters.excludedThemes.has(th)) session.filters.excludedThemes.delete(th);
      else session.filters.excludedThemes.add(th);
      rebuildTabs(false);
    },
    onAllThemes: (enableAll) => {
      session.filters.excludedThemes.clear();
      if (!enableAll) ALL_THEMES.forEach(t => session.filters.excludedThemes.add(t));
      rebuildTabs(false);
    },
    onToggleSource: (s) => {
      if (session.filters.sources.has(s)) { if (session.filters.sources.size > 1) session.filters.sources.delete(s); }
      else session.filters.sources.add(s);
      rebuildTabs(false);
    },
    onToggleModule: (m) => {
      if (session.filters.modules.has(m)) { if (session.filters.modules.size > 1) session.filters.modules.delete(m); }
      else session.filters.modules.add(m);
      rebuildTabs(false);
    },
    onSearch: (val) => { session.filters.search = val; rebuildTabs(true); },
    onJumpNumber: (num) => {
      const idx = Math.max(0, Math.min(session.queue.length - 1, num - 1));
      if (session.queue.length) { session.queueIdx = idx; session.pickerOpen = false; session.revealed = false; session.feedback = null; render(); }
    },
    onJumpTo: (tabId, qId) => {
      openTab(tabId);
      const idx = session.queue.indexOf(qId);
      if (idx !== -1) session.queueIdx = idx;
      session.pickerOpen = false;
      render();
    }
  });

  function render() {
    const tab = session.tabs.find(t => t.id === session.activeTabId);
    const curQ = byId[session.queue[session.queueIdx]];

    capsulesView.render({
      setLabel: tab ? tab.label : "No Active Set",
      topicLabel: curQ ? curQ.domain : "Empty",
      posLabel: session.queue.length ? `${session.queueIdx + 1}/${session.queue.length}` : "0/0",
      canPrev: session.queueIdx > 0,
      canNext: session.queueIdx < session.queue.length - 1,
      trickyOnly: session.filters.trickyOnly,
      listMode: session.listMode,
      hasCard: !!curQ
    });

    const stripItems = tab ? tab.ids.map(id => byId[id]).filter(Boolean) : [];
    stripView.render(stripItems, curQ?.id, progress.states);

    if (session.listMode) {
      listView.render(stripItems, tab ? tab.label : "Set", session.listShowAll);
    } else {
      const vCount = curQ?.variantGroupId ? QUESTIONS.filter(x => x.variantGroupId === curQ.variantGroupId).length : 0;
      cardView.render(curQ, {
        options: getCardOptions(curQ),
        revealed: session.revealed,
        feedback: session.feedback,
        starred: !!(curQ && progress.starred[curQ.id]),
        variantCount: vCount
      });
    }

    pickerView.render({
      open: session.pickerOpen,
      filters: session.filters,
      groupMode: session.groupMode,
      tabs: session.tabs,
      byId,
      states: progress.states,
      currentId: curQ?.id
    });
  }

  // Global Keyboard Shortcuts (guarded against inputs & open modals)
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      session.pickerOpen = false;
      modalsView.closeAll();
      render();
      return;
    }
    const activeTag = document.activeElement?.tagName;
    if (["INPUT", "TEXTAREA", "SELECT"].includes(activeTag)) return;
    if (session.pickerOpen || Object.values(modalEls).some(m => m.classList.contains("open"))) return;

    if (e.key === "ArrowLeft" && session.queueIdx > 0) {
      clearTimer(); session.queueIdx--; session.revealed = false; session.feedback = null; render();
    } else if ((e.key === "ArrowRight" || e.key === "Enter") && session.queueIdx < session.queue.length - 1) {
      clearTimer(); session.queueIdx++; session.revealed = false; session.feedback = null; render();
    } else if (e.key.toLowerCase() === "s") {
      const q = byId[session.queue[session.queueIdx]];
      if (q) { session.revealed = true; session.feedback = { type: "info", msg: q.type === "MCQ" ? "Answer revealed." : `Accepted: ${q.sprAccepted.display}` }; render(); }
    } else if (["1","2","3","4"].includes(e.key)) {
      const q = byId[session.queue[session.queueIdx]];
      if (q && q.type === "MCQ") {
        const opts = getCardOptions(q);
        const picked = opts[Number(e.key) - 1];
        if (picked) {
          const btn = workspaceEl.querySelector(`[data-opt-id="${picked.id}"]`);
          if (btn) btn.click();
        }
      }
    }
  });

  // Boot
  window.addEventListener("DOMContentLoaded", () => {
    applyBg();
    rebuildTabs(false);
    setTimeout(() => Core.renderMath(workspaceEl), 250);
  });
})();
</script>
</body>
</html>
```

### What's Ready to Test Inside This Single File
1. **Top-Left Capsule:** Click `←` / `→`, or click the **center topic/set pill** to open the **Question & Filter Picker Modal** (search, jump-to-number, `🎲 Random`, deselectable Theme/PDF/Module pills, segmented bars, and `44px` colored grid tiles).
2. **Top-Right Capsule:** Clear labels — **`⚡ Tricky & New`**, **`📄 Q&A List`** (with butterscotch answer drawers), **`🧪 Build Mock`**, and **`☰ Menu`** (Desk paper toggle `Dots / Square Grid / Blank`, `Repeat Errors Only`, `Reset Current Set`, `Auto-Next`, `Auto Re-Queue`, and `Sync`).
3. **Cards & Keyboard Shortcuts:** Press `1`–`4` for options, `S` to reveal, `←` / `→` to navigate, click any white-paper diagram to open the cream lightbox, or try Q4 (`2/3` / `.6666` / `.66`) on the sticker SPR keypad.
