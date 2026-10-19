"""INKSTONE · DATA GENERATOR

Turns five upstream reference files into the two data blocks that live inside
`inkstone.html`, and into the subset webfonts the wall poster needs.

  · HSK 3.0 word list (11,092 rows) -> simplified, traditional, POS, level, and
                                       the CC-CEDICT entry upstream matched each row to
  · HSK 3.0 character list (3,000)  -> level, traditional, frequency rank
  · CC-CEDICT (124,974 entries)     -> English glosses and per-syllable tone numbers
  · Make Me a Hanzi (9,574 chars)   -> decomposition, radical, etymology hint
  · HSK 3.0 grammar points (624)    -> the poster's grammar sections

Output is injected between marker comments in `inkstone.html`; the file stays a
single self-contained document that opens over file:// with no server. Nothing
here runs at page load — this is a build-time step whose product is committed.

A level here means "this word is in HSK 3.0 band N", which is a published
standard, not a judgement about how hard the word is.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build" / "sources"
INKSTONE = ROOT / "inkstone.html"
POSTER = ROOT / "mandarin_basics_wall_poster.html"

# Marker pair the generated block is written between. Everything outside the
# markers is hand-written and must survive a regeneration untouched.
WORDS_BEGIN = "/* ==== GENERATED · HSK WORDS · do not edit by hand ==== */"
WORDS_END = "/* ==== END GENERATED · HSK WORDS ==== */"
CHARS_BEGIN = "/* ==== GENERATED · HSK CHARACTERS · do not edit by hand ==== */"
CHARS_END = "/* ==== END GENERATED · HSK CHARACTERS ==== */"

# CC-CEDICT glosses run long — 爱 carries five senses. Cards show this many;
# the Dictionary view shows the whole entry. Grading recall against a
# five-clause definition is a reading test, not a recall test.
CARD_SENSES = 3
DICT_SENSES = 6

TONE_MARKS = {
    "a": "āáǎà", "e": "ēéěè", "i": "īíǐì",
    "o": "ōóǒò", "u": "ūúǔù", "ü": "ǖǘǚǜ",
}

# Topical decks for HSK 1-3, matched on the English gloss and the word itself.
# Levels 4-9 chunk numerically instead: by then the work is consolidation, and
# abstract vocabulary resists topical grouping. Order matters — the first rule
# that matches wins, so the specific buckets are listed before the broad ones.
TOPIC_RULES = [
    ("greet", "Greetings & Courtesy", "问候", "好",
     ["hello", "goodbye", "thank", "sorry", "welcome", "please", "excuse me",
      "good morning", "good night", "you're welcome", "no problem", "greet"],
     ["你好", "您好", "谢谢", "再见", "对不起", "没关系", "欢迎", "请", "请问", "不客气",
      "早上好", "晚安", "拜拜", "劳驾", "打扰"]),
    ("num", "Numbers & Counting", "数字", "数",
     ["number", "measure word", "how many", "count", "hundred", "thousand",
      "million", "zero", "half", "percent", "ordinal"],
     list("零一二三四五六七八九十百千万亿两") + ["个", "些", "第一", "多少", "几"]),
    ("time", "Time & Dates", "时间", "天",
     ["today", "tomorrow", "yesterday", "morning", "afternoon", "evening",
      "night", "o'clock", "minute", "hour", "week", "month", "year", "day",
      "date", "season", "spring", "summer", "autumn", "winter", "clock",
      "moment", "period of time", "now", "past", "future", "early", "late"],
     ["今天", "明天", "昨天", "现在", "星期", "月", "年", "点", "分钟", "小时", "时候"]),
    ("fam", "Family & People", "家庭", "家",
     ["mother", "father", "mom", "dad", "son", "daughter", "brother", "sister",
      "grandmother", "grandfather", "wife", "husband", "family", "child",
      "parent", "aunt", "uncle", "cousin", "relative", "baby", "friend",
      "classmate", "colleague", "neighbour", "neighbor"],
     ["妈妈", "爸爸", "哥哥", "姐姐", "弟弟", "妹妹", "儿子", "女儿", "家", "朋友"]),
    ("food", "Food & Drink", "饮食", "吃",
     ["eat", "drink", "food", "rice", "noodle", "tea", "coffee", "water",
      "meat", "fish", "vegetable", "fruit", "apple", "egg", "bread", "soup",
      "sugar", "salt", "restaurant", "menu", "hungry", "thirsty", "taste",
      "delicious", "cook", "breakfast", "lunch", "dinner", "beer", "wine",
      "milk", "cake", "dish"],
     ["吃", "喝", "饭", "菜", "茶", "水", "面条", "米饭", "咖啡", "餐厅"]),
    ("body", "Body & Health", "身体", "身",
     ["body", "head", "hand", "foot", "eye", "ear", "nose", "mouth", "tooth",
      "hair", "heart", "blood", "bone", "skin", "leg", "arm", "face",
      "ill", "sick", "illness", "disease", "doctor", "hospital", "medicine",
      "pain", "hurt", "healthy", "health", "tired", "sleep", "rest"],
     ["身体", "头", "手", "脚", "眼睛", "耳朵", "医生", "医院", "药", "病"]),
    ("place", "Places & Directions", "地点", "在",
     ["place", "city", "country", "school", "shop", "store", "market",
      "station", "airport", "hotel", "bank", "office", "street", "road",
      "room", "home", "here", "there", "where", "north", "south", "east",
      "west", "left", "right", "front", "behind", "inside", "outside",
      "above", "below", "near", "far", "map", "address", "direction"],
     ["中国", "学校", "商店", "医院", "家", "这儿", "那儿", "哪儿", "上", "下", "里", "外"]),
    ("travel", "Travel & Transport", "交通", "走",
     ["travel", "trip", "car", "bus", "train", "plane", "bicycle", "taxi",
      "boat", "ship", "ticket", "drive", "ride", "walk", "arrive", "depart",
      "luggage", "passport", "visa", "tour", "journey", "subway", "metro"],
     ["车", "火车", "飞机", "自行车", "出租车", "机票", "旅行", "地铁"]),
    ("work", "Work & Study", "工作", "学",
     ["work", "job", "study", "learn", "teach", "teacher", "student",
      "school", "class", "lesson", "exam", "test", "homework", "book",
      "read", "write", "pen", "paper", "office", "company", "boss",
      "employee", "salary", "meeting", "university", "college", "degree",
      "research", "science", "knowledge", "education"],
     ["工作", "学习", "老师", "学生", "书", "写", "读", "考试", "公司", "上班"]),
    ("home", "Home & Objects", "居家", "屋",
     ["bed", "chair", "table", "desk", "door", "window", "wall", "floor",
      "house", "building", "apartment", "flat", "furniture", "lamp", "light",
      "computer", "television", "tv", "telephone", "phone", "camera", "radio",
      "clothes", "shirt", "trousers", "shoes", "hat", "bag", "box", "key",
      "cup", "glass", "bowl", "plate", "bottle", "knife", "spoon", "towel",
      "thing", "stuff", "object", "tool", "machine"],
     ["床", "桌子", "椅子", "门", "窗", "房子", "电脑", "电视", "电话", "东西",
      "衣服", "杯子", "包", "钥匙", "灯"]),
    ("media", "Leisure & Media", "娱乐", "乐",
     ["song", "music", "sing", "dance", "film", "movie", "cinema", "theater",
      "theatre", "game", "play", "sport", "football", "basketball", "swim",
      "run", "holiday", "vacation", "party", "photo", "picture", "paint",
      "draw", "story", "novel", "news", "newspaper", "magazine", "television"],
     ["歌", "唱歌", "音乐", "电影", "跳舞", "运动", "游泳", "放假", "照片", "游戏"]),
    ("adj", "Adjectives & Feelings", "形容", "大",
     ["big", "small", "tall", "short", "long", "hot", "cold", "warm",
      "new", "old", "young", "good", "bad", "happy", "sad", "angry",
      "afraid", "beautiful", "pretty", "ugly", "fast", "slow", "easy",
      "difficult", "expensive", "cheap", "clean", "dirty", "busy", "free",
      "important", "interesting", "boring", "quiet", "noisy", "feeling",
      "emotion", "glad", "worried", "nervous", "proud", "lonely",
      "white", "black", "red", "blue", "green", "yellow", "colour", "color",
      "right", "wrong", "correct", "incorrect", "true", "false", "same",
      "different", "many", "much", "few", "little", "more", "less", "common",
      "usual", "often", "always", "sometimes", "strange", "strong", "weak"],
     ["大", "小", "好", "坏", "高", "矮", "长", "短", "热", "冷", "快", "慢", "高兴"]),
    ("verb", "Everyday Verbs", "动词", "做",
     ["to go", "to come", "to do", "to make", "to see", "to look", "to hear",
      "to listen", "to speak", "to say", "to give", "to take", "to buy",
      "to sell", "to open", "to close", "to sit", "to stand", "to run",
      "to wait", "to help", "to use", "to find", "to put", "to send",
      "to call", "to ask", "to answer", "to know", "to think", "to want",
      "to like", "to love", "to need", "to begin", "to finish", "to try",
      "to fly", "to wear", "to move", "to remember", "to forget", "to tell",
      "to compare", "to follow", "to return", "to divide", "to carry",
      "to change", "to choose", "to bring", "to show", "to become",
      "to stop", "to continue", "to prepare", "to decide", "to happen"],
     ["去", "来", "做", "看", "听", "说", "给", "买", "卖", "开", "关", "坐", "等"]),
    ("nature", "Nature & Weather", "自然", "天",
     ["weather", "rain", "snow", "wind", "sun", "moon", "star", "sky",
      "cloud", "mountain", "river", "sea", "ocean", "tree", "flower",
      "grass", "animal", "bird", "dog", "cat", "horse", "fish", "stone",
      "earth", "fire", "temperature", "climate", "environment"],
     ["天气", "雨", "雪", "风", "太阳", "月亮", "山", "河", "海", "树", "花", "狗", "猫"]),
    ("core", "Sentence Essentials", "基础", "是",
     ["particle", "pronoun", "conjunction", "preposition", "auxiliary",
      "used to", "indicating", "marker", "grammatical"],
     ["是", "不", "很", "也", "都", "和", "的", "了", "吗", "呢", "吧", "过", "着",
      "我", "你", "他", "她", "们", "这", "那", "哪", "谁", "什么", "怎么", "为什么"]),
]

CHUNK_SIZE = 50   # words per numbered deck
MAX_DECK = 75     # a topical bucket larger than this is split into parts

# The order decks are EMITTED in, which is the order new cards are introduced:
# the app's newPool walks DECKS front to back. TOPIC_RULES is ordered for
# matching — specific buckets before broad ones — and that put Sentence
# Essentials (是 不 我 你 的) last of fifteen, so 我 arrived on day 50.
DECK_ORDER = ["core", "greet", "num", "time", "fam", "food", "body", "place",
              "travel", "work", "home", "media", "adj", "verb", "nature"]
assert sorted(DECK_ORDER) == sorted(r[0] for r in TOPIC_RULES)


# ---------------------------------------------------------------- utilities

def numbered_to_marked(syllable: str) -> tuple[str, int]:
    """'hao3' -> ('hǎo', 3). CC-CEDICT writes tones as trailing digits."""
    m = re.match(r"^([a-zA-ZüÜ:]+)([0-5])$", syllable)
    if not m:
        return syllable, 0
    body, tone = m.group(1).lower().replace("u:", "ü").replace("v", "ü"), int(m.group(2))
    if tone in (0, 5):
        return body, 0
    # Tone mark placement: a and e always take it; in 'ou' the o does; otherwise
    # it lands on the last vowel. This is the standard rule, not an approximation.
    idx = -1
    for pref in ("a", "e"):
        if pref in body:
            idx = body.index(pref)
            break
    if idx < 0 and "ou" in body:
        idx = body.index("o")
    if idx < 0:
        for i in range(len(body) - 1, -1, -1):
            if body[i] in "aeiouü":
                idx = i
                break
    if idx < 0:
        return body, tone
    v = body[idx]
    return body[:idx] + TONE_MARKS[v][tone - 1] + body[idx + 1:], tone


def tone_of_marked(syllable: str) -> int:
    """Read the tone number back out of a diacritic-marked syllable."""
    for ch in unicodedata.normalize("NFD", syllable):
        if ch == "̄":
            return 1
        if ch == "́":
            return 2
        if ch == "̌":
            return 3
        if ch == "̀":
            return 4
    return 0


def parse_cedict(path: Path) -> dict[str, list[dict]]:
    """Simplified -> every entry for that headword.

    Taking the first entry per headword is wrong for the ~1,600 characters with
    more than one reading: CC-CEDICT's first 吧 is bā "bar (loanword)", not the
    ba particle that HSK 1 actually teaches. The HSK list gives the correct
    reading, so `pick_entry` below matches on it instead of guessing.
    """
    out: dict[str, list[dict]] = defaultdict(list)
    line_re = re.compile(r"^(\S+) (\S+) \[([^\]]*)\] /(.*)/\s*$")
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            m = line_re.match(line.rstrip("\n"))
            if not m:
                continue
            trad, simp, pin, defs = m.groups()
            syls, tones = [], []
            for raw in pin.split():
                s, t = numbered_to_marked(raw)
                syls.append(s)
                tones.append(t)
            senses = [d.strip() for d in defs.split("/") if d.strip()]
            out[simp].append({"trad": trad, "pin": pin, "syl": syls, "tone": tones, "senses": senses})
    return dict(out)


REF_RE = re.compile(r"^(.+?)\|(.+?)\[(.+?)\]$")


def parse_refs(cell: str) -> list[tuple[str, str, str]]:
    """hsk30.csv's own CEDICT column — 'TRAD|SIMP[pin1 yin1]', several joined by
    '/'. Upstream matched every row it could (11,062 of 11,092) to its CC-CEDICT
    entry. Reading that match beats re-deriving it: re-deriving by pinyin and
    sense count shipped 子 as zǐ "son" instead of the suffix zi, and 起来 as the
    after-verb complement instead of "to get up"."""
    out = []
    for part in (cell or "").split("/"):
        m = REF_RE.match(part.strip())
        if m:
            out.append((m.group(1), m.group(2), m.group(3)))
    return out


def pin_key(pin: str) -> str:
    # Case matters: CC-CEDICT capitalises a proper noun's pinyin, so [Gan1] is the
    # surname entry and [gan1] is "dry". Lower-casing matched 干 to "surname Gan".
    return re.sub(r"\s+", " ", pin.strip())


def primary_senses(e: dict) -> int:
    return sum(1 for s in e["senses"] if not DEMOTE_RE.match(s))


def entry_for_ref(cedict: dict[str, list[dict]], ref: tuple[str, str, str]) -> dict | None:
    """The entry upstream referenced — unless it is only a cross-reference.
    Upstream sometimes pins a variant-only entry (複習: "variant of 復習"), whose
    one sense would become the card's gloss. Its reading is still right, so the
    gloss comes from the richest entry with that same reading instead."""
    trad, simp, pin = ref
    same = [e for e in cedict.get(simp, []) if pin_key(e["pin"]) == pin_key(pin)]
    exact = [e for e in same if e["trad"] == trad]
    if exact and primary_senses(exact[0]) > 0:
        return exact[0]
    if same:
        return max(same, key=primary_senses)
    return None


def clean_pinyin(p: str) -> str:
    """HSK's Pinyin column annotates as well as spells: 'zi (zhuōzi)' shows the
    suffix in use, 'shéi/shuí' and 'bàba|bà' list alternates. Keep the first
    spelling and drop the annotation — left in, it defeated every match."""
    p = re.split(r"[|/]", p)[0]
    p = re.sub(r"\s*[（(][^）)]*[）)]", "", p)
    return p.strip()


def norm_pinyin(s: str) -> str:
    return re.sub(r"[^a-zü]", "", unicodedata.normalize("NFD", s.lower().replace("ü", "ü"))
                  .encode("ascii", "ignore").decode() + ("ü" if "ü" in s else ""))


def pick_entry(entries: list[dict] | None, hsk_pinyin: str) -> dict | None:
    """Choose the CC-CEDICT entry a learner means by this headword. Words use it
    only as a fallback — for the 30 rows hsk30.csv carries no CEDICT reference
    for — because matching on pinyin and sense count is exactly how 子 and 起来
    got the wrong entry (see parse_refs). Characters use it with the reading
    build_chars settles on, to fetch that reading's meaning.

    Two failure modes to avoid, both seen in the data:
      · wrong reading — CC-CEDICT's first 吧 is bā "bar (loanword)", not the
        ba particle HSK 1 teaches. The HSK pinyin settles it when supplied.
      · right reading, useless entry — 花, 白, 乐 and 和 each have a separate
        one-line "surname X" or "old variant of Y" entry that sorts first.
        Ties on reading are broken by how many real senses an entry carries.
    """
    if not entries:
        return None
    if len(entries) == 1:
        return entries[0]
    want_exact = re.sub(r"\s+", "", hsk_pinyin.lower()) if hsk_pinyin else ""
    want_bare = norm_pinyin(hsk_pinyin) if hsk_pinyin else ""

    def score(e):
        joined = "".join(e["syl"])
        if want_exact and joined == want_exact:
            m = 2
        elif want_bare and norm_pinyin(joined) == want_bare:
            m = 1
        else:
            m = 0
        primary = sum(1 for s in e["senses"] if not DEMOTE_RE.match(s))
        return (m, primary, len(e["senses"]))

    return max(entries, key=score)


# Senses CC-CEDICT lists first for editorial reasons but which are almost never
# what a learner means by the word: 花 leads with "surname Hua", 白 with
# "surname Bai". Demoted, not deleted — they stay at the end of the entry.
DEMOTE_RE = re.compile(r"^(surname\b|[A-Z][a-z]+ (ethnic group|County|City|prefecture)\b"
                       r"|abbr\. for\b|used in \b|(old )?variant of\b)", re.I)


def rank_senses(senses: list[str]) -> list[str]:
    primary = [s for s in senses if not DEMOTE_RE.match(s)]
    demoted = [s for s in senses if DEMOTE_RE.match(s)]
    return primary + demoted if primary else senses


PINYIN_VOWELS = "aeiouāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü"


def split_marked_pinyin(pinyin: str, n_chars: int) -> tuple[list[str], list[int]]:
    """Fallback syllable splitter for the rows with no CC-CEDICT entry.
    HSK's pinyin column is mostly unspaced ('àihào'), so split each space-,
    hyphen- or apostrophe-separated chunk on syllable boundaries.

    A split whose count happens to match the characters can still be wrong:
    'jiànguo' came out jiàng·uo. Within a chunk no syllable after the first may
    start with a vowel — written pinyin puts an apostrophe there — so such a part
    takes back the trailing g or n its neighbour grabbed. Annotations and
    alternates go first: 这时候 used to display the raw 'zhè shíhou|zhè shí'."""
    v = PINYIN_VOWELS
    syllable = re.compile(r"[^%s]*[%s]+(?:n(?![%s])g?|r(?![aeiou]))?" % (v, v, v))
    clean = clean_pinyin(pinyin)
    parts: list[str] = []
    for chunk in re.split(r"[\s'’\-]+", clean):
        found = [p for p in syllable.findall(chunk) if p]
        for j in range(1, len(found)):
            prev, cur = found[j - 1], found[j]
            if cur[0] in v and len(prev) > 1 and prev[-1] in "gn":
                found[j - 1], found[j] = prev[:-1], prev[-1] + cur
        parts += found
    if not parts:
        parts = [clean]
    if len(parts) != n_chars and n_chars > 0:
        # Character count is authoritative for the ruby layout; if the split
        # disagrees, fall back to one combined block rather than mis-aligning.
        return [clean], [tone_of_marked(clean)]
    return parts, [tone_of_marked(p) for p in parts]


def short_gloss(senses: list[str], limit: int = CARD_SENSES) -> str:
    """CC-CEDICT senses carry editorial notation aimed at a dictionary reader:
    'CL:副[fu4]' names a classifier, '[fu4]' cross-references a pronunciation,
    'see also X' points elsewhere. All of it is noise on a flashcard, so it is
    stripped here rather than rendered and explained in the UI."""
    keep = []
    for s in senses:
        s = re.sub(r"\s*\(see [^)]*\)", "", s)
        s = re.sub(r"\s*\((old )?variant of [^)]*\)", "", s)   # 尝: "to taste (variant of 嘗|尝)"
        s = re.sub(r"^see (also )?\S+$", "", s).strip()
        s = re.sub(r"\s*\bCL:\S+", "", s)                 # classifier note
        s = re.sub(r"\[[a-zA-Z0-9:\s]+\]", "", s)         # pinyin cross-ref
        s = re.sub(r"\s{2,}", " ", s).strip(" ,;")
        low = s.lower()
        # "also pr. [qi3lai2]", "colloquial pr. [xie3]", "Taiwan pr. [ke2]" are
        # pronunciation notes, not meanings; with the bracket stripped they would
        # reach the card as a bare "also pr."
        if not s or low.startswith("variant of") or low.startswith("old variant") \
                or re.match(r"^(\S+ )?pr\.", low) \
                or low.startswith("abbr. for") and len(senses) > 1 \
                or s in keep:                      # two referenced entries can repeat a sense
            continue
        keep.append(s)
        if len(keep) >= limit:
            break
    if not keep:
        keep = senses[:1]
    # the app splits glosses on "; ", so repeats are removed at that level too:
    # one CC-CEDICT sense can itself read "to taste; to experience"
    return "; ".join(dict.fromkeys(p for s in keep for p in s.split("; ")))


_KW_RE: dict[str, re.Pattern] = {}


def _kw_pattern(deck_id: str, keywords: list[str]) -> re.Pattern:
    """Whole-word matching. Plain substring matching put 爱好 ("interest") in
    Body & Health because "inte(rest)" contains "rest", and 杯 ("classifier")
    in Work & Study because "(class)ifier" contains "class". A topical deck
    built that way is noise wearing a topic's name."""
    if deck_id not in _KW_RE:
        alts = "|".join(re.escape(k) for k in sorted(keywords, key=len, reverse=True))
        _KW_RE[deck_id] = re.compile(r"(?<![a-z])(?:%s)(?![a-z])" % alts, re.I)
    return _KW_RE[deck_id]


