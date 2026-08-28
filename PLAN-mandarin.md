# Mandarin — poster + Inkstone as one system, scaled to HSK 9

Written 2026-08-28, against `inkstone.html` (163,167 B, last commit `426100c`)
and `mandarin_basics_wall_poster.html` (40,323 B, untracked) as of today.

**Method:** line-level read of both files; byte-level measurement of the data
blocks inside `inkstone.html` (`RAW` at offset 59,621–71,089; `CHARS` at
134,911–155,585); download and structural verification of four candidate data
sources into the session scratchpad, with coverage counts computed against the
HSK 3.0 lists rather than assumed. Font subsetting sized by counting unique
glyphs in the poster body. Stroke-order data could **not** be downloaded and is
labelled unconfirmed below.

**Status: implemented 2026-08-28.** This document is kept as written — the
findings, the reasoning and the out-of-scope list are the record of what was
decided and why. Two things changed during the build, both driven by
measurement rather than preference, and both are noted inline below:

- **B1's size estimate was low.** The projection was 1.12 MB; the file is
  1.59 MB. The difference is six stored senses per word rather than three
  (so the Dictionary can show a full entry) plus per-character pinyin, meaning
  and frequency that the estimate did not count. Single-file still holds.
- **B3's topical decks do not extend cleanly to HSK 3.** 20% of HSK 1 falls
  through to a General deck but 68% of HSK 3 does, so oversized buckets —
  topical or not — are split into numbered parts rather than shipped as one
  643-word deck wearing a topic's name.

---

## Part A — findings, ranked

### A1 · BUG (high): the frequency-character section ranks Simplified but prints Traditional

`mandarin_basics_wall_poster.html:1054–1104` renders 40 characters under
"常用字 · Highest-Frequency Characters" in this order:

> 的 一 是 不 了 人 我 在 有 他 這 個 們 中 來 上 大 為 和 國 到 說 時 要 就 會 可 也 你 對 生 能 子 那 得 下 自 年 後 裡

That order is the standard mainland-corpus frequency ranking (Jun Da / modern
Simplified corpora). The glyphs printed are the **Traditional** forms — 這 個
們 來 為 國 說 時 會 對 後 裡. A frequency claim computed over a Simplified corpus
does not hold for the Traditional character set, whose corpora order differently
and whose one-to-many mappings (发 → 發/髮, 干 → 乾/幹/干) split single ranks
across multiple characters. The section asserts a ranking it does not have
evidence for.

**Fix:** render the section in Simplified, which is what the ranking actually
measures. This is the smallest correct fix because it changes the glyphs to
match the claim rather than sourcing an entirely new Traditional frequency list
— and it falls out of A3's conversion for free.

### A2 · BUG (medium): the poster is unreachable and uncached in the hosted app

`index.html` redirects to `inkstone.html` immediately, by both `<meta refresh>`
and `location.replace`. `sw.js:10–18` lists a `SHELL` of `./`, `index.html`,
`inkstone.html`, `chart.umd.min.js`, `manifest.webmanifest` and the two icons —
the poster is absent. Consequence: on the hosted PWA the poster cannot be
navigated to at all, and is not precached, so it would not work offline even if
a link existed. It is also untracked in git, so it is not published.

**Fix:** add the poster to `SHELL`, bump `CACHE_NAME`, add a nav entry in
Inkstone, and commit the file. Smallest correct fix — no routing layer needed,
the app has no router for static pages and does not need one.

### A3 · INCONSISTENCY (high): the two files use different scripts

Poster: Traditional throughout (媽 麻 馬 罵 嗎 這 們 國 說 學). Inkstone: Simplified
throughout (哪儿 这儿 那儿). A learner using both as one system is being shown
two different writing systems for the same words with nothing marking the
difference.

**Fix:** Simplified as the single study script in both, with the Traditional form
annotated small and secondary wherever it differs. `hsk30.csv` supplies the
Traditional form for all 11,092 words at zero authoring cost, so the annotation
is free data, not a research task.

### A4 · DESIGN RISK (medium): the poster depends on a CDN

`mandarin_basics_wall_poster.html:6–8` preconnects to `fonts.googleapis.com` and
loads four families — Noto Serif TC, Cormorant Garamond, JetBrains Mono, Inter.
Opened over `file://` with no network, every one of them falls back to a generic
serif, which for the CJK text means whatever the OS supplies — potentially a
Japanese or Korean face with wrong glyph forms for characters like 直, 骨, 今.
This violates the standing rule that everything works offline and forever.

