#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a presage n-gram database (the format lomiri-keyboard reads) from a
plain-text corpus, one sentence per line.

presage's own text2ngram is not used: Debian's build carries a SailfishOS
patch that adds the Latin-1 byte 0xA0 (no-break space) to its blank
characters. In UTF-8 that byte is a continuation byte of many Hangul
syllables (신 EC 8B A0, 고 EA B3 A0, 전 EC A0 84, ...), so it cut about a
quarter of the Korean words in half. presage itself, when it reads what the
user has typed, splits on the ASCII blanks and separators only, so this tool
splits words the same way and drops tokens that are not valid words.

    build-ngram-db.py corpus.txt[.gz] database_ko.db --min 3,3,5
"""
import argparse
import collections
import gzip
import os
import re
import sqlite3
import sys
import unicodedata

# text2ngram's blank and separator characters before the SailfishOS patch,
# the ASCII set presage's context tracker uses for typed text.
BLANKS = " \f\n\r\t\v"
SEPARATORS = "`~!@#$%^&*()_-+=\\|]}[{'\";:/?.>,<"
# Punctuation the keyboard never types inside a word: split there too, so
# subtitle quotes and ellipses do not stick to words.
EXTRA = "\u00a0\u2026\u00b7\u2018\u2019\u201c\u201d\u300c\u300d\u300e\u300f\u3008\u3009\u300a\u300b\uff01\uff1f\uff0c\uff0e\u3001\u3002\u2013\u2014\u266a\u266b"
SPLIT = re.compile("[" + re.escape(BLANKS + SEPARATORS + EXTRA) + "]+")
# A word: Hangul syllables, optionally with Latin letters or digits mixed in
# (e.g. "tv를", "2층"), at most 20 characters.
WORD = re.compile(r"^(?=.*[\uac00-\ud7a3])[\uac00-\ud7a3a-z0-9]{1,20}$")


def sentences(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", errors="strict") as f:
        for line in f:
            yield unicodedata.normalize("NFC", line).lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpus")
    ap.add_argument("database")
    ap.add_argument("--min", default="3,3,5",
                    help="minimum counts kept for 1-, 2- and 3-grams")
    args = ap.parse_args()
    mins = [int(x) for x in args.min.split(",")]
    if len(mins) != 3:
        sys.exit("--min takes three counts")

    grams = [collections.Counter() for _ in range(3)]
    lines = 0
    for line in sentences(args.corpus):
        lines += 1
        # A token that is not a word (Latin only, symbols, ...) breaks the
        # chain: no n-gram spans it.
        run = []
        for token in SPLIT.split(line):
            if not token:
                continue
            if not WORD.match(token):
                run = []
                continue
            run.append(token)
            grams[0][token] += 1
            if len(run) >= 2:
                grams[1][(run[-2], token)] += 1
            if len(run) >= 3:
                grams[2][(run[-3], run[-2], token)] += 1

    if os.path.exists(args.database):
        os.unlink(args.database)
    db = sqlite3.connect(args.database)
    # The tables text2ngram creates.
    db.execute("CREATE TABLE _1_gram (word TEXT, count INTEGER, UNIQUE(word) )")
    db.execute("CREATE TABLE _2_gram (word_1 TEXT, word TEXT, count INTEGER, UNIQUE(word_1, word) )")
    db.execute("CREATE TABLE _3_gram (word_2 TEXT, word_1 TEXT, word TEXT, count INTEGER, UNIQUE(word_2, word_1, word) )")
    unigrams = {w for w, c in grams[0].items() if c >= mins[0]}
    db.executemany("INSERT INTO _1_gram VALUES (?, ?)",
                   sorted((w, c) for w, c in grams[0].items() if w in unigrams))
    db.executemany("INSERT INTO _2_gram VALUES (?, ?, ?)",
                   sorted((a, b, c) for (a, b), c in grams[1].items()
                          if c >= mins[1] and a in unigrams and b in unigrams))
    db.executemany("INSERT INTO _3_gram VALUES (?, ?, ?, ?)",
                   sorted((a, b, w, c) for (a, b, w), c in grams[2].items()
                          if c >= mins[2] and a in unigrams and b in unigrams and w in unigrams))
    db.commit()
    db.execute("VACUUM")
    counts = [db.execute(f"SELECT count(*) FROM _{n}_gram").fetchone()[0] for n in (1, 2, 3)]
    db.close()
    print(f"{lines} lines -> {counts[0]} words, {counts[1]} word pairs, "
          f"{counts[2]} word triples ({os.path.getsize(args.database)} bytes)")


if __name__ == "__main__":
    main()
