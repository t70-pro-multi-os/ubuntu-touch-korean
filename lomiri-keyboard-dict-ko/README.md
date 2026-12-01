# lomiri-keyboard-dict-ko

Korean word prediction for the Lomiri keyboard (lomiri-keyboard), as a
package of its own. The Korean plugin builds its database from one short
story (about 2,500 words); this one has the words, word pairs and word
triples of the Korean subtitles in OpenSubtitles2018, 2.3 million lines of
everyday speech.

- `tools/fetch-corpus.sh` downloads the corpus from OPUS and checks it.
- `tools/build-ngram-db.py` counts the n-grams into presage's SQLite format.
  It does not use presage's `text2ngram`: Debian's build adds the Latin-1
  byte 0xA0 to its blanks, which cuts UTF-8 Hangul (신 is EC 8B A0) and broke
  a quarter of the words.
- The package installs `/usr/share/lomiri-keyboard/dictionaries/database_ko.db`;
  lomiri-keyboard looks there before its plugin directory (keyboard commit
  "westernsupport: prediction database from a dictionary module").

Build: `tools/fetch-corpus.sh && dpkg-buildpackage -b`.
