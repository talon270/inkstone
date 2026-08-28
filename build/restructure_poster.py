"""SPENT — one-time restructure, already run on 2026-08-28.

Kept as the record of how the poster went from one sheet to two. Re-running it
would duplicate the sheets and re-renumber sections that are already correct.
The poster is edited by hand now; build_data.py only reads it, to work out
which glyphs its font subsets need.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTER = ROOT / "mandarin_basics_wall_poster.html"


def block(src: str, start_marker: str, end_marker: str) -> str:
    i = src.find(start_marker)
    j = src.find(end_marker, i + 1)
    if i < 0 or j < 0:
        raise SystemExit("marker not found: %r / %r" % (start_marker, end_marker))
    return src[i:j]


def renumber(html: str, roman: str, cn: str, en: str) -> str:
    """Rewrite a section's numeral / Chinese title / English title in place."""
    html = re.sub(r'<span class="num">[IVX]+\.</span>',
                  '<span class="num">%s.</span>' % roman, html, count=1)
    if cn:
        html = re.sub(r'<span class="cn">[^<]*</span>',
                      '<span class="cn">%s</span>' % cn, html, count=1)
    if en:
        html = re.sub(r'<span class="en">[^<]*</span>',
                      '<span class="en">%s</span>' % en, html, count=1)
    return html


# ---------------------------------------------------------------- new CSS

NEW_CSS = """
  /* ============ SCREEN CHROME ============
     Nav, theme toggle and the app link exist for the reader on a screen. Print
     removes all three: a hyperlink means nothing on paper, and a nav bar on a
     wall poster is just ink. */
  .chrome {
    position: sticky; top: 0; z-index: 40;
    display: flex; align-items: center; gap: 14px;
    flex-wrap: wrap;
    padding: 10px clamp(14px, 3vw, 28px);
    background: color-mix(in srgb, var(--surround) 88%, transparent);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--edge);
    font-family: 'Inter', sans-serif;
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .chrome a, .chrome button {
    color: var(--paper);
    opacity: .72;
    text-decoration: none;
    background: none; border: none;
    font: inherit; letter-spacing: inherit; text-transform: inherit;
    cursor: pointer;
    padding: 4px 2px;
    border-bottom: 1px solid transparent;
  }
  .chrome a:hover, .chrome button:hover { opacity: 1; border-bottom-color: var(--gold); }
  .chrome .brand {
    font-family: 'Noto Serif SC', serif;
    font-size: 15px; letter-spacing: .1em;
    color: var(--gold); opacity: 1; text-transform: none;
    margin-right: 6px;
  }
  .chrome .spacer { flex: 1 1 auto; }
  .chrome .sheet-tag { color: var(--gold); opacity: .55; }

  /* ============ SHEETS ============ */
  .sheet-label {
    display: flex; align-items: baseline; justify-content: space-between;
    gap: 16px;
    margin: 0 0 22px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--rule);
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; letter-spacing: 0.24em; text-transform: uppercase;
    color: var(--ink-fade);
  }
  .sheet-label .of { color: var(--vermillion); }

  /* ============ MEASURE WORDS ============ */
  .mw-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 1px;
    background: var(--rule-soft);
    border: 1px solid var(--rule);
  }
  .mw {
    background: var(--paper);
    padding: 10px 12px;
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 10px;
    align-items: baseline;
  }
  .mw .hz {
    font-family: 'Noto Serif SC', serif;
    font-size: 26px; font-weight: 500;
    color: var(--vermillion);
    line-height: 1;
  }
  .mw .py {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; color: var(--jade); letter-spacing: .04em;
  }
  .mw .use {
    font-family: 'Cormorant Garamond', serif;
    font-size: 13px; color: var(--ink-soft); line-height: 1.3;
  }
  .mw .eg {
    font-family: 'Noto Serif SC', serif;
    font-size: 12px; color: var(--ink-fade);
  }

  /* ============ TABLE (time, comparison) ============ */
  .tbl { width: 100%; border-collapse: collapse; }
  .tbl th, .tbl td {
    text-align: left;
    padding: 7px 10px;
    border-bottom: 1px solid var(--rule-soft);
    vertical-align: baseline;
  }
  .tbl th {
    font-family: 'JetBrains Mono', monospace;
    font-size: 9px; letter-spacing: .18em; text-transform: uppercase;
    color: var(--ink-fade);
    border-bottom: 1px solid var(--rule);
  }
  .tbl .hz { font-family: 'Noto Serif SC', serif; font-size: 15px; color: var(--ink); white-space: nowrap; }
  .tbl .py { font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--jade); white-space: nowrap; }
  .tbl .en { font-family: 'Cormorant Garamond', serif; font-size: 13px; color: var(--ink-soft); }
  .tbl tr:last-child td { border-bottom: none; }

  /* ============ THE THREE DE ============ */
  .de-trio {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1px;
    background: var(--rule-soft);
    border: 1px solid var(--rule);
  }
  .de {
    background: var(--paper);
    padding: 14px 16px;
  }
  .de .top { display: flex; align-items: baseline; gap: 10px; margin-bottom: 6px; }
  .de .hz {
    font-family: 'Noto Serif SC', serif;
    font-size: 34px; font-weight: 600; line-height: 1;
    color: var(--vermillion);
  }
  .de .role {
    font-family: 'JetBrains Mono', monospace;
    font-size: 9px; letter-spacing: .16em; text-transform: uppercase;
    color: var(--ink-fade);
  }
  .de .formula {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; color: var(--jade);
    padding: 5px 8px;
    background: var(--paper-shade);
    border-left: 2px solid var(--jade);
    margin-bottom: 8px;
  }
  .de .eg { font-family: 'Noto Serif SC', serif; font-size: 15px; color: var(--ink); }
  .de .egpy { font-family: 'JetBrains Mono', monospace; font-size: 10px; color: var(--ink-fade); margin: 2px 0 1px; }
  .de .egen { font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 13px; color: var(--ink-soft); }

  /* ============ TRADITIONAL ANNOTATION ============
     Shown only where the two scripts differ, at a third the weight of the
     character being learned. You study Simplified; you see where it came from. */
  .trad {
    font-family: 'Noto Serif SC', serif;
    font-size: 0.5em;
    color: var(--ink-fade);
    opacity: .75;
    margin-left: .25em;
    vertical-align: super;
  }
  .trad::before { content: '\\2039'; margin-right: .1em; }
  .trad::after  { content: '\\203A'; margin-left: .1em; }
  .top-chars .ch .hz .trad { font-size: 0.42em; vertical-align: super; }
"""