def assign_topic(simp: str, gloss: str, pos: str) -> str:
    # Only the first two senses decide the topic. Sense six of a common word
    # wanders far from what the word is for, and matching on it produces a
    # deck membership no learner would predict.
    head = "; ".join(gloss.split("; ")[:2]).lower()
    for deck_id, _label, _hz, _icon, keywords, words in TOPIC_RULES:
        if simp in words:
            return deck_id
        # Multi-character seed words match as substrings on purpose: 面条 should
        # pull 条 into Food, and 自行车 into Travel. Hanzi have no ambiguity
        # problem here because they are not letters inside longer letters.
        for w in words:
            if len(w) > 1 and w in simp:
                return deck_id
    for deck_id, _label, _hz, _icon, keywords, words in TOPIC_RULES:
        if _kw_pattern(deck_id, keywords).search(head):
            return deck_id
    return ""


# ---------------------------------------------------------------- build steps

LEVEL_ORDER = {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7-9": 7}


def clean_headword(s: str) -> str:
    """The HSK list annotates some headwords rather than writing them plainly:
    '爸爸|爸' lists an alternate, '第（第二）' gives a usage example, '称1'
    disambiguates a homograph. Reduce each to the form a learner actually
    studies — first alternate, no parenthetical, no disambiguation digit."""
    s = s.split("|")[0]
    s = re.sub(r"[（(][^）)]*[）)]", "", s)
    s = re.sub(r"[0-9]+$", "", s)
    return s.strip()


def build_words(cedict: dict[str, list[dict]]) -> tuple[list, list, dict, dict]:
    """Returns (word rows, card ids, stats, extras). A card id is the hanzi,
    except for a second reading of the same characters: 还·huán beside 还."""
    rows = list(csv.DictReader((SRC / "hsk30.csv").open(encoding="utf-8")))

    # Rows merge only when they are the same word: the same headword AND the
    # same CC-CEDICT entry, as hsk30.csv's own CEDICT column records it. Merging
    # on the bare headword collapsed 66 rows that are different words — 干 gàn
    # "to do" (HSK 1) into 干 gān "dry", 得 de into 得 dé, 还 huán into 还 hái —
    # and their readings vanished from the app. A word listed twice (打 dǎ at
    # HSK 1 and HSK 5) still collapses to its earliest level, with the parts of
    # speech unioned; a different reading becomes its own card.
    groups: dict[tuple, dict] = {}
    first_group: dict[str, tuple] = {}     # headword -> its earliest group, which keeps the bare id
    merged = 0
    for r in sorted(rows, key=lambda x: (LEVEL_ORDER.get(x["Level"].strip(), 9), x["ID"])):
        simp = clean_headword(r["Simplified"])
        if not simp:
            continue
        r = dict(r)
        r["Simplified"] = simp
        r["Traditional"] = clean_headword(r["Traditional"]) or simp
        refs = parse_refs(r.get("CEDICT", ""))
        key = ((simp, refs[0][0], pin_key(refs[0][2])) if refs
               else (simp, None, norm_pinyin(clean_pinyin(r["Pinyin"]))))
        if key in groups:
            merged += 1
            g = groups[key]
            g["POS"] = "/".join(dict.fromkeys(filter(None, g["POS"].split("/") + r["POS"].split("/"))))
            g["refs"] += [x for x in refs if x not in g["refs"]]
            continue
        r["refs"] = refs
        groups[key] = r
        first_group.setdefault(simp, key)

    words, ids, stats = [], [], defaultdict(int)
    stats["rows"] = len(rows)
    stats["merged"] = merged
    unglossed = []
    used: set[str] = set()
    for key, r in groups.items():          # insertion order is (level, ID) order
        simp = r["Simplified"].strip()
        trad = r["Traditional"].strip()
        level = r["Level"].strip()
        pos = r["POS"].strip()
        entries = [e for e in (entry_for_ref(cedict, ref) for ref in r["refs"]) if e]
        hsk_py = clean_pinyin(r["Pinyin"])
        if entries and norm_pinyin("".join(entries[0]["syl"])) != norm_pinyin(hsk_py):
            # Upstream's reference and the syllabus spell the word differently:
            # 血 xiě, the colloquial reading HSK teaches, was matched to 血 xuè.
            # When CC-CEDICT has an entry spelled the way HSK spells it, it leads.
            own = pick_entry(cedict.get(simp), hsk_py)
            if own and norm_pinyin("".join(own["syl"])) == norm_pinyin(hsk_py):
                entries = [own] + [e for e in entries if e is not own]
                stats["hsk_spelling_preferred"] += 1
        if entries:
            stats["by_ref"] += 1
        else:
            if r["refs"]:
                stats["ref_not_in_cedict"] += 1
            e = pick_entry(cedict.get(simp), clean_pinyin(r["Pinyin"]))
            entries = [e] if e else []

        if entries:
            syl, tone = entries[0]["syl"], entries[0]["tone"]
            # every referenced entry contributes senses, the primary one first:
            # HSK's 起来 covers both "to get up" and the after-verb complement
            senses: list[str] = []
            for e in entries:
                senses += [s for s in rank_senses(e["senses"]) if s not in senses]
            stats["glossed"] += 1
        else:
            syl, tone = split_marked_pinyin(r["Pinyin"].strip(), len(simp))
            senses = []
            unglossed.append(simp)

        cid = simp if first_group[simp] == key else simp + "·" + "".join(syl)
        if cid in used:                     # same headword and reading, different traditional form
            cid += "·" + (trad or simp)
        used.add(cid)
        if cid != simp:
            stats["extra_readings"] += 1
        ids.append(cid)

        # The ruby renderer aligns one pinyin block per character. Where the
        # syllable count disagrees (erhua, 儿-suffixed words), collapse to one
        # block rather than render a broken split — the same rule the existing
        # 147-word set already relies on for 哪儿/这儿/那儿.
        if len(syl) != len(simp):
            syl = ["".join(syl)]
            tone = [tone[0] if tone else 0]

        # Senses are stored once, joined. The card renderer takes the first
        # CARD_SENSES; the Dictionary view shows the whole string. Storing a
        # short gloss and a long one separately duplicated ~430 KB of text.
        gloss = short_gloss(senses, DICT_SENSES) if senses else ""
        words.append([
            simp,
            trad if trad != simp else "",
            syl,
            tone,
            pos,
            level,
            gloss,
        ])
        stats["total"] += 1
    return words, ids, dict(stats), {"unglossed": unglossed}


def build_chars(cedict: dict[str, list[dict]], words: list) -> tuple[list, dict]:
    # The readings the syllabus itself gives each character, position by
    # position across every HSK word, and the readings of the character's own
    # one-character words.
    uses: dict[str, Counter] = defaultdict(Counter)
    single: dict[str, list[str]] = defaultdict(list)
    for w in words:
        chars, syl = list(w[0]), w[2]
        if len(chars) != len(syl):
            continue
        if len(chars) == 1:
            single[w[0]].append(syl[0])
        for ch, s in zip(chars, syl):
            uses[ch][s.strip()] += 1

    mm = {}
    with (SRC / "makemeahanzi-dictionary.txt").open(encoding="utf-8") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            mm[d["character"]] = d

    rows = list(csv.DictReader((SRC / "hsk30-chars.csv").open(encoding="utf-8")))
    out, stats = [], defaultdict(int)
    for r in rows:
        ch = r["Hanzi"].strip()
        trad = r["Traditional"].strip()
        d = mm.get(ch, {})
        ety = d.get("etymology") or {}

        # hsk30-chars.csv carries no pinyin column, and neither file's reading
        # order is frequency order. Picking the CC-CEDICT entry with the most
        # senses gave readings no HSK word uses — 么 má, 什 shí, 那 nuó "(archaic)
        # many", 南 nā. So a character reads the way the syllabus teaches it: as
        # its own one-character HSK word, the earliest one if there are several
        # (了 le before liǎo, 还 hái before huán — counting compounds instead made
        # them liǎo and huán); otherwise the reading its HSK words use most; sense
        # count only for characters no HSK word contains. The other readings its
        # words use travel along as `alt`.
        if single[ch]:
            want = single[ch][0]           # words are in (level, ID) order: earliest first
        elif uses[ch]:
            want = uses[ch].most_common(1)[0][0]
        else:
            want = ""
        entry = pick_entry(cedict.get(ch), want)
        if want:
            py, tone = want, tone_of_marked(want)
        elif entry and entry["syl"]:
            py, tone = entry["syl"][0], entry["tone"][0]
        else:
            pins = d.get("pinyin") or []
            py = pins[0] if pins else ""
            tone = tone_of_marked(py)
        alt = " · ".join(s for s, _ in uses[ch].most_common() if s != py)
        if want and want != (entry["syl"][0] if entry and entry["syl"] else ""):
            stats["reading_without_exact_entry"] += 1

        meaning = ""
        if entry:
            meaning = short_gloss(rank_senses(entry["senses"]), 2)
        if not meaning:
            meaning = (d.get("definition") or "").split(";")[0].strip()

        # For a sound-meaning character Make Me a Hanzi's hint is only the gloss
        # of the meaning part — 吧's whole "etymology" read "mouth". Say what each
        # part does instead: "口 (mouth) gives the meaning, 巴 the sound."
        hint = ety.get("hint") or ""
        sem, pho = ety.get("semantic"), ety.get("phonetic")
        if ety.get("type") == "pictophonetic" and sem and pho:
            hint = ("%s (%s) gives the meaning, %s the sound." % (sem, hint, pho) if hint
                    else "Meaning from %s, sound from %s." % (sem, pho))
        if hint:
            stats["hinted"] += 1

        out.append([
            ch,
            trad if trad != ch else "",
            r["Level"].strip(),
            d.get("decomposition", ""),
            d.get("radical", ""),
            hint,
            py,
            tone,
            meaning,
            r.get("Freq", "").strip(),
            alt,
        ])
        if d:
            stats["decomposed"] += 1
        stats["total"] += 1
    return out, dict(stats)


def build_decks(words: list) -> tuple[list, list[str]]:
    """Returns (deck definitions, per-word deck id) with deck order matching
    curriculum order: level ascending, then DECK_ORDER. Levels 4-9 are numbered
    chunks in the list's own alphabetical order — there is no frequency data."""
    labels = {r[0]: (r[1], r[2], r[3]) for r in TOPIC_RULES}
    order = DECK_ORDER

    by_level = defaultdict(list)
    for i, w in enumerate(words):
        by_level[w[5]].append(i)

    decks, assign = [], [""] * len(words)
    for level in ["1", "2", "3", "4", "5", "6", "7-9"]:
        idxs = by_level.get(level, [])
        if not idxs:
            continue
        if level in ("1", "2", "3"):
            buckets = defaultdict(list)
            for i in idxs:
                topic = assign_topic(words[i][0], words[i][6], words[i][4]) or "misc"
                buckets[topic].append(i)
            for topic in order + ["misc"]:
                if topic not in buckets:
                    continue
                if topic == "misc":
                    label, hz, icon = "General", "其他", "字"
                else:
                    label, hz, icon = labels[topic]
                idx = buckets[topic]
                # Topical matching degrades as vocabulary abstracts: 20% of
                # HSK 1 falls through to General, but 68% of HSK 3 does. One
                # 643-word deck is not a study unit, so any oversized bucket —
                # topical or not — is split into numbered parts.
                if len(idx) <= MAX_DECK:
                    decks.append(["L%s-%s" % (level, topic), label, hz, icon,
                                  level, len(idx)])
                    for i in idx:
                        assign[i] = "L%s-%s" % (level, topic)
                else:
                    for n, start in enumerate(range(0, len(idx), CHUNK_SIZE), 1):
                        did = "L%s-%s%02d" % (level, topic, n)
                        chunk = idx[start:start + CHUNK_SIZE]
                        decks.append([did, "%s %d" % (label, n), hz, icon,
                                      level, len(chunk)])
                        for i in chunk:
                            assign[i] = did
        else:
            for n, start in enumerate(range(0, len(idxs), CHUNK_SIZE), 1):
                did = "L%s-%02d" % (level, n)
                chunk = idxs[start:start + CHUNK_SIZE]
                decks.append([did, "Set %d" % n, "第%d组" % n, "组", level, len(chunk)])
                for i in chunk:
                    assign[i] = did
    return decks, assign


# ---------------------------------------------------------------- fonts

# The poster's four faces. Noto Serif SC ships the whole CJK set at 25 MB —
# ten times the size of the entire app — so it is subset to the characters
# the poster actually prints. The Latin faces are subset too, for the same
# reason at a smaller scale. Weights are instanced out of each variable font
# because a variable axis carries every intermediate weight nobody uses.
FONT_SPECS = [
    ("NotoSerifSC[wght].ttf", "noto-serif-sc", [300, 400, 500, 600, 700, 900], True),
    ("CormorantGaramond[wght].ttf", "cormorant-garamond", [400, 500, 600, 700], False),
    ("JetBrainsMono[wght].ttf", "jetbrains-mono", [400, 500, 600], False),
    ("Inter[opsz,wght].ttf", "inter", [400, 500, 600], False),
]

# Latin, digits, punctuation and the pinyin diacritics, always included so a
# text edit that adds a comma cannot silently lose a glyph.
BASE_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    " .,:;!?'\"()[]{}<>/\\|-–—·•…&%#@*+=~^_ˇ°′″×÷≈≠→←↑↓‹›«»“”‘’"
    "āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüĀÁǍÀĒÉĚÈĪÍǏÌŌÓǑÒŪÚǓÙǕǗǙǛÜñç"
)


