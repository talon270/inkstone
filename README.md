# Inkstone

A spaced-repetition Mandarin tutor and a printable wall reference, both running
entirely in the browser with no account, no backend and no network call after
the page loads. Inkstone holds the whole HSK 3.0 syllabus — **11,008 words and
3,000 characters, HSK 1 through 7-9** — with tone-coloured pinyin, a searchable
dictionary, a radical breakdown for every character, and a spaced-repetition
schedule that lives in `localStorage` on the device that studied it. The wall
poster is the same material in a form you can pin above a desk.

Vocabulary, traditional forms and level assignments come from the published
HSK 3.0 lists; pinyin and English definitions from CC-CEDICT, through the
CC-CEDICT entry the HSK list itself names for each word; character
decomposition and etymology from Make Me a Hanzi. See **Data sources** below.

## Run it

Open `index.html` (or `inkstone.html` directly) — `file://` works, no build
step, no server. `chart.umd.min.js` must sit alongside it; it is the vendored
Chart.js the Progress charts use. The poster needs the `fonts/` folder next to
it. Hosted copy: **https://talon270.github.io/inkstone/**

The hosted copy installs — Chrome/Edge offer "Install", Safari on iOS uses
Share → Add to Home Screen — and works with no connection afterwards. `sw.js`
precaches the app, the poster and all sixteen font files on first visit, then
serves every page from the cache while re-fetching it in the background, so a
deploy reaches an installed copy on the second visit after it. `file://` skips
the service worker entirely (no secure context) and just runs.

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
Run without fonttools, it rebuilds the data and says it skipped the fonts.
Everything outside those markers is hand-written and survives untouched.

## The two files

| File | What it is |
|---|---|
| `inkstone.html` | The tutor. One self-contained 1.8 MB document — app, dictionary and syllabus |
| `mandarin_basics_wall_poster.html` | Two A3 sheets. Sound & script, then words & grammar |
| `build/build_data.py` | Turns five upstream reference files into the data blocks and the font subsets |
| `fonts/` | Sixteen subset woff2 faces, 452 KB total, generated from the poster's text |

## Views

| View | What it does |
|---|---|
| Dashboard | Due and new counts, streak, level progress, and a projected completion window computed from your own logged pace |
| Study | The session — reveal, then grade Again / Hard / Good / Easy |
| Decks | 249 decks — the survival phrases, then every HSK level — collapsible by level |
| Dictionary | Search every word and character by hanzi, pinyin (with or without spaces and tone marks) or English |
| Tones | Four-tone reference plus an ear-training quiz |
| Listen | Hear a word, pick its meaning from four |
| Progress | Vocabulary growth and reviews-per-day charts, a 12-week calendar, per-deck progress |
| Test | The level gate — 30 questions, 80% to unlock the next HSK level |

## The things most flashcard apps get wrong

**A card that's due today doesn't disappear until it's actually reviewed.**
Grading "Hard" on a card still in Leitner box 1 or 2 sets its next review to
today, same as "Again" — so it is reinserted a few cards ahead in the *same*
session instead of vanishing into a queue you cannot see until you start a new
one. A due-count that lies about being caught up is worse than no due-count.

**Studying early doesn't count as remembering.** "Practise ahead" and "Study
this deck" can show you cards before they're due. A right answer then leaves
the card exactly where it was — it says nothing about whether the spacing
worked — and is logged as practice, not as a review. An earlier version
promoted early answers as if the whole interval had passed: five passes took a
card introduced that morning from box 2 to box 7, a 75-day interval. An early
"Again" still counts, because forgetting early is still forgetting.

**Every card says how much work went into it.** 11,008 words is a lexicography
project, not an afternoon, and pretending otherwise would be the app's largest
lie. So each card carries a provenance field. **64 are hand-written**: 47 HSK
words with a hand-written example sentence and tuned gloss, and the 17 survival
phrases, 2 of which have an example. The other 10,961 are imported — hanzi,
pinyin, three senses and nothing more — and any card without an example
renders the gap as an explicit "no example sentence yet" slot rather than
quietly showing a shorter card. The Decks badge counts example sentences, not
hand-written cards.

