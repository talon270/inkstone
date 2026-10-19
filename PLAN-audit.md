# Inkstone audit — fallacies, and the plan to fix them

Written 2026-09-24, against `inkstone.html` (1,665,571 B), `build/build_data.py`,
`sw.js` and `mandarin_basics_wall_poster.html` as of commit `50f3878`. The
working tree differs from that commit only in file modes.

**Method:** line-level read of all seven script blocks in `inkstone.html`, the
generator and the service worker. Data claims were measured by running the
app's own PART 2 script in Node and the generator's own functions in Python
against `build/sources/`. Behaviour was reproduced in headless Chromium
(Playwright 1.63) with real clicks against seeded saves, the clock fixed at
2026-09-23 and the timezone set to Asia/Kolkata. The service worker was run
against a scratch copy of the site served over `http://127.0.0.1`. Each check
asserts what the README, the UI or a code comment claims. Bracketed IDs
(B1, B2 …) are failing checks; C1–C5 are controls that must pass for the harness
to be trusted, and all of them did. The harness is `repro.py` and `repro_sw.py`
in the audit session's scratchpad, not in this repo.

**Status: implemented 2026-09-24.** Everything below is kept as written — the
findings and the reasoning are the record of what was decided and why. The
backup is `inkstone.backup-20260924-014119.html`, and the poster's backup has
the same timestamp.

**Proof, same scripts on both trees.** The pre-change snapshot fails all 27
browser checks. The fixed tree passes them, along with the 5 controls; the
service-worker check goes from 2 failures to 3 passes. A checklist sweep then
found:

- zero console or page errors across all 8 sections, on a fresh and a seeded
  profile;
- a v1 save migrating onto real cards, with its streak intact;
- a genuine backup surviving Export → Reset → Import, and "Undo last import"
  restoring the state an import replaced.

**Decisions taken on the four "your call" items**, all as recommended:

| Item | Decision |
|---|---|
| A11 | An early success is practice and moves nothing; an early "Again" is still a lapse |
| A14 | New words arrive deck by deck, Sentence Essentials first |
| A16 | The review cap is enforced per day |
| A21 | The goal step is gone |

**The A1 repair migration was skipped.** Reaching the HSK 3 test takes at least
1,328 learned words, and the bug is 27 days old.

**What changed during the build, driven by measurement:**

- **A3's split produced 64 extra cards, not 66.** The upstream references
  count two of the rows as one word.
- **Upstream's references pin readings, not always the best entry to gloss
  from.** Three fixes followed:
  - A case-insensitive match glossed 干 as "surname Gan", because CC-CEDICT
    marks proper nouns with a capital, as in `[Gan1]`; comparison is now
    case-sensitive.
  - A reference to a variant-only entry now takes its gloss from the richest
    entry with the same reading.
  - Where HSK spells a word colloquially and CC-CEDICT has that spelling (血
    xiě), that entry leads.
- **A4(b) uses the character's earliest HSK word, not its most common reading
  across compounds.** Counting compounds made 了 read liǎo and 还 read huán.
- **The character panel lists every reading HSK words use.** On a study card,
  a character that reads differently in the word no longer carries the other
  reading's meaning.

**Left, measured, and stated in the README:**

- 在 still arrives on day 63, because General decks come last and there is no
  frequency data to order them by.
- 3 words keep CC-CEDICT's literary reading (出血 chūxuè where HSK teaches
  chūxiě).
- 585 rows follow CC-CEDICT's tone conventions.
- 35 glosses are only a cross-reference ("erhua variant of 好玩"); there were
  47 before.

"Fallacy" here means a claim that is false when run. It can be a promise in the
UI, a sentence in the README, or a comment explaining a decision. Each finding is
tagged **introduced** (by `50f3878`, the HSK 3.0 expansion) or **pre-existing**
(already in `inkstone.backup-20260828-134746.html`, the file the last plan was
written against).

---

## Part A — findings, ranked

### A1 · BUG (high): passing the HSK 3 test never unlocks HSK 4

