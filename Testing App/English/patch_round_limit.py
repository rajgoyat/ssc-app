#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vocab Alert - "words per round" limit fix
-----------------------------------------
Is script se 100 words ki limit hat jaati hai (New + Old dono tab me).

Use:
    python patch_round_limit.py                      (script index.html ke folder me rakho)
    python patch_round_limit.py "C:\\path\\to\\index.html"

Backup automatically banta hai: index.html.bak_roundlimit
Script dobara chalane par bhi safe hai (already patched ho to skip karta hai).
"""

import os
import re
import shutil
import sys

# ---------- file dhundo ----------
if len(sys.argv) > 1:
    target = sys.argv[1]
else:
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "index.html")

if not os.path.isfile(target):
    print("ERROR: index.html nahi mili:", target)
    print("Script ko English folder me rakho ya path argument do.")
    sys.exit(1)

with open(target, "r", encoding="utf-8") as f:
    html = f.read()

original = html
report = []


def apply(name, pattern, repl, flags=0):
    """Regex replace; result report me daalo."""
    global html
    new_html, count = re.subn(pattern, repl, html, flags=flags)
    if count:
        html = new_html
        report.append("[OK]   %s (%d jagah)" % (name, count))
    else:
        report.append("[SKIP] %s (nahi mila ya pehle se patched)" % name)


# 1) getRoundSize(): Math.min(100, n) hatao
apply(
    "getRoundSize() ki 100 limit hata di",
    r"Math\.max\(\s*1\s*,\s*Math\.min\(\s*100\s*,\s*n\s*\)\s*\)(\s*:\s*DEFAULT_ROUND_SIZE)",
    r"Math.max(1, n)\1",
)

# 2) __bumpRoundSizeInput(): Math.min(100, ...) hatao
apply(
    "__bumpRoundSizeInput() ki 100 limit hata di",
    r"Math\.max\(\s*1\s*,\s*Math\.min\(\s*100\s*,\s*getRoundSize\(\)\s*\+\s*delta\s*\)\s*\)",
    r"Math.max(1, getRoundSize() + delta)",
)


# 3) HTML input se max="..." hatao (id="wordsPerRoundInput" wale tag me)
def strip_max(match):
    tag = match.group(0)
    return re.sub(r'\s+max="[^"]*"', "", tag)


new_html, count = re.subn(
    r'<input[^>]*id="wordsPerRoundInput"[^>]*>', strip_max, html
)
if count and new_html != html:
    html = new_html
    report.append("[OK]   wordsPerRoundInput ka max attribute hata diya")
else:
    report.append("[SKIP] wordsPerRoundInput ka max attribute (nahi mila ya pehle se hata hua)")

# ---------- verify ----------
leftover = re.findall(r"Math\.min\(\s*100\s*,", html)
if leftover:
    report.append(
        "[WARN] Math.min(100, ...) abhi bhi %d jagah hai - shayad ye doosre kaam ke liye ho, check karo."
        % len(leftover)
    )

# ---------- save ----------
if html == original:
    print("\n".join(report))
    print("\nKoi change nahi hua (file pehle se patched lagti hai).")
    sys.exit(0)

backup = target + ".bak_roundlimit"
if not os.path.exists(backup):
    shutil.copy2(target, backup)

with open(target, "w", encoding="utf-8", newline="") as f:
    f.write(html)

print("\n".join(report))
print("\nDone. Backup:", backup)
print("Ab browser me Ctrl+F5 dabao (hard refresh).")