**Fix:** self-host subset woff2 files. See B7 for why subsetting rather than full
vendoring is the smaller change in practice.

### A5 · MODEL GAP (medium): the word list is hand-picked and says so

`README.md`'s own assumptions table already carries the finding:

> **Assumed** — Word list and radical breakdowns are hand-curated for a
> travel/heritage starting point, not sourced from an HSK syllabus

147 words across 12 decks, with a 3-stage gate at hand-picked thresholds. There
is no external standard behind either the vocabulary or the level boundaries, so
"I passed stage 2" means nothing outside this app, and there is no defined path
past the end of the deck list.

**Fix:** rebuild the vocabulary on HSK 3.0 (11,092 words, 9 levels) with tiered
provenance, so the level gates map to a published standard and every entry
declares whether it was hand-curated or imported.

### A6 · COSMETIC (low): the poster is fixed-width and light-only

`.poster { width: 900px; margin: 40px auto; }` with no media query below the
print block at line 637. On a narrow screen it overflows horizontally; there is
no dark mode, so opening it at night on a phone is a white page. The standing
rule is that both themes are equal citizens.

**Fix:** responsive screen layout plus a dark palette, with the print stylesheet
collapsing both back to the paper layout.

### A7 · NOISE (low): `CACHE_NAME` will need bumping

`sw.js:9` is `"inkstone-v1"`. Its own header comment already states the rule.
Noted so it is not forgotten at the end of a large change.

### A8 · MODEL GAP (low): the poster has no measure words

Nine sections covering tones, pinyin, sandhi, foundation words, patterns,
particles, phrases, frequency characters, radicals and stroke order — and no
measure words, no time/date expressions, no 的/地/得 distinction, no 比
comparatives, no location or direction words. Measure words in particular are
unavoidable from the first week; you cannot say "two books" without one.

**Fix:** four new sections, sourced from `hsk30-grammar.csv` levels 1–2 rather
than from my judgement of what matters.

---

## Part B — the build

Each step is independently shippable and leaves both files working.

### B0 · Backups and scaffolding

Timestamped copies of `inkstone.html` and the poster before any edit. Add
`PLAN-mandarin.md` to the repo. `.gitignore` additions for the raw upstream data
dumps (they are regenerable; only the generated output is committed).

### B1 · The data pipeline — `build_data.py`

Python for data, never for serving. A committed generator with a `.venv` and a
`requirements.txt` (`fonttools` only). Reads four vendored upstream sources and
emits one generated JS data block plus a provenance report.

| Source | Rows | Supplies | Licence |
|---|---|---|---|
| `ivankra/hsk30` — `hsk30.csv` | 11,092 | Simplified, Traditional, tone-marked pinyin, POS, HSK level | MIT |
| `ivankra/hsk30` — `hsk30-chars.csv` | 3,000 | Character level, writing level, Traditional form, frequency, examples | MIT |
| `ivankra/hsk30` — `hsk30-grammar.csv` | 624 | Grammar points tagged by level and category | MIT |
| CC-CEDICT (`cedict_1_0_ts_utf-8_mdbg`) | 124,974 | English definitions | **CC BY-SA 4.0** |
| `skishore/makemeahanzi` — `dictionary.txt` | 9,574 | Decomposition, radical, etymology hint | Unihan + CJKlib derived |

Verified coverage, computed not assumed:

- **11,092 / 11,092** words have pinyin and a Traditional form. Zero gaps.
- **11,024 / 11,092 (99.4%)** words get a CC-CEDICT gloss. **68 need hand-writing.**
- **3,000 / 3,000** HSK characters are covered by makemeahanzi; **2,781** carry a
  written etymology hint.

Measured output size:

| Block | Bytes |
|---|---|
| 11,092 words — simplified, traditional, pinyin, POS, level, 3-sense gloss | 879,143 (79 B/word) |
| 3,000 characters — traditional, level, decomposition, radical, hint | 167,865 |
| Existing app code | ~129,000 |
| **Single file total** | **1.12 MB** |

That is the same order as `Boli laga bc/`'s 1.1 MB single file, so **Inkstone
stays one file**. No fetch, no CORS, `file://` keeps working, `sw.js` stays
trivial.