def poster_charset() -> set[str]:
    """Every character the poster renders, read from the file itself so a
    content edit and its font subset cannot drift apart."""
    if not POSTER.exists():
        return set(BASE_CHARS)
    src = POSTER.read_text(encoding="utf-8")
    body = src[src.find("<body"):] or src
    body = re.sub(r"<[^>]+>", " ", body)          # tags out, text in
    return set(BASE_CHARS) | {c for c in body if ord(c) > 0x2000 or c.isalnum()}


def build_fonts(verbose: bool = True) -> int:
    try:
        from fontTools import subset as ftsubset
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
    except ImportError:
        print("fonttools not installed — skipping font subsetting "
              "(run: build/.venv/bin/pip install fonttools brotli)")
        return 0

    chars = poster_charset()
    out_dir = ROOT / "fonts"
    out_dir.mkdir(exist_ok=True)
    total = 0
    faces = []
    for fname, slug, weights, is_cjk in FONT_SPECS:
        src = SRC / "fonts" / fname
        if not src.exists():
            print("  missing %s — skipped" % fname)
            continue
        for w in weights:
            font = TTFont(str(src))
            axes = {a.axisTag for a in font["fvar"].axes} if "fvar" in font else set()
            if "wght" in axes:
                pin = {"wght": w}
                if "opsz" in axes:
                    pin["opsz"] = 14
                font = instancer.instantiateVariableFont(font, pin, inplace=False)
            opts = ftsubset.Options()
            opts.layout_features = ["kern", "liga", "calt", "ccmp", "locl"]
            opts.drop_tables += ["DSIG"]
            opts.desubroutinize = True
            opts.recalc_bounds = True
            opts.name_IDs = ["*"]
            opts.notdef_outline = True
            sub = ftsubset.Subsetter(options=opts)
            sub.populate(text="".join(sorted(chars)))
            sub.subset(font)
            font.flavor = "woff2"
            dest = out_dir / ("%s-%d.woff2" % (slug, w))
            font.save(str(dest))
            font.close()
            size = dest.stat().st_size
            total += size
            faces.append((slug, w, dest.name, size))
    if verbose:
        print("  %d glyphs requested · %d files · %.0f KB total"
              % (len(chars), len(faces), total / 1024))
        for slug, w, name, size in faces:
            print("    %-28s %5.0f KB" % (name, size / 1024))
    return total