NEW_PRINT = """
  /* ============ PRINT ============
     Two A3 sheets. Sheet 1 is sound and script, sheet 2 is words and grammar;
     the break between them is deliberate, not a reflow accident. Print always
     uses the light palette — a dark poster costs a cartridge and reads worse
     on paper than on glass. */
  @page {
    size: A3 portrait;
    margin: 10mm;
  }
  @media print {
    :root, :root[data-theme="dark"] {
      --paper: #fff; --paper-shade: #F2EBDC; --surround: #fff;
      --ink: #1A1714; --ink-soft: #423A30; --ink-fade: #756B5C;
      --vermillion: #A8321D; --vermillion-dark: #7A2414;
      --jade: #4A6B47; --gold: #A88450;
      --rule: rgba(26,23,20,0.28); --rule-soft: rgba(26,23,20,0.12);
      --grain: transparent; --wash-a: transparent; --wash-b: transparent;
      --edge: rgba(26,23,20,0.25); --shadow: none;
    }
    html, body { background: #fff; }
    .chrome, .app-link { display: none !important; }
    .poster {
      width: 100%;
      max-width: none;
      margin: 0;
      box-shadow: none;
      border: none;
      padding: 0 0 6mm;
      break-inside: auto;
    }
    .poster + .poster { break-before: page; padding-top: 4mm; }
    .poster::before, .poster::after { display: none; }
    .section-title, .sheet-label { break-after: avoid; }
    .tones, .mw-grid, .de-trio, .radicals, .stroke-rules,
    .phrases, .top-chars, .sandhi-rule, .block { break-inside: avoid; }
    a { color: inherit; text-decoration: none; }
  }

  /* ============ NARROW SCREENS ============
     The poster is a fixed grid at 900px. Below that the multi-column blocks
     have to collapse or the hanzi shrink past the point of being readable —
     which on a reference sheet is the whole value gone. */
  @media screen and (max-width: 860px) {
    .grid-2, .grid-3 { grid-template-columns: 1fr; }
    .tones { grid-template-columns: repeat(2, 1fr); }
    .tone { border-right: none; border-bottom: 1px solid var(--rule-soft); }
    .de-trio { grid-template-columns: 1fr; }
    .phrases { grid-template-columns: 1fr; }
    .masthead { grid-template-columns: 1fr; text-align: center; gap: 14px; }
    .masthead-left, .masthead-right { text-align: center; }
  }
  @media screen and (max-width: 520px) {
    .tones { grid-template-columns: 1fr; }
    .top-chars { grid-template-columns: repeat(5, 1fr); }
    .radicals { grid-template-columns: repeat(3, 1fr); }
    .stroke-rules { grid-template-columns: 1fr; }
    .mw-grid { grid-template-columns: 1fr; }
  }
"""