**The right reading, and every reading.** CC-CEDICT's first entry for 吧 is bā,
"bar (loanword)" — not the ba particle HSK 1 teaches — and its first for 花 is
"surname Hua". The HSK list records which CC-CEDICT entry each of its rows
means (11,062 of 11,092), and the generator reads that instead of guessing. The
guess it replaced — match on pinyin, break ties by sense count — shipped 子 as
zǐ "son" where HSK 1 teaches the suffix zi, and 起来 as the after-verb
complement instead of "to get up". The same characters can also be two words:
干 is gān "dry" and gàn "to do", both HSK 1. Rows used to merge on the
characters alone, which dropped 64 such second readings from the app entirely;
now each is its own card (干·gàn), and the first reading keeps the bare-hanzi id
so no saved schedule moves.

**A character reads the way the syllabus reads it.** Its own earliest HSK word
decides (了 le, 还 hái); otherwise the reading its HSK words use most. The old
rule, CC-CEDICT sense count, gave 什 shí, 么 má, 那 nuó "(archaic) many" and
南 nā — readings no HSK word uses. On a study card the character breakdown uses
the syllable *that word* gives each character: 银行 shows 行 as háng, not the
character's own xíng.

**Topical decks only where the vocabulary is actually topical.** Levels 1–3 are
grouped into Food, Family, Travel and so on — but 20% of HSK 1 falls through to
a General deck, and **68% of HSK 3 does**, because abstract vocabulary does not
cluster. Rather than claim a topic that isn't there, the leftovers go into
numbered General sets, and levels 4–9 are numbered sets of 50 in the list's own
alphabetical order — the HSK lists carry no frequency data, so none is claimed.
An early version matched topic keywords as substrings and filed 爱好 under Body
& Health because "inte**rest**" contains "rest"; whole-word matching against the
first two senses fixed it.

**New words arrive deck by deck, Sentence Essentials first.** At 8 a day, 是
and 你 arrive on day 5 and 我 on day 6. Alphabetical order held 我 back to day
50. The limit: a common word that fell through to General still comes last in
its level — 在 on day 63 — because there is no frequency data to order General by.

**Tone colours are fixed across every palette.** Tone identification is the one
place in this app where colour *is* the information, so the four tone colours,
and the green and red for correct and incorrect, render the same in every
palette. The palettes' own accents are not kept clear of them — each sits
within 14° of a tone hue (Azure is 1° from tone 4) — which is why no control
uses its accent colour to say anything about a tone.

**Traditional is annotated, never drilled.** 6,352 of the 11,008 words differ in
traditional script. Each shows its traditional form small and secondary beside
the simplified one — 爱 ‹愛› — suppressed where the forms are identical, never on
the front of a card and never graded. Simplified is what you study, because
that is where the reading material is. The annotation means Traditional becomes
a few weeks of adjustment later instead of a second alphabet. The poster
annotates only pairs the HSK list treats as unambiguous: 后 and 里 are
context-dependent and are deliberately left bare rather than guessed at.

**A projection ships as a window with its sample count.** At the default eight
new words a day, 11,008 words is 3.8 years. The dashboard says so — but from
*your* pace, averaged over calendar days since your first log in the last 30,
so days you didn't study count as zeros; as a month range rather than a date;
with the number of study days printed beside it. Under five study days it says
it doesn't know yet instead of extrapolating from noise. An earlier version
averaged over study days only, so five study days a month projected as thirty
— "November 2026" for a pace that gets there around October 2027.

**The level test is 30 questions at every level, weighted toward your weak
cards.** HSK 7–9 holds 5,621 words; scaling the question count with the level
would produce a hundred-question gate nobody sits. The questions come from
every card you have studied *at that level*, box 1 included, weighted
(8 − box) + lapses: a box-1 card with three lapses is ten times as likely per
draw as a clean box-7 card. On a device with no Chinese voice the listening
third of the test is dropped rather than left silent; with it silent, a learner
who knew every word would average 75% against the 80% bar.

**Nothing after the first load needs the internet.** Chart.js is vendored, and
the poster's four typefaces are self-hosted and subset to the 409 characters it
actually prints (237 of them hanzi) — the full Noto Serif SC is 25 MB, ten times
the size of the entire app; subset across six weights it is 309 KB. The subset
is regenerated from the poster's own text by the same script that builds the
data, so an edit that adds a character cannot silently outrun its font. Speech
is the exception you can't vendor: listening practice and the ear-trainer use
the device's own Chinese text-to-speech voice, and say so when there isn't one.

