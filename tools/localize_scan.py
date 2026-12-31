#!/usr/bin/env python3
"""Scan the ChoEazyCopy fork for UI strings, assign resource keys, and emit
localization/strings.json  ->  { "Key": { "en": "...", "zh": "..." } }

This is the *discovery* half of the localization workflow:

    python tools/localize_scan.py        # (re)discover strings, keep existing zh
    # translate the new "zh": null entries in localization/strings.json
    python tools/localize_apply.py       # rewrite sources + regenerate resx

Scan sources:
  * XAML attributes: Header, ToolTip, Content, Text, Label, Title, Watermark
  * XAML inline text nodes
  * C# attributes: [Description("..")], [Category("..")], [DisplayName("..")]
    (single-letter enum flag descriptions are skipped - they are robocopy switches)

Code-behind literals (MessageBox text etc.) are handled explicitly in
localize_apply.py's MANUAL_REPLACEMENTS table.
"""
import json
import os
import re
import xml.sax.saxutils as sax

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "localization", "strings.json")
OCC = os.path.join(ROOT, "localization", "occurrences.json")

XAML_FILES = ["MainWindow.xaml"]
CS_ATTR_FILES = ["ChoAppSettings.cs"]

XAML_TEXT_ATTRS = ["Header", "ToolTip", "Content", "Text", "Label", "Title", "Watermark"]
SKIP_TEXTS = {
    "ChoEazyCopy - Cinchoo Inc.",
    "简体中文",
    "English",
}

KEY_PREFIX = {"xaml": "Ui_", "xaml_text": "Ui_", "desc": "Opt_", "cat": "Cat_", "name": "Name_"}


def slug(text, max_words=6):
    text = re.sub(r"\([^)]*\)", " ", text)          # drop parenthetical switch hints
    text = re.sub(r"[^A-Za-z0-9]+", " ", text).strip()
    words = [w for w in text.split() if w]
    if not words:
        return "X"
    parts = []
    for w in words[:max_words]:
        parts.append(w[:1].upper() + w[1:])
    s = "".join(parts)
    s = re.sub(r"[^A-Za-z0-9_]", "", s)
    if not s:
        s = "X"
    if s[0].isdigit():
        s = "N" + s
    return s


def load_existing():
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            return json.load(f)
    return {}


def add_entry(entries, occurrences, kind, text, file, start, end, old_repr):
    prefix = KEY_PREFIX[kind]
    key = prefix + slug(text)
    lower = {k.lower(): k for k in entries}
    # Re-use an existing key with the same English text
    for k, v in entries.items():
        if v["en"] == text and k.startswith(prefix):
            key = k
            break
    else:
        base, n = key, 2
        # .NET resource names are case-insensitive: compare lower-cased
        while key.lower() in lower and entries[lower[key.lower()]]["en"] != text:
            key = "%s_%d" % (base, n)
            n += 1
        entries[key] = {"en": text, "zh": None}
    occurrences.append({
        "kind": kind, "key": key, "file": file,
        "start": start, "end": end, "old": old_repr,
    })


def scan_xaml(path):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    src = open(path, encoding="utf-8-sig").read()
    occ = []
    attr_re = re.compile(r'\b(%s)="([^"]*)"' % "|".join(XAML_TEXT_ATTRS))
    for m in attr_re.finditer(src):
        val = sax.unescape(m.group(2))
        if not val.strip() or "{" in val:
            continue
        if val in SKIP_TEXTS:
            continue
        if len(re.findall(r"[A-Za-z]", val)) < 2:
            continue
        # value span inside the attribute
        add_entry(entries, occ, "xaml", val, rel, m.start(2), m.end(2), m.group(0))
    text_re = re.compile(r">([^<>{}]*[A-Za-z]{2,}[^<>{}]*)<")
    for m in text_re.finditer(src):
        val = sax.unescape(m.group(1)).strip()
        if not val or val in SKIP_TEXTS:
            continue
        add_entry(entries, occ, "xaml_text", val, rel, m.start(1), m.end(1), m.group(0))
    return occ


def scan_cs_attrs(path):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    src = open(path, encoding="utf-8-sig").read()
    occ = []
    attr_re = re.compile(r'\[(Description|Category|DisplayName)\("((?:[^"\\]|\\.)*)"\)\]')
    kinds = {"Description": "desc", "Category": "cat", "DisplayName": "name"}
    for m in attr_re.finditer(src):
        raw = m.group(2)
        val = raw.replace('\\"', '"').replace("\\\\", "\\")
        if not val.strip():
            continue
        # single letters / flag codes are robocopy switches, never translate
        if len(val) <= 3 and " " not in val:
            continue
        add_entry(entries, occ, kinds[m.group(1)], val, rel, m.start(2), m.end(2), m.group(0))
    return occ


entries = load_existing()
occurrences = []
for f in XAML_FILES:
    occurrences += scan_xaml(os.path.join(ROOT, f))
for f in CS_ATTR_FILES:
    occurrences += scan_cs_attrs(os.path.join(ROOT, f))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(entries, f, ensure_ascii=False, indent=1, sort_keys=True)
with open(OCC, "w", encoding="utf-8", newline="\n") as f:
    json.dump(occurrences, f, ensure_ascii=False, indent=1)

missing = [k for k, v in entries.items() if not v.get("zh")]
print("keys: %d, occurrences: %d, untranslated: %d" % (len(entries), len(occurrences), len(missing)))
