#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Fetch the corpus the database is built from into corpus/, checked against
# its SHA-256. Run from the source root before building the package.
#
# OpenSubtitles2018, Korean monolingual text, from OPUS:
#   P. Lison and J. Tiedemann (2016), OpenSubtitles2016: Extracting Large
#   Parallel Corpora from Movie and TV Subtitles, LREC 2016.
#   https://opus.nlpl.eu/OpenSubtitles/corpus/version/OpenSubtitles
set -eu
url=https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2018/mono/ko.txt.gz
sha256=19492a2b41ce6f3b0de0b14cf2d5868ebda98cece4daf968c03b15ab46bfb89e
file=corpus/ko.txt.gz
mkdir -p corpus
if ! printf '%s  %s\n' "$sha256" "$file" | sha256sum -c --quiet - 2>/dev/null; then
    curl -fsSL --retry 3 -o "$file.part" "$url"
    mv -f "$file.part" "$file"
fi
printf '%s  %s\n' "$sha256" "$file" | sha256sum -c --quiet -