# ---------------------------------------------------------------- new sections

MEASURE_WORDS = """
  <!-- SECTION: MEASURE WORDS -->
  <div class="section-title" id="sec-measure">
    <span class="num">VIII.</span>
    <span class="cn">量词</span>
    <span class="en">Measure Words</span>
  </div>

  <p class="lede">Mandarin never counts a noun directly. Between the number and the
  thing sits a <b>measure word</b> chosen by the shape or kind of the thing —
  <span class="hz-inline">三本书</span> <i>sān běn shū</i>, three <i>volume</i> books.
  <span class="hz-inline">个</span> works almost everywhere and is the one to reach for
  when you are stuck; the rest are worth knowing because using the right one is most
  of what makes a sentence sound native. All the measure words below are HSK 1 or 2.</p>

  <div class="mw-grid">
    <div class="mw"><span class="hz">个</span><span><span class="py">gè</span>
      <div class="use">the general one — people, and anything without its own</div>
      <div class="eg">三个人 · 一个问题</div></span></div>
    <div class="mw"><span class="hz">本</span><span><span class="py">běn</span>
      <div class="use">bound volumes</div><div class="eg">两本书</div></span></div>
    <div class="mw"><span class="hz">杯</span><span><span class="py">bēi</span>
      <div class="use">cups and glasses of liquid</div><div class="eg">一杯茶</div></span></div>
    <div class="mw"><span class="hz">口</span><span><span class="py">kǒu</span>
      <div class="use">people in a household; mouthfuls</div><div class="eg">五口人</div></span></div>
    <div class="mw"><span class="hz">块</span><span><span class="py">kuài</span>
      <div class="use">lumps, pieces, slices — and money</div><div class="eg">三块钱</div></span></div>
    <div class="mw"><span class="hz">家</span><span><span class="py">jiā</span>
      <div class="use">businesses and establishments</div><div class="eg">一家商店</div></span></div>
    <div class="mw"><span class="hz">间</span><span><span class="py">jiān</span>
      <div class="use">rooms</div><div class="eg">两间房</div></span></div>
    <div class="mw"><span class="hz">页</span><span><span class="py">yè</span>
      <div class="use">pages</div><div class="eg">第十页</div></span></div>
    <div class="mw"><span class="hz">位</span><span><span class="py">wèi</span>
      <div class="use">people, politely — guests, teachers, customers</div><div class="eg">三位老师</div></span></div>
    <div class="mw"><span class="hz">条</span><span><span class="py">tiáo</span>
      <div class="use">long thin things — roads, rivers, fish, trousers</div><div class="eg">一条路</div></span></div>
    <div class="mw"><span class="hz">件</span><span><span class="py">jiàn</span>
      <div class="use">clothing (upper body), matters, affairs</div><div class="eg">两件衣服</div></span></div>
    <div class="mw"><span class="hz">层</span><span><span class="py">céng</span>
      <div class="use">floors, storeys, layers</div><div class="eg">三层楼</div></span></div>
    <div class="mw"><span class="hz">封</span><span><span class="py">fēng</span>
      <div class="use">letters, sealed things</div><div class="eg">一封信</div></span></div>
    <div class="mw"><span class="hz">只</span><span><span class="py">zhī</span>
      <div class="use">animals, and one of a pair</div><div class="eg">两只猫</div></span></div>
    <div class="mw"><span class="hz">次</span><span><span class="py">cì</span>
      <div class="use">times an action happens</div><div class="eg">去过三次</div></span></div>
    <div class="mw"><span class="hz">遍</span><span><span class="py">biàn</span>
      <div class="use">times through, start to finish</div><div class="eg">再说一遍</div></span></div>
    <div class="mw"><span class="hz">下</span><span><span class="py">xià</span>
      <div class="use">brief or light actions</div><div class="eg">看一下</div></span></div>
    <div class="mw"><span class="hz">些</span><span><span class="py">xiē</span>
      <div class="use">an unspecified few — never takes a number but 一</div><div class="eg">一些东西</div></span></div>
  </div>

  <div class="tricky" style="margin-top:14px">
    <span class="label">Watch for</span>
    <div class="pairs"><b>两</b> not <b>二</b> before a measure word — 两个人, never 二个人.
    <b>二</b> is for counting and for numbers themselves; <b>两</b> is for quantities of things.</div>
  </div>
"""

