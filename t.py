import json
from pathlib import Path

# Если есть questions_fixed.json — правим его, иначе questions.json
TARGET = Path("questions_fixed.json") if Path("questions_fixed.json").exists() else Path("questions.json")

# Реально коварные вопросы с ловушками (id -> причина ловушки)
TRICKY_QUESTIONS: dict[str, str] = {
    # --- Reading & Writing: грамматика и пунктуация ---
    "q_a7c2f83e": "Dangling modifier: introductory phrase must immediately precede 'the Shinnie Committee'",
    "rw_a4f686ba": "Comma splice trap: ', which were harvested...' joins two independent clauses; requires period + participle",
    "q_f8740ccb": "Comma splice trap: ', which were harvested...' creates a comma splice; requires participial phrase ', harvested'",
    "rw_6ac180ee": "Gerund phrase subject ('Aligning those segments...') requires singular verb 'means'",
    "rw_ab5dcd50": "Subject-verb / appositive trap: singular subject 'A set' separated by plural nouns ('sculptures', 'fungi')",
    "q_6805e39f": "Subject-verb / appositive trap: singular subject 'A set' separated by plural nouns ('sculptures', 'fungi')",
    "q_e72f365c": "Subject-verb / appositive trap: singular subject 'A set' separated by plural nouns ('sculptures', 'fungi')",
    "rw_9a233807": "Complex list semicolons: semicolons separate long list items that contain internal commas",
    "q_ef7ebac2": "Complex list semicolons: semicolons separate long list items that contain internal commas",
    "q_8acbe311": "Conjunctive adverb trap: semicolon needed before 'specifically,' between two independent clauses",
    "q_05708998": "Indirect question trap: uses normal word order ('what her favorite book was.') and a period, not '?'",
    "q_4dc0fd5b": "Dependent clause + appositive trap: 'Though it was designated as mission STS-45, the mission...'",
    "q_6b6386ac": "Restrictive appositive trap: no punctuation between 'the hit song' and its title",

    # --- Reading & Writing: логика, переходы, графики и контекст ---
    "rw_79fb4691": "Contrast trap: 'similarly specialized' tempts toward 'Additionally', but 'was eschewed' requires 'However'",
    "q_704aead7": "Contrast trap: 'similarly specialized' tempts toward 'Additionally', but 'was eschewed' requires 'However'",
    "q_a704ae6d": "Rhetorical transition nuance: Ottoman Empire spanned land and sea, 'Blurring this line' between types",
    "q_82aa5522": "Causal inference: changed walking infrastructure (sidewalks/crosswalks) invalidates 10-year-old survey",
    "rw_4db47d56": "Counterintuitive finding: heavy tree cover can block ventilation and trap pollution on busy streets",
    "q_b6020a0f": "Counterintuitive finding: heavy tree cover can block ventilation and trap pollution on busy streets",
    "q_26c27715": "Counterintuitive finding: heavy tree cover can block ventilation and trap pollution on busy streets",
    "q_79a2c5a8": "Counterintuitive finding: heavy tree cover can block ventilation and trap pollution on busy streets",
    "rw_c1f87906": "Counterintuitive inference: non-plateauing vitamin D means chimps synthesize less than their biological max",
    "q_e95c75f1": "Counterintuitive inference: non-plateauing vitamin D means chimps synthesize less than their biological max",
    "q_6653a738": "Counterintuitive inference: non-plateauing vitamin D means chimps synthesize less than their biological max",
    "q_c5fa88bb": "Counterintuitive inference: non-plateauing vitamin D means chimps synthesize less than their biological max",
    "rw_7175d1fa": "Subtle inference: temperature difference persisted after fruited bodies were detached",
    "q_088b05ac": "Subtle inference: temperature difference persisted after fruited bodies were detached",
    "q_cc6a3481": "Subtle inference: temperature difference persisted after fruited bodies were detached",
    "q_91698313": "Subtle inference: temperature difference persisted after fruited bodies were detached",
    "q_8f951666": "Figurative language trap: 'pine from your own yard' means native/local cultural elements",
    "q_115df4a5": "Figurative language trap: 'pine from your own yard' means native/local cultural elements",
    "q_714592dc": "Figurative language trap: 'pine from your own yard' means native/local cultural elements",
    "q_a9cbcd2d": "Variant trap: underlines the author's rebuttal rather than MOMA's rationale (unlike sibling variants)",
    "rw_f59d31a5": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_cc9363a7": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_96c10a7b": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_4cf4523a": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_1d940c5d": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_9c2ebb8a": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_e567ef99": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_a4dabc33": "Rate vs total trap: comparing % of forms filed vs % of total penalties to infer average penalty",
    "q_2534d873": "Multi-column comparison across two trade-reform scenarios (all decrease vs only one)",
    "q_efbddceb": "Multi-column comparison across two trade-reform scenarios (all decrease vs only one)",
    "q_7e4abcd9": "Multi-column comparison across two trade-reform scenarios (all decrease vs only one)",
    "q_7f331e00": "Confounding variable logic: fatigue on day 2 causes underestimation of fast-tempo effect",
    "q_d05991a1": "Terminology reversal distractors swapping prokaryotes and eukaryotes across options",

    # --- Math: скрытые подстановки, проценты, степени, ловушки в условии ---
    "q_9f9298dc": "Target trap: asks for reciprocal 3/x (= 0.2), not x (= 15)",
    "q_4c772819": "Target trap: asks for x + 8 (= 5), not x (= -3)",
    "q_cb0b66b5": "Reverse percentage chain: bottled = 54% of tap AND 18% of mineral (divide by 0.18, not multiply)",
    "q_9e3a1bcb": "Percent change base trap + repeating decimal (3/18 = 16.67%, not 3/21)",
    "q_80bdcfe8": "Percent increase trap: 'increased by 226%' means multiplier k = 3.26, not 2.26",
    "q_2134bb0d": "Multi-step percent chain (7,150% = 71.5x) + asks for sum U + P",
    "q_19933f90": "Squaring coefficient trap: radius 9k gives r^2 = 81k^2 (not 81k or 9k^2)",
    "q_456b6f3c": "Target + sign trap: asks for x^n (not x) and rejects negative root -3",
    "q_3173bfbe": "Biquadratic trap: solving quadratic in t^2 gives 17/3, must take sqrt(17/3) for t",
    "q_987c6510": "Biquadratic trap: solving quadratic in t^2 gives 17/3, must take sqrt(17/3) for t",
    "q_4c7dfe48": "Extraneous root trap: squaring radicals yields x = -83, which is invalid in original equation",
    "q_2245ed01": "Extraneous root trap: squaring radicals yields x = -79, which is invalid in original equation",
    "q_cc4098ec": "Absolute value trap: sqrt((x+7)^2) = |x+7| = x+7 holds for all x >= -7, least is -7",
    "q_1f730d37": "Absolute value trap: sqrt((x+6)^2) = |x+6| = x+6 holds for all x >= -6, least is -6",
    "q_e2ad9871": "Order of operations trap: -13^x means -(13^x), so at x = 0 it is -1 + 13 = 12",
    "q_3a485711": "Double exponential trap: '130% more' gives base 2.30 (not 1.30) and 4-year period gives t/4",
    "q_f03b9535": "Double exponential trap: 'increase by 150%' gives base 2.50 (not 1.50) and 2-hour period gives t/2",
    "q_e074a2a1": "Double exponential trap: 'increase by 160%' gives base 2.60 (not 1.60) and 3-hour period gives t/3",
    "q_796d5afe": "Unit conversion in exponent: (3/2)t years means 4% growth every 2/3 year = 8 months",
    "q_602af0d7": "Exponential model with scaled exponent x/10 on scatterplot",
    "q_aa5119e7": "Exponential model with scaled exponent x/10 on scatterplot",
    "q_7e963845": "Exponential model with scaled exponent x/10 on scatterplot",
    "q_af4cdbc4": "Exponential model with scaled exponent x/10 on scatterplot",
    "q_5cbfa9f6": "Exponential model with scaled exponent x/10 on scatterplot",
    "q_174b2803": "Factoring trap: dividing by (a - x) loses structure; must factor and find negative root -8/9",
    "q_3a8d215e": "No-solution condition: match x-coefficients (3k = 39/14) while constants differ",
    "q_29e1eeb9": "No-solution condition: match x-coefficients (3k = 36/13) while constants differ",
    "q_277bb608": "Parameter trap: parabola minimum is -108, so 4k = -108 gives k = -27 (not -108)",
    "q_547d9373": "Vertical shift trap: asks for x-intercept of y = h(x) + 8 (= 80, not 40)",
    "q_f2616672": "Inequality sign flip: dividing 3x - 9y > 27 by -9 reverses > to < (y < x/3 - 3)",
    "q_3e2f519b": "Trick identity: a + b + c equals y(1), constrained by vertex and 2 x-intercepts",
    "q_65753dad": "Trick identity: a + b + c equals y(1), constrained by vertex and 2 x-intercepts",
    "q_56c30e84": "Trick identity: a + b + c equals y(1), constrained by vertex and 2 x-intercepts",
    "q_409a3f5e": "Quadratic formula sign trap: -(b) gives k = -7, not +7",
    "q_5e06fd26": "Quadratic vertex modeling: must solve for a from vertex + point before evaluating d(0)",
    "q_316678af": "Quadratic vertex modeling: must solve for a from vertex + point before evaluating d(0)",
    "q_a4dab116": "Tangency discriminant condition linking horizontal line y = c to second parabola",

    # --- Math: геометрия, тригонометрия, статистика ---
    "q_9fe08a1f": "Circle tangency to y = x: center must lie OFF the line y = x (centers on y = x cut it twice)",
    "q_6051a9e1": "Semicircle trap: arc PQ is half the circumference (pi*r = 48pi), so diameter is 96 (not 48)",
    "q_79a9d113": "Cofunction + 5-12-13 triangle: cos(L) = sin(K) = 20/52 = 5/13",
    "q_a72581e6": "Red herring trap: scale factor 2.8 doesn't affect sin(D) = sin(A) in similar triangles",
    "q_d6942ddd": "Periodicity & sign trap: tan has period pi (not 2pi); must check quadrant signs for negative angles",
    "q_3a058291": "Periodicity & sign trap: tan has period pi (not 2pi); must check quadrant signs for negative angles",
    "q_f111d73e": "Periodicity & sign trap: tan has period pi (not 2pi); must check quadrant signs for negative angles",
    "q_975e579c": "Histogram boundary trap: must assume all values in the 180-220 bin exceed 197 to maximize %",
    "q_f41867d4": "Histogram boundary trap: must assume all values in the 180-220 bin exceed 198 to maximize %",
    "q_056462b0": "Inverse relationship: largest sample size corresponds to the SMALLEST margin of error",
    "q_f3e77d51": "Inverse relationship: largest sample size corresponds to the SMALLEST margin of error",
    "q_1953849e": "Regression pivot trap: adding (14, 9) lowers slope (t > p) and raises y-intercept (r > s)",
    "q_8ba336cc": "Regression pivot trap: adding (14, 9) lowers slope (t > p) and raises y-intercept (r > s)",
    "q_95cbcd28": "Regression pivot trap: adding (14, 8) lowers slope (t > p) and raises y-intercept (r > s)",
    "q_2d7b89cf": "Regression pivot trap: adding (14, 8) lowers slope (t > p) and raises y-intercept (r > s)",
    "q_9675c2e0": "Regression pivot trap: adding (14, 9) lowers slope (t > p) and raises y-intercept (r > s)",
    "q_c58a0c2c": "Regression pivot trap: adding (14, 9) lowers slope (t > p) and raises y-intercept (r > s)",
    "q_4137aba7": "Conditional fraction denominator trap: denominator is total granitic rocks (52), not all 163",
}


def main() -> None:
    if not TARGET.exists():
        raise FileNotFoundError(f"Файл {TARGET} не найден")

    raw = TARGET.read_text(encoding="utf-8")
    backup = TARGET.with_suffix(".json.bak")
    backup.write_text(raw, encoding="utf-8")

    data = json.loads(raw)
    questions = data.get("questions", [])

    tricky_count = 0
    for q in questions:
        qid = q.get("id")
        if qid in TRICKY_QUESTIONS:
            q["isTricky"] = True
            q["trickyReason"] = TRICKY_QUESTIONS[qid]
            tricky_count += 1
        else:
            q["isTricky"] = False
            q["trickyReason"] = None

    TARGET.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Обновлён {TARGET} (бэкап: {backup})")
    print(f"Всего вопросов: {len(questions)}, реально tricky: {tricky_count}")


if __name__ == "__main__":
    main()