# Inkstone

A spaced-repetition Mandarin tutor and a printable wall reference, both running
entirely in the browser with no account, no backend and no network call after
the page loads. Inkstone holds the whole HSK 3.0 syllabus — **10,961 words and
3,000 characters across nine levels** — with tone-coloured pinyin, a searchable
dictionary, radical breakdowns for every character, and a spaced-repetition
schedule that lives in `localStorage` on the device that studied it. The wall
poster is the same material in a form you can pin above a desk.

Vocabulary, pinyin, traditional forms and level assignments come from the
published HSK 3.0 lists; English definitions from CC-CEDICT; character
decomposition and etymology from Make Me a Hanzi. See **Data sources** below.

## Run it

Open `index.html` (or `inkstone.html` directly) — `file://` works, no build
step, no server. `chart.umd.min.js` must sit alongside it; it is the vendored
Chart.js the Progress charts use. The poster needs the `fonts/` folder next to
it. Hosted copy: **https://talon270.github.io/inkstone/**

The hosted copy installs — Chrome/Edge offer "Install", Safari on iOS uses
Share → Add to Home Screen — and works with no connection afterwards. `sw.js`
precaches the app, the poster and all sixteen font files on first visit;
`file://` skips the service worker entirely (no secure context) and just runs.

### Regenerating the data

Only needed when an upstream list changes. The generator is Python for data,
never for serving; its product is committed, so nothing below runs at page load.

```
python3 -m venv build/.venv
build/.venv/bin/pip install fonttools brotli
build/.venv/bin/python build/build_data.py
```

It rewrites the two blocks between the `GENERATED` marker comments inside
`inkstone.html` and re-subsets the poster's fonts from the poster's own text.
Everything outside those markers is hand-written and survives untouched.

## The two files

| File | What it is |
|---|---|
| `inkstone.html` | The tutor. One self-contained 1.6 MB document — app, dictionary and syllabus |
| `mandarin_basics_wall_poster.html` | Two A3 sheets. Sound & script, then words & grammar |
| `build/build_data.py` | Turns five upstream reference files into the data blocks and the font subsets |
| `fonts/` | Sixteen subset woff2 faces, 376 KB total, generated from the poster's text |

## Views

| View | What it does |
|---|---|
| Dashboard | Due and new counts, streak, level progress, and a projected completion window computed from your own logged pace |
| Study | The session — reveal, then grade Again / Hard / Good / Easy |
| Decks | 248 decks across nine HSK levels, collapsible by level |
| Dictionary | Search all 10,961 words and 3,000 characters by hanzi, pinyin or English |
| Tones | Four-tone reference plus an ear-training quiz |
| Listen | Hear a word, pick its meaning from four |
| Progress | Vocabulary growth and reviews-per-day charts, a 12-week calendar, per-deck mastery |
| Test | The level gate — 30 questions, 80% to unlock the next HSK level |

## The things most flashcard apps get wrong

**A card that's due today doesn't disappear until it's actually reviewed.**
Grading "Hard" on a card still in Leitner box 1 or 2 sets its next review to
today, same as "Again" — so it is reinserted a few cards ahead in the *same*
session instead of vanishing into a queue you cannot see until you start a new
one. A due-count that lies about being caught up is worse than no due-count.

**Every card says how much work went into it.** 10,961 words is a lexicography
project, not an afternoon, and pretending otherwise would be the app's largest
lie. So each card carries a provenance field. **64 are curated** — hand-written
example sentence, tuned gloss, sometimes a usage note. The other 10,897 are
imported: hanzi, pinyin, three senses and nothing more, and the card renders
that gap as an explicit "no example sentence yet" slot rather than quietly
showing a shorter card. You can study the entire syllabus from day one, and the
card tells you when it is a thinner card.

**The right reading, not the first one.** CC-CEDICT's first entry for 吧 is bā,
"bar (loanword)" — not the ba particle HSK 1 actually teaches. Its first entry
for 花 is "surname Hua", not "flower". The generator matches entries against the
HSK list's own pinyin and, where readings tie, prefers the entry carrying more
real senses. Without both rules, roughly 1,600 multi-reading characters would
have shipped with a plausible-looking wrong definition.

**Topical decks only where the vocabulary is actually topical.** Levels 1–3 are
grouped into Food, Family, Travel and so on — but 20% of HSK 1 falls through to
a General deck, and **68% of HSK 3 does**, because abstract vocabulary does not
cluster. Rather than claim a topic that isn't there, the leftovers go into
numbered General sets, and levels 4–9 are numbered sets of 50 in frequency
order from the start. An early version matched topic keywords as substrings and
filed 爱好 under Body & Health because "inte**rest**" contains "rest"; whole-word
matching against the first two senses fixed it.

**Tone colours are fixed; theme accents may not collide with them.** Tone
identification is the one place in this app where colour *is* the information,
so "correct" and "incorrect" always render as the same green and red regardless
of which of the four palettes is active.