**Licence obligations, to be discharged in this step:** a `LICENSE-DATA.md` and
an in-app credit naming CC-CEDICT under CC BY-SA 4.0 (share-alike binds the
derived dictionary data, not the app code), plus attribution for `hsk30` (MIT)
and makemeahanzi.

**Provenance is a field, not a convention.** Every word entry carries
`prov: "curated" | "imported"`; every character breakdown the same. A curated
entry has a hand-written example sentence and a hand-written breakdown; an
imported one has neither, and the UI says so rather than rendering an empty slot.

### B2 · Schema v2 and the migration

`SCHEMA_VERSION` 1 → 2, migration written in the same change, per the standing
rule. Current `migrate()` at `inkstone.html:644` is a stub that only backfills
the version number — it must become a real function.

The migration maps each of the 147 existing cards onto its HSK 3.0 row **by
hanzi**, carrying `box`, `due`, `reps`, `lapses`, `lastISO` and `introISO`
across unchanged. `studyLog`, `streak` and `quizzes` are preserved as-is.
`profile.stage` is recomputed as the highest HSK level in which real progress
exists. Deck ids change from `greet`/`pron`/`num`/… to HSK-level-scoped ids, so
the old→new deck map is written explicitly in the migration, not derived.

Tested by seeding `localStorage` with the v1 shape and reloading — that is the
acceptance condition, not code review.

**The guard.** The thing this must never get wrong is losing review history. Any
v1 card whose hanzi does not resolve to an HSK row is kept in a `legacy` deck
rather than dropped — `filterValidAddedCourses()` in Bob the Builder silently
deleting saved plans on a key change is the failure being designed against here.

### B3 · HSK level and deck restructure

Stage becomes HSK level 1–9. Within a level:

- **Levels 1–3 (2,245 words):** topical decks in the style of the existing 12 —
  food, family, travel, time, work. This is where topical grouping actually aids
  memory and where hand-curation is going anyway.
- **Levels 4–9 (8,847 words):** numbered chunks of ~50 in frequency order. By
  then the work is consolidation, and HSK 7–9's abstract vocabulary resists
  topical grouping.

Deck unlocking stays computed from `profile.stage` at read time — the README's
"one fact, not two" property is preserved, not rebuilt.

### B4 · The Dictionary view

`Read` is rebuilt as a single search over 11,092 words and 3,000 characters.
Searching 爱 returns the character, its decomposition and etymology, and every
word containing it; searching "love" finds it by English. The current
characters-only behaviour becomes a filter within the view, not a separate view.

Search over 14,092 entries needs to stay responsive on a phone — a prebuilt
index in the generated data block, not a linear scan per keystroke.

### B5 · Card rendering

- **Glosses:** first 2–3 CC-CEDICT senses on the study card, full entry in
  Dictionary. Grading against "to love/to be fond of/to like/affection/to be
  inclined to" is a reading test, not a recall test.
- **Traditional annotation:** 爱 ‹愛› small and secondary, suppressed where the
  forms are identical. Never on the front of a card, never graded.
- **The imported tier studies, and shows its gap.** An imported card renders its
  missing example sentence as an explicit "no example sentence yet" slot. Stale
  beats fake; absent-and-labelled beats absent-and-hidden.

### B6 · Stage test and the horizon

- **Test:** 30 questions at every level, sampled from that level's words with
  low-Leitner-box cards over-represented. Fixed length keeps the gate ~5 minutes
  at HSK 9 as at HSK 1; weighting tests what is actually shaky rather than what
  is drawn. The 60%-to-attempt / 80%-to-pass thresholds stay hand-picked and
  stay labelled as assumed in the README.
- **Horizon:** a window, not a date, derived from measured pace with the sample
  count shown — "HSK 4 by roughly March–June 2027, based on your last 30 days at
  11 new/day (21 samples)". At the default 8 new/day the full 11,092 words is
  3.8 years; the app should say so from the user's own rate rather than from the
  default.

### B7 · Fonts, self-hosted and subset

`build_data.py` scans the poster body, collects the glyph set — **161 unique
hanzi, 69 unique Latin and diacritic characters** as of today — and emits subset
woff2 files with `fonttools`. Full Noto Serif SC across four weights is roughly
8–10 MB; subset to 161 characters it is on the order of 150–250 KB.

The committed woff2 files mean the poster opens over `file://` with correct
typography and no tooling present. The subset is regenerated by the same script
that regenerates the data, so content edits cannot silently outrun the font.

