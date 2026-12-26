#!/usr/bin/env python3
"""Turns my_words.txt (repo root) into MyWords.java. Run from ShehzadUrduKeyboard/."""
import os, re

SRC = os.path.join(os.environ.get("GITHUB_WORKSPACE", ".."), "my_words.txt")
OUT = "app/src/main/java/pk/shehzad/urdukeyboard/MyWords.java"

words = {}
if os.path.exists(SRC):
    with open(SRC, encoding="utf-8-sig") as f:
        for number, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            keys, sep, urdu = line.partition("=")
            urdu = urdu.strip()
            good = [k.strip().lower() for k in keys.split("|")]
            good = [k for k in good if re.fullmatch("[a-z]+", k)]
            if not sep or not good or not urdu or re.search(r'[;="\\]', urdu):
                print(f"::warning::my_words.txt line {number} skipped: {line}")
                continue
            for k in good:
                words[k] = urdu

rows = "".join(f'        "{k}={v}",\n' for k, v in words.items())
with open(OUT, "w", encoding="utf-8") as f:
    f.write("package pk.shehzad.urdukeyboard;\n\nfinal class MyWords {\n"
            "    static final String[] DATA = {\n" + rows + "    };\n"
            "    private MyWords() {}\n}\n")
print(f"my_words.txt: {len(words)} spellings added")