def js_array(rows) -> str:
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":"))


def inject(path: Path, begin: str, end: str, body: str) -> None:
    text = path.read_text(encoding="utf-8")
    i, j = text.find(begin), text.find(end)
    if i < 0 or j < 0:
        sys.exit("markers not found in %s — refusing to guess where data goes" % path.name)
    path.write_text(text[:i + len(begin)] + "\n" + body + "\n  " + text[j:], encoding="utf-8")


# Upstream files are not committed — they are large, regenerable, and not ours
# to redistribute wholesale. Fetched on demand so a clean checkout can rebuild.
SOURCES = [
    ("hsk30.csv",
     "https://raw.githubusercontent.com/ivankra/hsk30/master/hsk30.csv"),
    ("hsk30-chars.csv",
     "https://raw.githubusercontent.com/ivankra/hsk30/master/hsk30-chars.csv"),
    ("hsk30-grammar.csv",
     "https://raw.githubusercontent.com/ivankra/hsk30/master/hsk30-grammar.csv"),
    ("makemeahanzi-dictionary.txt",
     "https://raw.githubusercontent.com/skishore/makemeahanzi/master/dictionary.txt"),
    ("cedict.txt",
     "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz"),
]
FONT_SOURCES = [
    ("NotoSerifSC[wght].ttf", "notoserifsc/NotoSerifSC%5Bwght%5D.ttf"),
    ("CormorantGaramond[wght].ttf", "cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf"),
    ("JetBrainsMono[wght].ttf", "jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf"),
    ("Inter[opsz,wght].ttf", "inter/Inter%5Bopsz%2Cwght%5D.ttf"),
]