Note the family change: Noto Serif **TC** → **SC**, following A3.

### B8 · Poster — Simplified conversion and Traditional annotation

Whole-file conversion to Simplified, with the Traditional form annotated small
and gray where it differs. Fixes A1 and A3 together. Conversion is done from
`hsk30.csv`'s word-level pairing, not a character-level mapping table — word
level is what handles 头发 → 頭髮 and 发现 → 發現 correctly.

### B9 · Poster — four new sections

Sourced from `hsk30-grammar.csv` levels 1–2, tagged with their level:

1. **Measure words** — 个 本 张 只 位 杯 件 条, with what each attaches to.
2. **Time and date** — year-month-day ordering (big to small, the reverse of
   English), 星期一–日, clock times with 点/分/半, and 以前/以后/的时候 placement
   before the verb.
3. **的 / 地 / 得** — three particles all read *de*, the most-confused trio in
   beginner Mandarin. The poster currently teaches possessive 的 and never
   mentions the other two exist.
4. **比 comparatives and location/direction** — A比B形容词, 没有 for negative
   comparison, 一样 for equality; 在…上/里/旁边, 从…到.

### B10 · Poster — two A3 sheets, responsive screen, dark mode

- **Sheet 1 · Sound:** tones, pinyin, tone sandhi, stroke order, radicals.
- **Sheet 2 · Structure:** patterns, particles, measure words, time and date,
  的/地/得, 比 and location, survival phrases, frequency characters.

On screen it stays one continuous scrolling page with a sticky section nav and a
dark palette; `@media print` collapses that back to two A3 pages with a
deliberate page break between sheets. Fixes A6.

The two files stay visually distinct — cream paper is right for print, dark is
right for a study app at night. **Only the tone colours are unified**, because in
both files tone colour is information rather than decoration.

### B11 · Integration

`index.html` gains a real choice instead of an immediate redirect. `sw.js`
`SHELL` gains the poster and the font files; `CACHE_NAME` bumped (A7). Inkstone
gains a "Wall reference" nav entry; poster characters link into Inkstone's
Dictionary view for that character — and the links are styled to be invisible on
paper, where they mean nothing.

### B12 · README

Rewritten to the standard structure. Section 4 gets the decisions this plan
made: why Simplified with Traditional annotated, why imported cards study rather
than hide, why the horizon is a window and not a date, why the file stays one
file at 1.12 MB. The assumptions table replaces the two current "Assumed" rows —
the word list is no longer hand-picked — and gains new ones for the 80% gate and
the imported gloss quality.

---

## Verification

Per the standing checklist, and specifically:

- v1 `localStorage` seeded and reloaded; the 147 cards' boxes, due dates and
  streak verified intact against a pre-migration dump. Before/after on the same
  script.
- Both files loaded with zero console errors, fresh profile and seeded profile,
  both themes.
- Poster checked at 1920 px — the fixed-sidebar lopsidedness rule applies to the
  new sticky nav.
- Print preview at A3 confirming the two-sheet break lands where intended.
- Service worker registered, network cut, reload — poster and fonts both served
  from cache.
- Empty state, single-card state, and a realistic-volume state at HSK 9 scale
  (search responsiveness over 14,092 entries on a throttled CPU).
- `git status` reviewed before any commit — nothing personal, and the raw
  upstream dumps stay out.

---

## Out of scope

- **Animated stroke order.** Roughly 15 MB of path data (unconfirmed — the file
  would not download for measurement). It cannot go inline and a lazy-loaded
  15 MB asset is a worse trade than the poster's five stroke-order rules.
- **Audio in the poster.** Inkstone already has a Listen view and a tone
  ear-training quiz. Duplicating it splits the feature across two files.
- **FSRS or SM-2.** The Leitner ladder stays a fixed 7-step schedule. Adaptive
  per-card difficulty is a separate change with its own migration.
- **Handwriting or typing recall.** Recognition only, as today.
- **Traditional as a study mode.** Contradicts the Simplified-primary decision.
- **Topical decks for HSK 4–9.** Numbered chunks, deliberately.
- **Hand-authoring example sentences past HSK 3.** Levels 4–9 ship imported and
  labelled, and can be upgraded entry by entry later.
- **HSK 2.0.** The 2021 standard only; supporting both doubles the level model.