TIME_DATE = """
  <!-- SECTION: TIME & DATE -->
  <div class="section-title" id="sec-time">
    <span class="num">IX.</span>
    <span class="cn">时间</span>
    <span class="en">Time &amp; Date</span>
  </div>

  <p class="lede">Mandarin orders time from the <b>largest unit to the smallest</b> —
  the exact reverse of spoken English. Year, then month, then day; hour, then minute.
  A time expression goes <b>before</b> the verb, never after it:
  <span class="hz-inline">我明天去</span>, not <span class="hz-inline">我去明天</span>.</p>

  <div class="grid-2">
    <div class="block">
      <h3>Dates <span class="accent">·</span> big to small</h3>
      <table class="tbl">
        <tr><td class="hz">2026年8月28日</td><td class="py">èr líng èr liù nián…</td><td class="en">28 August 2026</td></tr>
        <tr><td class="hz">几月几号？</td><td class="py">jǐ yuè jǐ hào</td><td class="en">What's the date?</td></tr>
        <tr><td class="hz">星期一 … 星期六</td><td class="py">xīngqīyī … liù</td><td class="en">Monday … Saturday</td></tr>
        <tr><td class="hz">星期天 / 星期日</td><td class="py">xīngqītiān / rì</td><td class="en">Sunday — the one that isn't a number</td></tr>
        <tr><td class="hz">今天 · 明天 · 昨天</td><td class="py">jīn / míng / zuó tiān</td><td class="en">today · tomorrow · yesterday</td></tr>
        <tr><td class="hz">上个月 · 下个星期</td><td class="py">shàng ge yuè</td><td class="en">last month · next week</td></tr>
      </table>
    </div>
    <div class="block">
      <h3>Clock <span class="accent">·</span> 点 and 分</h3>
      <table class="tbl">
        <tr><td class="hz">两点</td><td class="py">liǎng diǎn</td><td class="en">2 o'clock — 两, not 二</td></tr>
        <tr><td class="hz">三点十五分</td><td class="py">sān diǎn shíwǔ fēn</td><td class="en">3:15</td></tr>
        <tr><td class="hz">三点半</td><td class="py">sān diǎn bàn</td><td class="en">half past three</td></tr>
        <tr><td class="hz">差五分四点</td><td class="py">chà wǔ fēn sì diǎn</td><td class="en">five to four</td></tr>
        <tr><td class="hz">上午 · 中午 · 下午 · 晚上</td><td class="py">shàngwǔ…</td><td class="en">morning · noon · afternoon · evening</td></tr>
        <tr><td class="hz">几点？</td><td class="py">jǐ diǎn</td><td class="en">What time?</td></tr>
      </table>
    </div>
  </div>

  <div class="grid-3" style="margin-top:14px">
    <div class="pattern">
      <div class="form">Subject + <b>时间</b> + Verb</div>
      <div class="ex">我明天去北京。</div>
      <div class="gloss">Wǒ míngtiān qù Běijīng. — I'm going to Beijing tomorrow.</div>
    </div>
    <div class="pattern">
      <div class="form">…<b>的时候</b> — when …</div>
      <div class="ex">我小的时候…</div>
      <div class="gloss">Wǒ xiǎo de shíhou… — When I was small…</div>
    </div>
    <div class="pattern">
      <div class="form">…<b>以前</b> / …<b>以后</b></div>
      <div class="ex">吃饭以前洗手。</div>
      <div class="gloss">Chīfàn yǐqián xǐ shǒu. — Wash your hands before eating.</div>
    </div>
  </div>

  <div class="tricky" style="margin-top:14px">
    <span class="label">Duration is not time</span>
    <div class="pairs">A point in time goes <b>before</b> the verb; a length of time goes
    <b>after</b> it. 我三点学习 (I study at three) versus 我学习三个小时 (I study for three hours).</div>
  </div>
"""