**Traditional is annotated, never drilled.** 6,322 of the 10,961 words differ in
traditional script. Each shows its traditional form small and secondary beside
the simplified one — 爱 ‹愛› — suppressed where the forms are identical, never on
the front of a card and never graded. Simplified is what you study, because
that is where the reading material is. The annotation means Traditional becomes
a few weeks of adjustment later instead of a second alphabet. The poster
annotates only pairs the HSK list treats as unambiguous: 后 and 里 are
context-dependent and are deliberately left bare rather than guessed at.

**A projection ships as a window with its sample count.** At the default eight
new words a day, 10,961 words is 3.8 years. The dashboard says so — but from
*your* measured pace over the last 30 logged days, as a month range rather than
a date, with the number of samples printed beside it. Under five logged days it
says it doesn't know yet instead of extrapolating from noise.

**The level test is 30 questions at every level, weighted toward your weak
cards.** HSK 7–9 holds 5,636 words; scaling the question count with the level
would produce a hundred-question gate nobody sits. Sampling is weighted by
inverse Leitner box plus lapses, so a box-1 card with three lapses is drawn
about eight times as often as a clean box-7 card — a lucky run of well-known
words should not pass a level you have not earned.

**Nothing after the first load needs the internet.** Chart.js is vendored, and
the poster's four typefaces are self-hosted and subset to the 333 characters it
actually prints — the full Noto Serif SC is 25 MB, eight times the size of the
entire app; subset across six weights it is 234 KB. The subset is regenerated
from the poster's own text by the same script that builds the data, so an edit
that adds a character cannot silently outrun its font.

## Migrating from the 147-word version

The previous build held 147 hand-picked words in 12 decks across three
hand-named stages. Card ids were `<deck>_<slug>`; they are now the hanzi itself,
and stages are the nine HSK levels.

`SCHEMA_VERSION` goes 1 → 2 and the migration runs on load. Every card's `box`,
`due`, `reps`, `lapses`, `lastISO` and `introISO` are copied verbatim to the new
key — only the key changes. Streak, study log, quiz history and preferences are
untouched. `profile.stage` is recomputed as the highest HSK level you have real
(box ≥ 2) progress in; since 140 of the original 147 words are HSK 1, most saves
land at level 1 or 2, which is the honest answer rather than a demotion.

A card id the map doesn't recognise is **kept under its original key**, not
dropped — an unrecognised key is a reason to preserve data, not delete it. The
17 original entries that are not HSK headwords at all (你好, 早上好 and the
survival sentences, which the syllabus lists only as their component
characters) live on in a hand-written Survival Phrases deck.

Verified by seeding a v1 save with a 118-day streak and seven cards spanning
boxes 1–7, loading the new build, and diffing every schedule field: 6 remapped,
1 unrecognised and preserved, 0 fields changed, 0 console errors.

## What's assumed vs. what's solid

| | |
|---|---|
| **Solid** | Vocabulary, pinyin, traditional forms and level assignment — from the published HSK 3.0 lists. All 11,092 rows carry pinyin and a traditional form; zero gaps |
| **Solid** | English definitions for 10,916 of 10,944 headwords (99.7%) from CC-CEDICT. 28 multi-word phrases have none |
| **Solid** | Radical decomposition for all 3,000 HSK characters; 2,786 carry a written etymology hint |
| **Solid** | Leitner intervals (0, 1, 3, 7, 16, 35, 75 days) — a fixed ladder, not adaptive per-card difficulty |
| **Solid** | The v1 → v2 migration, tested against a seeded v1 save rather than reasoned about |
| **Assumed** | The level gate (60% mastery to attempt, 80% to pass) is hand-picked, not tuned against real learners |
| **Assumed** | Topic assignment for HSK 1–3 decks is keyword matching over English glosses, not a curated taxonomy. It is right often enough to be useful and wrong often enough to notice |
| **Assumed** | For characters with several readings, the dominant one is chosen by sense count. 长 resolves to zhǎng "chief" where cháng "long" is arguably more common. The Dictionary shows the full entry |
| **Assumed** | 148 headwords appear at more than one HSK level; they are merged into one card at the earlier level with parts of speech unioned |

## Data sources

| Source | Licence | Used for |
|---|---|---|
| [ivankra/hsk30](https://github.com/ivankra/hsk30) | MIT | Word list, character list, grammar points, traditional forms |
| [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict) | **CC BY-SA 4.0** | English definitions, per-syllable tone numbers |
| [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) | Unihan / CJKlib derived | Character decomposition, radical, etymology |
| Noto Serif SC, Cormorant Garamond, JetBrains Mono, Inter | SIL Open Font License 1.1 | The poster's typography |

CC-CEDICT is share-alike: the dictionary data derived from it here carries the
same licence. See `LICENSE-DATA.md`.

## Data & privacy

Everything — review schedule, streak, quiz history, settings — lives in one
`localStorage` key on the device that used it. Nothing is sent anywhere; there
is no analytics, no telemetry and no remote of any kind. Settings → Your data
exports a full JSON backup and can restore or wipe it. Nothing in this repo is
personal.