## Migrating from the 147-word version

The previous build held 147 hand-picked words in 12 decks across three
hand-named stages. Card ids were `<deck>_<slug>`; they are now the hanzi itself
(with `·pinyin` added only for a second reading of the same characters), and
stages are the HSK levels, 7-9 counted as one.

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

The 2026-09-24 fixes (see `PLAN-audit.md`) add one optional field and change
no stored shape: a study-log day may carry `practice`, the answers given before
a card was due, read as 0 when absent. No migration is needed, so
`SCHEMA_VERSION` stays 2.

## What's assumed vs. what's solid

| | |
|---|---|
| **Solid** | Vocabulary, traditional forms and level assignment — from the published HSK 3.0 lists; all 11,092 rows carry them |
| **Solid** | Pinyin — CC-CEDICT's, for the entry each HSK row names. It follows CC-CEDICT's tone conventions, which differ from the HSK list's on 585 rows (mostly neutral tones: 不客气 bùkèqi, not bù kèqì), and 3 words keep CC-CEDICT's literary reading where HSK teaches a colloquial one it doesn't list (出血 chūxuè, not chūxiě) |
| **Solid** | English definitions for 10,982 of 11,008 words (99.8%) from CC-CEDICT; 26 multi-word phrases have none, and 35 cards — mostly 儿 words — still show only a cross-reference such as "erhua variant of 好玩" instead of a meaning |
| **Solid** | Radical decomposition for all 3,000 HSK characters, shown on each character's panel; 2,786 carry a written etymology hint, marked as hand-written or from Make Me a Hanzi |
| **Solid** | Leitner intervals (0, 1, 3, 7, 16, 35, 75 days) — a fixed ladder, not adaptive per-card difficulty; an early answer never moves a card up it |
| **Solid** | The v1 → v2 migration, tested against a seeded v1 save rather than reasoned about |
| **Assumed** | The level gate (60% learned to attempt, 80% to pass) is hand-picked, not tuned against real learners. "Learned" means box 2 or higher — answered right at least once — and the app calls it that, not "mastered" |
| **Assumed** | Topic assignment for HSK 1–3 decks is keyword matching over English glosses, not a curated taxonomy. It is right often enough to be useful and wrong often enough to notice |
| **Assumed** | A character's headline reading is its earliest HSK word's. For a character that is two words at the same level (地 de and dì, both HSK 1) "earliest" is just the list's alphabetical order; the character panel lists every reading HSK words use |
| **Assumed** | 84 HSK rows repeat a word already listed (打 dǎ at HSK 1 and HSK 5) and merge into it at the earlier level with parts of speech unioned; the 64 rows that are a different word with the same characters are cards of their own |
| **Assumed** | The ear-trainer assumes the voice reads a bare character with the card's reading. Characters two cards share are excluded; ones with other readings only in compounds (教 jiāo / 教室 jiàoshì) are not checked one by one |

## Data sources

| Source | Licence | Used for |
|---|---|---|
| [ivankra/hsk30](https://github.com/ivankra/hsk30) | MIT | Word list, character list, grammar points, traditional forms, and each word's CC-CEDICT reference |
| [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict) | **CC BY-SA 4.0** | Pinyin, English definitions, per-syllable tone numbers |
| [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) | Unihan / CJKlib derived | Character decomposition, radical, etymology |
| Noto Serif SC, Cormorant Garamond, JetBrains Mono, Inter | SIL Open Font License 1.1 | The poster's typography |

CC-CEDICT is share-alike: the dictionary data derived from it here carries the
same licence. See `LICENSE-DATA.md`.

## Data & privacy

Everything — review schedule, streak, quiz history, settings — lives in one
`localStorage` key on the device that used it. Nothing is sent anywhere; there
is no analytics, no telemetry and no remote of any kind. Settings → Your data
exports a full JSON backup and can restore or wipe it. A file that isn't an
Inkstone backup is refused without changing anything, and the state an import
replaces is kept for "Undo last import". A save that can't be read is copied
aside under its own key before anything can overwrite it, with a banner that
stays until you dismiss it. Nothing in this repo is personal.