DE_TRIO = """
  <!-- SECTION: THE THREE DE -->
  <div class="section-title" id="sec-de">
    <span class="num">X.</span>
    <span class="cn">的地得</span>
    <span class="en">The Three <i>de</i></span>
  </div>

  <p class="lede">Three different characters, one identical sound —
  <i>de</i>, neutral tone, every time. They are the most-confused trio in beginner
  Mandarin and native writers get them wrong too. Each one joins a different pair of
  things, and the position of the verb tells you which you need.</p>

  <div class="de-trio">
    <div class="de">
      <div class="top"><span class="hz">的</span><span class="role">describes a noun</span></div>
      <div class="formula">[ modifier ] 的 + NOUN</div>
      <div class="eg">我<b>的</b>书 · red 红<b>的</b>花</div>
      <div class="egpy">wǒ de shū · hóng de huā</div>
      <div class="egen">my book · a red flower</div>
    </div>
    <div class="de">
      <div class="top"><span class="hz">地</span><span class="role">describes a verb, before it</span></div>
      <div class="formula">[ adverb ] 地 + VERB</div>
      <div class="eg">慢慢<b>地</b>走</div>
      <div class="egpy">mànman de zǒu</div>
      <div class="egen">to walk slowly — how the walking is done</div>
    </div>
    <div class="de">
      <div class="top"><span class="hz">得</span><span class="role">judges a verb, after it</span></div>
      <div class="formula">VERB + 得 + [ judgement ]</div>
      <div class="eg">走<b>得</b>很慢</div>
      <div class="egpy">zǒu de hěn màn</div>
      <div class="egen">walks slowly — how the walking turned out</div>
    </div>
  </div>

  <div class="tricky" style="margin-top:14px">
    <span class="label">The test that works</span>
    <div class="pairs">Find the verb. Nothing after it and a noun in sight → <b>的</b>.
    Before the verb → <b>地</b>. After the verb → <b>得</b>. 慢慢<b>地</b>走 and 走<b>得</b>很慢
    both mean walking slowly; the first is your intention going in, the second is the verdict coming out.</div>
  </div>
"""

COMPARE_PLACE = """
  <!-- SECTION: COMPARISON & LOCATION -->
  <div class="section-title" id="sec-compare">
    <span class="num">XI.</span>
    <span class="cn">比较 · 方位</span>
    <span class="en">Comparison &amp; Location</span>
  </div>

  <div class="grid-2">
    <div class="block">
      <h3>Comparison <span class="accent">·</span> 比</h3>
      <div class="pattern">
        <div class="form">A <b>比</b> B + adjective</div>
        <div class="ex">我比你高。</div>
        <div class="gloss">Wǒ bǐ nǐ gāo. — I am taller than you.</div>
      </div>
      <div class="pattern">
        <div class="form">A <b>没有</b> B + adjective</div>
        <div class="ex">我没有你高。</div>
        <div class="gloss">Wǒ méiyǒu nǐ gāo. — I'm not as tall as you.</div>
      </div>
      <div class="pattern">
        <div class="form">A <b>跟</b> B <b>一样</b> + adjective</div>
        <div class="ex">我跟你一样高。</div>
        <div class="gloss">Wǒ gēn nǐ yíyàng gāo. — I'm as tall as you.</div>
      </div>
      <div class="tricky">
        <span class="label">Never 很 in a 比 sentence</span>
        <div class="pairs">我比你<s>很</s>高 is wrong. Use 一点儿 (a bit), 多了 (much) or
        a number instead: 我比你高一点儿 · 高多了 · 高五公分.</div>
      </div>
    </div>

    <div class="block">
      <h3>Where things are <span class="accent">·</span> 方位词</h3>
      <table class="tbl">
        <tr><th>Pattern</th><th>Example</th></tr>
        <tr><td class="hz">在…上 / 里</td><td class="en"><span class="hz">书在桌子上。</span> <i>The book is on the table.</i></td></tr>
        <tr><td class="hz">在…旁边</td><td class="en"><span class="hz">在银行旁边。</span> <i>Next to the bank.</i></td></tr>
        <tr><td class="hz">在…前面 / 后面</td><td class="en"><span class="hz">在学校前面。</span> <i>In front of the school.</i></td></tr>
        <tr><td class="hz">从…到…</td><td class="en"><span class="hz">从家到公司。</span> <i>From home to the office.</i></td></tr>
        <tr><td class="hz">离…近 / 远</td><td class="en"><span class="hz">离这儿很近。</span> <i>Very near here.</i></td></tr>
        <tr><td class="hz">往…走</td><td class="en"><span class="hz">往前走。</span> <i>Go straight on.</i></td></tr>
      </table>
      <div class="tricky">
        <span class="label">Place before verb</span>
        <div class="pairs">The location comes before the action:
        <span class="hz-inline">我在家吃饭</span> — I eat at home. Put 在家 after 吃饭
        and it means going home in order to eat.</div>
      </div>
    </div>
  </div>
"""