def fetch_sources() -> None:
    """Download anything missing. Existing files are never re-fetched — pin a
    build by simply keeping the directory."""
    import gzip
    import urllib.request

    SRC.mkdir(parents=True, exist_ok=True)
    (SRC / "fonts").mkdir(exist_ok=True)
    for name, url in SOURCES:
        dest = SRC / name
        if dest.exists():
            continue
        print("  fetching %s…" % name)
        raw = urllib.request.urlopen(url, timeout=300).read()
        if url.endswith(".gz"):
            raw = gzip.decompress(raw)
        dest.write_bytes(raw)
    base = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
    for name, path in FONT_SOURCES:
        dest = SRC / "fonts" / name
        if dest.exists():
            continue
        print("  fetching %s…" % name)
        dest.write_bytes(urllib.request.urlopen(base + path, timeout=600).read())


def main() -> int:
    fetch_sources()
    print("reading CC-CEDICT…")
    cedict = parse_cedict(SRC / "cedict.txt")
    print("  %d headwords" % len(cedict))

    print("building words…")
    words, ids, wstats, wextra = build_words(cedict)
    decks, assign = build_decks(words)
    for i, did in enumerate(assign):
        words[i].append(did)
        if ids[i] != words[i][0]:
            words[i].append(ids[i])      # field 8, only on a second reading (还·huán)
    print("  %d HSK rows -> %d cards (%d repeated rows merged; %d second readings kept as their own card)"
          % (wstats["rows"], wstats["total"], wstats["merged"], wstats.get("extra_readings", 0)))
    print("  %d glossed (%.1f%%), %d through the upstream CEDICT reference, %d references missing from this CC-CEDICT · %d decks"
          % (wstats["glossed"], 100.0 * wstats["glossed"] / wstats["total"], wstats.get("by_ref", 0),
             wstats.get("ref_not_in_cedict", 0), len(decks)))
    if wextra["unglossed"]:
        print("  no CC-CEDICT gloss for %d: %s"
              % (len(wextra["unglossed"]), " ".join(wextra["unglossed"][:20])))

    print("building characters…")
    chars, cstats = build_chars(cedict, words)
    print("  %d characters · %d decomposed · %d with an etymology hint · %d readings with no exact CC-CEDICT entry"
          % (cstats["total"], cstats["decomposed"], cstats["hinted"], cstats.get("reading_without_exact_entry", 0)))

    wjs = "  var HSK_WORDS=%s;\n  var HSK_DECKS=%s;" % (js_array(words), js_array(decks))
    cjs = "  var HSK_CHARS=%s;" % js_array(chars)

    if "--dry-run" in sys.argv:
        print("dry run — words %.0f KB, chars %.0f KB, decks %d"
              % (len(wjs.encode()) / 1024, len(cjs.encode()) / 1024, len(decks)))
        for d in decks[:16]:
            print("   ", d)
        return 0

    print("subsetting poster fonts…")
    build_fonts()

    inject(INKSTONE, WORDS_BEGIN, WORDS_END, wjs)
    inject(INKSTONE, CHARS_BEGIN, CHARS_END, cjs)

    size = INKSTONE.stat().st_size
    print("wrote %s — %.2f MB (words %.0f KB, chars %.0f KB)"
          % (INKSTONE.name, size / 1048576,
             len(wjs.encode()) / 1024, len(cjs.encode()) / 1024))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
