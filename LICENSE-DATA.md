# Data licences

The code in this repository is the author's. The linguistic data it ships is
not, and comes with obligations. They are listed here rather than buried in a
footer because share-alike binds anyone who forks this.

## CC-CEDICT — CC BY-SA 4.0

English definitions in `inkstone.html` are derived from CC-CEDICT
(<https://www.mdbg.net/chinese/dictionary?page=cc-cedict>), used under the
Creative Commons Attribution-ShareAlike 4.0 International licence
(<https://creativecommons.org/licenses/by-sa/4.0/>).

The definitions have been modified: senses are re-ranked so that "surname X"
and "variant of Y" entries sort last, dictionary notation (`CL:`, bracketed
pinyin cross-references) is stripped, and each entry is truncated to six senses.

**Share-alike applies to the derived dictionary data.** Anyone redistributing
the definition data from this repository, modified or not, must do so under
CC BY-SA 4.0 and attribute CC-CEDICT. This obligation attaches to the data, not
to the application code around it.

## HSK 3.0 lists — MIT

Word list, character list and grammar points from
[ivankra/hsk30](https://github.com/ivankra/hsk30), MIT licensed,
Copyright (c) 2023 Ivan Krasilnikov. The underlying standard is the
《国际中文教育中文水平等级标准》 (2021).

## Make Me a Hanzi

Character decomposition, radical and etymology data from
[skishore/makemeahanzi](https://github.com/skishore/makemeahanzi). Its
`dictionary.txt` is derived from Unihan (Unicode Consortium) and CJKlib. Only
`dictionary.txt` is used here; the Arphic-derived stroke graphics are not
included.

## Fonts — SIL Open Font License 1.1

Noto Serif SC, Cormorant Garamond, JetBrains Mono and Inter, from Google Fonts,
all under the SIL Open Font License 1.1. The files in `fonts/` are subsets
containing only the characters the wall poster renders; subsetting and
redistribution are expressly permitted by the OFL, and the fonts are not sold
and carry no reserved font name.

## Everything else

Application code, the hand-written example sentences, usage notes, character
breakdowns and all poster prose are the author's own.