`renderResult` (`inkstone.html:2206`) sets `isMastery = stage >= 3` and only
promotes when `!isMastery`. In v1, stage 3 was the top, so that was right.
`50f3878` raised `TOP_STAGE` to 7 (`:2062`) and left this line alone. At HSK 3,
4, 5 and 6 a pass is recorded in `quizzes` and the result says "Passed", but
`profile.stage` never moves. HSK 4 through 7-9 — **8,751 of the 10,961 words,
80% of the app** — can never be studied.

Reproduced [B1]: a save at HSK 3 with all 949 HSK 3 cards learned, 30 of 30
answered by clicking the correct option → stage 3 → 3, heading "Passed". The
same flow at HSK 1 and HSK 2 promotes [C1, C2].

Introduced.

**Fix:** `isMastery = stage >= TOP_STAGE`. It changes one comparison, and
`TOP_STAGE` is already defined in the same closure. A pass taken since
2026-08-28 is still sitting in `quizzes` as `{stage, passed:true}`. If any save
has one at stages 3–6, a v2→v3 migration can promote it through its recorded
passes. If none does, skip that step.

### A2 · BUG (high): importing the wrong JSON file wipes everything and says "Backup restored."

`importData` (`:854`) rejects a file only if `JSON.parse` throws. `migrate()`
(`:717`) treats anything without a `version` as a v1 save. `deepMerge(defaultState(), …)`
then fills every gap with a fresh profile and `onboarded:false`. So a Wellness
Hub backup, a `package.json` or `[]` replaces the save, and the previous state
is kept nowhere. This is the destructive-by-surprise class: months of schedule
gone, announced with a success toast.

Reproduced [B18, B19]: a save with 497 learned cards. Importing
`{"hello":"world"}` → 0 cards, onboarding restarts, toast "Backup restored."
Importing `[]` → `localStorage` now holds the literal string `[]`.

Pre-existing — v1's `importData` is identical.