LEDE_CSS = """
  .lede {
    font-family: 'Cormorant Garamond', serif;
    font-size: 14px;
    line-height: 1.55;
    color: var(--ink-soft);
    margin: 0 0 16px;
    max-width: 68ch;
  }
  .lede b { color: var(--ink); font-weight: 600; }
  .hz-inline { font-family: 'Noto Serif SC', serif; font-size: 1.05em; color: var(--ink); }
  .app-link {
    display: block;
    margin: 26px auto 0;
    text-align: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; letter-spacing: .2em; text-transform: uppercase;
    color: var(--vermillion);
    text-decoration: none;
    border-top: 1px solid var(--rule-soft);
    padding-top: 14px;
  }
  .app-link:hover { color: var(--vermillion-dark); }
"""

CHROME = """<div class="chrome">
  <span class="brand">中文</span>
  <span class="sheet-tag">I · Sound</span>
  <a href="#sec-tones">Tones</a>
  <a href="#sec-pinyin">Pinyin</a>
  <a href="#sec-sandhi">Sandhi</a>
  <a href="#sec-radicals">Radicals</a>
  <a href="#sec-strokes">Strokes</a>
  <span class="sheet-tag">II · Grammar</span>
  <a href="#sec-words">Words</a>
  <a href="#sec-patterns">Patterns</a>
  <a href="#sec-measure">Measure</a>
  <a href="#sec-time">Time</a>
  <a href="#sec-de">的地得</a>
  <a href="#sec-compare">Compare</a>
  <a href="#sec-phrases">Phrases</a>
  <a href="#sec-chars">Characters</a>
  <span class="spacer"></span>
  <a href="inkstone.html">Inkstone &rarr;</a>
  <button id="theme-btn" type="button" aria-label="Switch colour theme">Theme</button>
</div>
"""

THEME_JS = """<script>
/* Theme: follow the system by default, remember an explicit choice. Kept to a
   dozen lines and no dependencies — this page is a reference sheet, not an app,
   and it has to work when opened straight off the filesystem. */
(function(){
  "use strict";
  var KEY = "mandarinPoster.theme";
  var root = document.documentElement;
  try { var saved = localStorage.getItem(KEY); if(saved) root.setAttribute("data-theme", saved); } catch(e){}
  var btn = document.getElementById("theme-btn");
  if(!btn) return;
  btn.addEventListener("click", function(){
    var dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    var now = root.getAttribute("data-theme") || (dark ? "dark" : "light");
    var next = now === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem(KEY, next); } catch(e){}
  });
})();
</script>
"""


