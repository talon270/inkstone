# Inkstone

A spaced-repetition Mandarin tutor that runs entirely in the browser — no
account, no backend, no server round-trip after the page loads. 147 words
across 12 decks (Foundation → Builder → Conversational), each with hanzi,
tone-colored pinyin, an example sentence, and — for every character that
appears — a radical-level breakdown of why it's shaped the way it is.
Progress, streaks and review scheduling live in `localStorage` on the
device that studied them.

## Run it

Open `inkstone.html` directly — `file://` works, no build step, no server.
`chart.umd.min.js` must sit in the same folder (it's the vendored Chart.js
build the Progress view's graphs use). Hosted copy:
**https://talon270.github.io/inkstone/**

The hosted copy installs — Chrome/Edge will offer "Install," Safari on iOS
uses Share → Add to Home Screen — and works with no connection afterward.
`sw.js` precaches the whole app on first visit; `file://` skips this
entirely (no secure context for a service worker) and just runs as before.

## Views

| View | What it does |
|---|---|
| Dashboard | Today's due/new counts, streak, stage progress, a jump-back-into-a-deck panel |
| Study | The spaced-repetition session — reveal, grade Again/Hard/Good/Easy |
| Decks | Browse all 12 decks; grayed out until their stage unlocks |
| Read | Every character encountered, searchable, each with a radical breakdown and the words it appears in |
| Tones | The four-tone reference plus an ear-training quiz |
| Listen | Hear a word, pick its meaning from four options |
| Progress | Vocabulary-growth and reviews-per-day charts, a 12-week study calendar, per-deck mastery bars |
| Test | The stage-gate quiz — pass at 80% to unlock the next stage's decks |

## The things most flashcard apps get wrong

**A card that's due today doesn't disappear until it's actually reviewed.**
Grading "Hard" on a card still in Leitner box 1 or 2 sets its next review to
today, same as "Again" — so it gets reinserted a few cards ahead in the
*same* session instead of vanishing into a queue you can't see until you
start a new one. A due-count that lies about being caught up is worse than
no due-count at all.

**Deck unlocking is one fact, not two.** Which decks feed new words into
Study is computed from `profile.stage` at read time — it isn't a separate
stored list that has to be kept in sync by hand every place stage changes.
Two copies of the same fact drift; one doesn't.

**Tone colors are fixed; theme accents are not allowed to collide with
them.** Tone identification is the one place in this app where color *is*
the information, so "correct" and "incorrect" always render as the same
green/red regardless of which of the four palettes (Cinnabar, Jade, Azure,
Imperial) is active — never reused from the theme's own accent color.

**Nothing after the first load needs the internet.** Chart.js is vendored
locally rather than pulled from a CDN, and the hosted copy precaches the
whole app shell in a service worker — verified by registering it, cutting
the network entirely, and reloading: same title, same app, Chart.js still
defined, zero console errors.

## What's assumed vs. what's solid

| | |
|---|---|
| **Solid** | Tone-per-syllable coloring (validated against all 147 entries; the 4 erhua words — 哪儿, 这儿, 那儿, 厕所在哪儿 — correctly fall back to one combined pinyin block instead of a broken per-character split) |
| **Solid** | Leitner intervals (0, 1, 3, 7, 16, 35, 75 days) — a fixed schedule, not adaptive per-card difficulty |
| **Assumed** | The stage-test gate (60% mastery to attempt, 80% to pass) is a hand-picked threshold, not tuned against real learners |
| **Assumed** | Word list and radical breakdowns are hand-curated for a travel/heritage starting point, not sourced from an HSK syllabus |

## Data & privacy

Everything — review schedule, streak, quiz history, settings — lives in one
`localStorage` key on the device that used it. Nothing is sent anywhere.
Settings → Your data exports a full JSON backup and can restore or wipe it.
Nothing in this repo is personal; the two files it publishes are the app and
its one vendored dependency.