**Fix:** before touching `STATE`, refuse anything that is not shaped like an
Inkstone save: `isObj(data) && isObj(data.srs) && isObj(data.srs.cards) && isObj(data.profile)`.
Show an inline "That file isn't an Inkstone backup — nothing was changed."
Every v1 and v2 save carries all three (checked against v1's `defaultState`).
This is the smallest fix because it guards the one entry point and leaves
`migrate` permissive for real saves. Worth adding in the same change: copy the
state being replaced to `inkstone.state.pre-import` first, so a valid but
unwanted import can be undone.

### A3 · BUG (medium): 66 HSK entries were merged into a card that teaches a different word

`clean_headword` (`build/build_data.py:369`) strips HSK's own homograph markers
(`称1` → `称`). `build_words` then merges rows by bare hanzi (`:396`), keeping
the earliest row's reading and unioning the parts of speech. 138 headwords have
more than one row, and 148 rows are merged away. **66 of those rows are a
different word** — 17 with different syllables, 49 with a different tone — and
their reading and meaning disappear from the app:

| HSK lists | The app's only card |
|---|---|
| 干 gàn "to do" (HSK 1) | 干 gān "dry; dried food…", POS "Adj/V" |
| 还 huán "to return" (HSK 1) | 还 hái "still" |
| 地 dì "ground" (HSK 1) | 地 de "-ly" |
| 得 de, the complement particle (HSK 2); děi (HSK 4) | 得 dé "to obtain" |
| 长 zhǎng "to grow" (HSK 2) | 长 cháng "long" |
| 行 háng, 重 chóng, 了 liǎo, 为 wéi, 只 zhī (HSK 3) | the other reading |

The README's assumptions row — "148 headwords appear at more than one HSK level;
they are merged into one card at the earlier level" — is wrong three ways. There
are 138 headwords, not 148. 48 of them have at least two rows at the same level.
And 66 merged rows are different words, not one word listed twice. The poster
teaches 得 as *de* in its 的/地/得 section; Inkstone's 得 card says *dé*.

The reading matcher fails the same way on single rows. `pick_entry` (`:245`)
cannot match HSK pinyin that carries a usage annotation, and it breaks toneless
ties by sense count:

- **子** is listed in HSK 1 as the noun suffix `zi (zhuōzi)`. It ships as zǐ
  "son; child; seed; egg".
- **起来** is listed in HSK 1 as qǐlái "to get up". It ships as *qilai*, with
  two neutral tones, glossed "(after a verb) indicating the beginning and
  continuation of an action".

The README's "The right reading, not the first one" section credits this
matcher with getting readings right.

Separately, the README says pinyin comes "from the published HSK 3.0 lists" and
rates that row **Solid**. It comes from CC-CEDICT whenever an entry exists: 540
cards differ from their HSK row in tone (不客气 *bù kèqì* → *bùkèqi*) and 21 in
syllables.

Measured by running the generator's own `clean_headword` against `hsk30.csv` and
diffing with the shipped `HSK_WORDS`.

Introduced.

**Fix:** `hsk30.csv` already has a `CEDICT` column that names the exact entry for
11,062 of 11,092 rows. 干 maps to `[gan1]` and `[gan4]`, 得 to `[de2]`, `[de5]`
and `[dei3]`, and 子 to `[zi5]`. Match on that column instead of `pick_entry`,
and merge two rows only when their references agree. Give each extra reading
its own card id (`还·huán`) and keep the bare-hanzi id for the first reading.
That way no existing schedule changes key, so no migration is needed; the new
cards simply appear. It does need `CARDS` keyed by `card.id` rather than
`card.hz`, in PART 2 and in `openWord`. This is the smallest correct fix because
it uses a mapping upstream already made instead of a better guess. Correct the
README's pinyin row in the same change.

### A4 · BUG (medium): study cards teach the wrong reading for common characters

The fault is in two layers.

1. `build_chars` picks each character's reading by CC-CEDICT sense count, with
   no hint (`build_data.py:479`). The README admits one case (长 → zhǎng). The
   same rule gives 么 *má*, 什 *shí*, 那 *nuó* "(archaic) many", 南 *nā* and
   没 *mò*. Thirteen HSK characters show a reading that none of their own three
   or more HSK words uses.
2. `lib.charCard` (`inkstone.html:2286`) draws the "How to read it · character
   by character" panel on every revealed study card. It prints `CHARS[ch].p`,
   the character's standalone reading. The syllable the word actually uses is
   sitting unused in `card.py[i]`.

Result: **308 words show a character reading on their own card that the word
does not use**, 37 of them in HSK 1–2. 什么 shows 什 *shí*, 么 *má*; 没有 shows
没 *mò*; every 那 word shows *nuó*; 银行 shows 行 *xíng*; 音乐 shows 乐 *lè*;
睡觉 shows 觉 *jué*. The tone colour on each character follows the wrong
reading too, in the one place the README says colour *is* the information.

The same data leaks further:

- Of the poster's 40 frequency characters, the Inkstone panel they link to
  contradicts the poster on 5: 了 *liǎo*, 子 *zǐ*, 那 *nuó*, 得 *dé* and 为 *wéi*.
- The tone ear-trainer (which reads word cards) and the Dictionary tile (which
  reads character entries) disagree on 60 characters, for example 干 gān vs gàn
  and 教 jiāo vs jiào.

Reproduced [B16]: the revealed 银行 card shows ruby *yín háng* over a character
panel reading 行=*xíng*; 什么 shows *shén me* over 什=*shí*, 么=*má*.

Introduced.

**Fix, part (a):** `charCard` takes the card and uses `card.py[i]` and
`card.tone[i]` whenever the syllables align with the characters. That is about
three lines, and it fixes all 308 study cards.

**Fix, part (b):** in the generator, set a character's reading to the most
common reading across the HSK words that contain it (aligned by position). Fall
back to sense count only for characters that appear in no word. This fixes the
Dictionary tiles, the poster's link targets and the ear-trainer contradiction.

### A5 · BUG (medium): the daily new-card cap stops working between midnight and 05:30 IST

`newIntroducedToday` (`:1153`) compares `introISO.slice(0,10)`, a **UTC** date
from `toISOString()`, with `today()`, a **local** date. From 00:00 to 05:29 IST
the UTC date is still yesterday, so nothing studied in that window counts
against today's cap. A study session after midnight is realistic for you, and
it gets an unlimited supply of new cards. The cards also don't count against the
next morning's quota.

Reproduced: at 01:00 IST [B5], 8 new cards studied, then 8 more offered the
same night. `introISO` was stored as `2026-09-22T19:30:00.000Z`. At 10:00 IST
[C3], the same flow offers 0 more.

Pre-existing. It is the same class `context.md` warns about for Wellness Hub.

**Fix:** `lib.dayKey(new Date(c[k].introISO)) === t`. I grepped for the class:
this is the only UTC-to-local comparison. `streak.lastISO` stores a local date
string despite its name, and `daysBetween` is only ever fed local dates.

### A6 · BUG (medium): the completion window assumes you study every calendar day

`paceStats` (`:1571`) averages `newLearned` over *logged* days only. `when()`
(`:1592`) then adds remaining ÷ that mean as *calendar* days. Anyone who skips
days gets a projection that is too early by exactly the ratio of calendar days
to study days. A disciplined learner logs exactly `newPerDay` on every study
day, which makes the SD 0 and collapses the "window" to a single month — a date
wearing a window's label.

Reproduced [B7]: 5 study days of 8 words in the last 30. The app says "HSK 1
complete by roughly November 2026 — 514 words to go at 8.0 new/day". The logged
pace is 40 words in 30 days = 1.33/day, which is about 386 days, around October
2027. The window is one month wide.

Introduced (the horizon is new in `50f3878`).

**Fix:** build the 30-calendar-day series with zeros for unlogged days, then take
the mean and SD over that. Keep `MIN_SAMPLES` counting study days. The code stays
the same except for the denominator, and the zeros give the window a real width.

### A7 · BUG (medium): English-front (production) cards speak the answer

`renderCard` (`:1395`) autoplays `card.hz` on every unrevealed front and never
checks `frontMode`. In "English (production)" mode the prompt is the English and
the task is to say the Mandarin. The app says it first.

Reproduced [B6]: the front shows "hello"; before reveal, the speech queue
already holds `你好`.

Pre-existing.

**Fix:** add `front !== "en"` to the autoplay condition.

### A8 · BUG (medium): the service worker can pin an installed copy to an old version, and its comment says it can't

`sw.js:4–7` says: "Forgetting to bump it just means one extra visit before an
update shows (the browser re-checks this file, byte for byte, on every
navigation), never a stuck app." The fetch handler is cache-first for everything
(`:62`). If `sw.js` is byte-identical, the browser's re-check finds nothing to
install, so every visit is served the cached `inkstone.html` forever. That is
exactly a stuck app.

The bump alone is not enough either. `cache.addAll(SHELL)` (`:44`) fetches
through the HTTP cache, and GitHub Pages serves `Cache-Control: max-age=600`.
If the browser fetched the page less than ten minutes before a deploy, the new
worker precaches the *old* HTML under the *new* cache name. That copy stays until
the next bump.

Reproduced against a scratch copy of the site on `127.0.0.1`:

- [B22] An edit deployed without a bump, served with `no-cache`: all three
  following visits still show the old title.
- [C5] The same edit plus a bump: the edit shows on the next visit.
- [B23] Edit plus bump, served with `max-age=600`: `inkstone-v3` is installed,
  and three visits later it still serves the old title.

Pre-existing (`977aa8e`). It never shows on `file://`, where the worker doesn't
register, so the hosted install is the only place it happens — and the fixes in
this plan have to reach that install.

**Fix:** precache with `new Request(url, {cache: "reload"})` so install never
reads the HTTP cache. Serve pages stale-while-revalidate: answer from the cache,
fetch in the background, update the cache. That is about six lines, and it makes
"one extra visit" true even when a bump is forgotten. If you would rather keep
strict cache-first, correct the comment instead: a forgotten bump leaves every
installed copy on the old version until the next bump.

### A9 · INCONSISTENCY (medium): the level test excludes the cards you are getting wrong

The README and the comment at `:2128` say sampling is "weighted toward the ones
you have been getting wrong". The example they give is that a box-1 card with
three lapses is drawn "about eight times as often as a clean box-7 card".
`knownPool` (`:2074`) admits only `isLearned` cards, meaning box ≥ 2. "Again"
sends a card to box 1, so the cards you are currently failing have a probability
of **zero**. The quoted ratio is also off: `(8 − box) + lapses` gives 10 vs 1,
which is 10×, and that weight is linear in box, not inverse. The Test view says
questions come "from words you have already learned at this level" (`:2105`);
the pool is `c.stage <= maxStage`, which includes every lower level.

Reproduced:

- [B4]: 60 box-1 cards with 3 lapses among 369 cards. 0 of 30 questions came
  from them, where the README's weighting predicts about 20.
- [B2]: HSK 3 test, with HSK 1–2 at box 5 and HSK 3 at box 2. 15 of 30
  questions were HSK 1–2 words.

The pool logic is pre-existing; the claims about it are introduced.

**Fix:** for a level test, use `c.stage === stage && SRS.introduced(c.id)`. Keep
`<=` only for the HSK 7-9 mastery quiz, and correct the README ratio.

### A10 · DESIGN RISK (medium): with no Chinese voice, a third of the level test is unanswerable

`TTS.supported` is just `"speechSynthesis" in window`. `TTS.hasVoice()` (`:659`)
exists and is never called, so every third question is a listen question
whatever voices the device has (`:2155`).

Reproduced [B3]: Chromium with `speechSynthesis` and 0 voices. The test still
serves 10 listen questions out of 30 and warns about nothing. A learner who knows
every word and guesses the 10 silent ones at 25% has an expected score of 75%,
below the 80% pass mark, and passes 22% of the time (P[X ≥ 4] for
Bin(10, 0.25)).

**Unconfirmed:** which real devices ship with no zh voice. Chrome's "Google 普通话"
voice is a network voice, which may matter offline, but I did not test that.

Pre-existing.

**Fix:** include listen questions only when `TTS.hasVoice()`, and say so in the
Test view when it is false.

### A11 · DESIGN RISK (medium): "Study ahead" moves a card up the whole ladder in one sitting

`grade()` (`:1201`) doesn't know a review is early. A Good on a card due tomorrow
promotes it as if the full interval had passed, and "Study ahead anyway"
(`:1303`) can be pressed again straight away. `studyStartDeck` (`:1430`) grades
the same way. It also ignores the daily new-card cap, and its comment,
"prioritise: due/known first then new", describes a sort that is not there.

Reproduced [B8]: 10 cards introduced today at box 2. After five study-ahead
passes, all 10 are in box 7, due 2026-12-07. In ten minutes the fixed ladder the
README calls **Solid** reached its top rung, and every one of them now counts as
"mastered" for the gate (A13).

Pre-existing.

**Fix (your call):** an early review leaves box and due untouched and is logged
as practice. Anki-style partial credit is the alternative, but it is more code
for a feature you may not want.

### A12 · INCONSISTENCY (medium): onboarding describes a curriculum that no longer exists

The last onboarding step (`:1525–1529`) still carries v1's copy. It says
"Foundation decks … covering greetings, the essential glue words, pronouns,
numbers, family, questions and time." It also says "Clear the Foundation and
pass the Stage Test to unlock Builder decks (food, verbs, places, adjectives)
and then Survival Phrases."

In v2 none of that holds. There are no Foundation or Builder decks. HSK 1
already contains Food, Verbs, Places and Adjectives. Survival Phrases is the
first deck and is open from the start. The test is called the Level Test. The
pace step (`:1505`) says "Reviews are automatic and unlimited", and Settings has
a "Review cap / day".

Reproduced [B9]: the full sentence above renders, and the Survival deck is not
locked after onboarding.

Made false by `50f3878`: the v1 copy was true until the curriculum changed
under it.

**Fix:** rewrite those three sentences.

### A13 · INCONSISTENCY (medium): "mastered" means "answered Good once"

`isLearned` (`:1145`) is box ≥ 2: one Good, a 1-day interval. The UI calls that
"mastered" in several places: the Dashboard ("N of M unlocked words mastered",
`:1641`), the deck cards and deck list, and the gate ("Master at least N words
(60%)"). Only Progress names it honestly, as "mastered (box 2+)" (`:1987`). With
A11, "mastered" is reachable in minutes.

Pre-existing naming.

**Fix:** call it "learned" everywhere, with "(box 2+)" where there is room. That
is your own rule: name the metric for what it measures. Whether the gate should
ask for more than box 2 is a separate decision (see Out of scope).

### A14 · INCONSISTENCY (medium): new words arrive alphabetically, not in curriculum or frequency order

`newPool` (`:1160`) says "in curriculum order". It returns `CARD_LIST` order,
which the generator sorts by `(level, ID)` (`build_data.py:415`). `ID` is the
official list's alphabetical pinyin order. At stage 1, after the 17 survival
phrases, the first new cards are 爱 爱好 八 爸爸 吧 白 白天 百 班 半. At 8 a
day:

| Word | Arrives on day |
|---|---|
| 你 | 36 |
| 是 | 44 |
| 他 | 46 |
| 我 | 50 |
| 有 | 57 |
| 在 | 59 |
| 这 | 60 |

The README and the Decks view (`:1693`) both say levels 4+ are "numbered sets of
50 in frequency order". `hsk30.csv` has no frequency column. HSK 4 "Set 1" is
āyí, ǎi, ǎixiǎo, àiguó … bùyàojǐn, bùzàihu: the a–b words.

Measured with the app's own `newPool` rule against its own `CARD_LIST`.

Introduced.

**Fix:** drop "frequency order" from the README and the Decks copy, since no data
backs it. Then introduce new cards deck by deck in `DECKS` order, with Sentence
Essentials first. The deck order is your call; this is the smallest change that
makes "curriculum order" true.

### A15 · INCONSISTENCY (medium): "curated" does not mean what the README and the Decks badge say

The PART 2 header (`:982`) defines curated: "a hand-written example sentence
exists". All 17 survival phrases are `prov:"curated"` (`:1038`), but only 2 have
an example. Of the 64 curated cards, 49 have one. The Decks badge (`:1716`)
counts `prov`, so Survival Phrases advertises "17 with examples" [B10]. The
README and the commit message say "64 are curated — hand-written example
sentence, tuned gloss". The card itself is honest: those 15 render "No example
sentence for this one yet."

Introduced.

**Fix:** count `c.ex` for the badge. Update the numbers: 49 cards with an
example sentence, plus 15 hand-written phrases without one.

### A16 · INCONSISTENCY (medium): the "Review cap / day" is per session, and the start screen ignores it

`buildSession` (`:1237`) slices the due list to the cap once per session and
never looks at what was already reviewed today. The start screen (`:1322`)
promises "You'll see N cards" using the uncapped due count.

Reproduced:

- [B11]: 50 due with the cap at 20. The screen promises 58 cards (50 reviews),
  and the session holds 28.
- [B12]: two sessions logged 40 reviews on one day with the cap at 20.

Pre-existing.

**Fix (your call):** enforce the cap per day, as the label promises, using
`reviews.slice(0, max(0, cap − todayLog().reviewed))`. Show `min(due, capLeft)`
on the start screen. Otherwise, rename the setting "per session".

### A17 · DESIGN RISK (medium): an unreadable save is silently replaced

`load()` (`:751`) handles any parse or migrate failure by logging
`console.warn`, starting fresh and showing onboarding. Nothing tells the user,
and the first save after onboarding overwrites the unreadable data for good.
The trigger is rare: storage corruption, or a future migration that throws. The
consequence is your worst failure class.

Reproduced [B20]: a truncated save leads to onboarding with no message. After
onboarding, the stored value is a fresh state and the original bytes are gone.

Pre-existing.

**Fix:** before starting fresh, copy the raw string to
`inkstone.state.v1.unreadable-<ISO>` and show a persistent banner that points at
Export.

### Low severity — claim vs. what it does

| # | Label | Claim | What actually happens | Fix |
|---|---|---|---|---|
| A18 | COSMETIC (low) | Character panel: "Appears in N words" (`:2502`) | N is counted after `.slice(0,12)`. The panel says "Appears in 12 words" for 人, which is in 142 [B15]; 大 is in 112, 学 in 57. | Count before slicing; "(showing 12)" |
| A19 | COSMETIC (low) | Dictionary browse: "Characters introduced at HSK 1 · 300" (`:2391`) | Renders 240 tiles at every level 1–6 [B13]; search already says "(showing 120)" | Same wording as search |
| A20 | INCONSISTENCY (low) | README: "radical breakdowns for every character" | `dec` (⿰口巴) and `rad` ship for all 3,000 characters — 54 KB — and nothing reads them. Under "Why it looks like this" the panel shows the Make Me a Hanzi hint, which for pictophonetic characters is just the meaning component: 吧 → "mouth", 百 → "one". 194 characters render an empty section. Character `prov` is never read either. | Show "⿰口巴 · radical 口"; prefix imported hints with their source |
| A21 | INCONSISTENCY (low) | Onboarding goal step: "This tailors the tone of your start" (`:1497`) | `profile.goal` is written and read nowhere. Travel and Business onboardings give an identical first card [B21] | Drop the step, or have it pick a default — your call |
| A22 | INCONSISTENCY (low) | Settings toast: "Settings saved." | New cards/day 50 is out of range and silently discarded; the field reopens as 8 [B17] | Inline error under the field |
| A23 | COSMETIC (low) | Dictionary hint: search "by pinyin (ai or ài)" | "nihao" finds 你好 [C4]; "ni hao" and "nǐ hǎo" find nothing [B14] | Strip spaces and apostrophes from the pinyin query |
| A24 | COSMETIC (low) | `split_marked_pinyin`: falls back to one block "rather than mis-aligning" | A wrong split with the right count passes: 见过 (HSK 2) ships as *jiàng·uo*, 难以想象 as *nán·yǐ·-xiǎng·xiàng*, and 这时候 displays the raw `zhè shíhou\|zhè shí` | No vowel-initial syllable after the first; split HSK's `\|` alternates first |
| A25 | COSMETIC (low) | README: "theme accents may not collide with [tone colours]" | Every palette's primary sits within 14° of a tone hue: Azure vs tone 4 is 1°, Cinnabar vs tone 1 is 3°, Imperial vs tone 2 is 6°, Jade vs tone 3 is 14°. Cinnabar's primary is the exact `--danger` hex. What the code actually guarantees is narrower: correct and wrong keep the same colours in every palette | Correct the sentence to the narrower guarantee |
| A26 | NOISE (low) | Numbers in the docs | See below | One pass over the README |

A26, the numbers:

| Where | Says | Measured |
|---|---|---|
| README (fonts) | subset to 333 characters | 409 characters, 237 of them hanzi |
| README (fonts) | Noto Serif SC, six weights: 234 KB | 309 KB |
| README (fonts) | sixteen faces: 376 KB | 452 KB |
| README, `build_data.py:577` | full Noto Serif SC is "eight times the size of the entire app" | 25.1 MB vs 2.41 MB = 10.4× |
| README | 148 headwords at more than one level | 138 headwords (148 rows), 48 duplicated at the same level |
| `build_data.py:383` | 126 headwords | 138 |
| README, `:2131` | box-1 + 3 lapses ≈ 8× a clean box-7 card | 10×, and never drawn (A9) |
| README | HSK 7-9 holds 5,636 words | 5,602 cards (5,636 is the row count before merging) |
| README, `index.html`, Decks view | nine levels | seven stages; the app merges 7-9 deliberately (`:1014`) |
| Decks comment (`:1681`) | 221 decks | 248 |
| `build/requirements.txt` | `brotli==1.1.0` | the build venv has 1.2.0 |

Also: `git status` lists 37 modified files. Every one is a file-mode change
(644 → 755) left by the sync, with zero content diff.
`git config core.fileMode false` clears them.

### Checked and not a problem

- **Homophone distractors in Listen and in the test's listen questions:**
  0.0–0.1% of questions, over 40,000 simulated with the app's own option rules.
  Dropped.
- **Poster fonts:** all 237 hanzi the poster prints are in every committed
  subset.
- **Survival phrases shadowing HSK headwords:** none. All 248 deck counts match
  their cards.
- **Manifest shortcuts `#study` and `#read`:** handled by `openFromHash`.
- **README claims that hold:** the Leitner intervals; "Hard on box 1–2 returns
  today"; 20.3% / 67.8% General at HSK 1 / 3; 3.8 years (10,961 / 8 / 365 =
  3.75); 6,322 traditional forms; 28 unglossed; 10,961 cards, 248 decks.
- **Page errors:** 0 across every reproduction run.

---

## Part B — the build

Each step ships on its own and leaves the app working. Steps 1–9 are independent
of each other and of the generator.

0. **Backup.** Timestamped copy of `inkstone.html`. Every step that changes a
   shipped file also bumps `CACHE_NAME` in `sw.js`. A8 is why: without the bump,
   installed copies never see the fix.
1. **A1** — one comparison, plus the optional repair if a save has a stuck pass.
2. **A2** — import shape guard, plus the pre-import copy.
3. **A5** — the UTC one-liner.
4. **A7** — the autoplay condition.
5. **A4(a)** — `charCard` reads the word's own syllables.
6. **A9 + A10** — level-test pool is this level's introduced cards; listen
   questions only with a zh voice.
7. **A6** — the horizon's calendar-day denominator.
8. **A8** — reload-mode precache, and stale-while-revalidate for pages (or the
   corrected comment).
9. **A17** — keep the unreadable save, and show a banner.
10. **Copy and counts in one pass** — A12, A13 ("mastered" → "learned"), A15,
    A18, A19, A22, A23.
11. **Decisions needed from you first** — A11 (early reviews don't move
    cards?), A16 (cap per day, or relabel per session?), A14 (introduce by deck,
    with Sentence Essentials first?), A21 (drop the goal step, or make it pick a
    default?).
12. **Generator** — A3 (upstream `CEDICT` column, one card per reading, `CARDS`
    keyed by id), A4(b) (character readings from HSK words), A24 (splitter).
    Regenerate, then re-measure every number the README quotes, and fix the
    README (A3's pinyin row, A20, A25, A26). This is the only step that adds card
    ids. No migration is needed because existing keys keep their meaning, but
    seed an old save anyway and diff every schedule field.

**Verification:** re-run `repro.py` and `repro_sw.py` after each step. Every
B-line should flip to PASS while C1–C5 stay PASS. Then run the standing
checklist: an old-schema seeded save, the export → import round trip, and zero
console errors on a fresh and a seeded profile.

## Out of scope

- **A word-frequency source for new-card order.** `hsk30.csv` has none, and
  adding one means a new dataset with its own licence.
- **Whether 60% / 80% are the right gate thresholds, or whether "learned" should
  need more than box 2.** The README already marks the thresholds as assumed.
- **A light theme for the app.** The app is dark-only. That is a gap in your
  house style, not a false claim, so it is not listed as a finding.
- **The poster's grammar prose.** It was not proofread line by line; only its 40
  character links and their readings were checked.
- **Performance at HSK 7-9 scale.** The Dashboard and Decks views filter all
  10,961 cards once per deck. Not measured.
- **The build venv.** Its `python` symlinks broke in the move into
  `SyncedWork`. That is environment, and the README's `python3 -m venv` step
  recreates it.