def main() -> int:
    src = POSTER.read_text(encoding="utf-8")

    masthead = block(src, "  <!-- MASTHEAD -->", "  <!-- SECTION 1: TONES -->")
    tones = block(src, "  <!-- SECTION 1: TONES -->", "  <!-- SECTION 2: PINYIN -->")
    pinyin = block(src, "  <!-- SECTION 2: PINYIN -->", "  <!-- SECTION 3: SANDHI -->")
    sandhi = block(src, "  <!-- SECTION 3: SANDHI -->", "  <!-- SECTION 4:")
    words = block(src, "  <!-- SECTION 4:", "  <!-- SECTION 5:")
    patterns = block(src, "  <!-- SECTION 5:", "  <!-- SECTION 6:")
    phrases = block(src, "  <!-- SECTION 6:", "  <!-- SECTION 7:")
    topchars = block(src, "  <!-- SECTION 7:", "  <!-- SECTION 8:")
    radicals = block(src, "  <!-- SECTION 8:", "  <!-- SECTION 9:")
    strokes = block(src, "  <!-- SECTION 9:", "  <!-- FOOTER -->")
    footer = block(src, "  <!-- FOOTER -->", "</div>\n\n</body>")

    # Sheet 1 — sound and script. Sheet 2 — words and grammar.
    tones = renumber(tones, "I", "四声", "The Four Tones")
    pinyin = renumber(pinyin, "II", "拼音", "Pinyin · Sounds")
    sandhi = renumber(sandhi, "III", "变调", "Tone Changes")
    radicals = renumber(radicals, "IV", "部首", "Common Radicals · meaning hints")
    strokes = renumber(strokes, "V", "笔顺", "Stroke Order · the five rules")

    words = renumber(words, "VI", "基本词", "Foundation Words")
    patterns = renumber(patterns, "VII", "句型", "Sentence Patterns &amp; Particles")
    phrases = renumber(phrases, "XII", "日常用语", "Survival Phrases")
    topchars = renumber(topchars, "XIII", "常用字", "Highest-Frequency Characters")

    # Anchors for the nav
    for name, anchor in (("tones", "sec-tones"), ("pinyin", "sec-pinyin"),
                         ("sandhi", "sec-sandhi"), ("radicals", "sec-radicals"),
                         ("strokes", "sec-strokes"), ("words", "sec-words"),
                         ("patterns", "sec-patterns"), ("phrases", "sec-phrases"),
                         ("topchars", "sec-chars")):
        v = locals()[name]
        v = v.replace('<div class="section-title">',
                      '<div class="section-title" id="%s">' % anchor, 1)
        locals()[name] = v
    # locals() assignment does not stick; redo explicitly
    def anchor(html, aid):
        return html.replace('<div class="section-title">',
                            '<div class="section-title" id="%s">' % aid, 1)
    tones, pinyin, sandhi = anchor(tones, "sec-tones"), anchor(pinyin, "sec-pinyin"), anchor(sandhi, "sec-sandhi")
    radicals, strokes = anchor(radicals, "sec-radicals"), anchor(strokes, "sec-strokes")
    words, patterns = anchor(words, "sec-words"), anchor(patterns, "sec-patterns")
    phrases, topchars = anchor(phrases, "sec-phrases"), anchor(topchars, "sec-chars")

    sheet1_label = ('  <div class="sheet-label"><span>Sheet <span class="of">I</span> '
                    '&nbsp;·&nbsp; Sound &amp; Script</span>'
                    '<span>Tones · Pinyin · Sandhi · Radicals · Strokes</span></div>\n\n')
    sheet2_label = ('  <div class="sheet-label"><span>Sheet <span class="of">II</span> '
                    '&nbsp;·&nbsp; Words &amp; Grammar</span>'
                    '<span>Vocabulary · Patterns · Measure Words · Time · 的地得 · Comparison</span></div>\n\n')

    applink = ('  <a class="app-link" href="inkstone.html">'
               'Drill all 10,961 HSK words in Inkstone &rarr;</a>\n')

    sheet1 = ('<div class="poster">\n\n' + masthead + sheet1_label
              + tones + pinyin + sandhi + radicals + strokes + footer + applink + '</div>\n\n')

    masthead2 = (masthead
                 .replace("Est. Today", "Sheet Two")
                 .replace("Vol. I · No. 1", "Words &amp; Grammar")
                 .replace("A Wall Reference", "Grammar Reference"))
    sheet2 = ('<div class="poster">\n\n' + masthead2 + sheet2_label
              + words + patterns + MEASURE_WORDS + TIME_DATE + DE_TRIO + COMPARE_PLACE
              + phrases + topchars + footer + applink + '</div>\n\n')

    body_start = src.find('<div class="poster">')
    body_end = src.find("</body>")
    new_body = CHROME + "\n" + sheet1 + sheet2 + THEME_JS + "\n"
    out = src[:body_start] + new_body + src[body_end:]

    # CSS: append the new rules, replace the old print block
    old_print_i = out.find("  /* ============ PRINT ============ */")
    old_print_j = out.find("</style>", old_print_i)
    out = (out[:old_print_i] + NEW_CSS + LEDE_CSS + NEW_PRINT + "\n" + out[old_print_j:])

    POSTER.write_text(out, encoding="utf-8")
    print("poster restructured: %d bytes, %d sheets, %d sections"
          % (len(out), out.count('<div class="poster">'), out.count('class="section-title"')))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
