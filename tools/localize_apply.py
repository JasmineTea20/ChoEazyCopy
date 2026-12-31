#!/usr/bin/env python3
"""Apply the localization: rewrite sources, regenerate resx + Strings.Designer.cs.

    python tools/localize_apply.py

Reads:
  localization/strings.json      (key -> {en, zh})
  localization/occurrences.json  (where each key is used, from localize_scan.py)
Writes:
  Properties/Strings.resx        (neutral = English)
  Properties/Strings.zh-CN.resx  (Simplified Chinese)
  Properties/Strings.Designer.cs (static properties, via tools/gen_strings_designer.py)
  + rewrites the XAML attribute / C# attribute occurrences in place
"""
import json
import os
import re
import subprocess
import sys
import xml.sax.saxutils as sax

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRINGS = os.path.join(ROOT, "localization", "strings.json")
OCC = os.path.join(ROOT, "localization", "occurrences.json")

HEADER = """<?xml version="1.0" encoding="utf-8"?>
<root>
  <resheader name="resmimetype"><value>text/microsoft-resx</value></resheader>
  <resheader name="version"><value>2.0</value></resheader>
  <resheader name="reader"><value>System.Resources.ResXResourceReader, System.Windows.Forms, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089</value></resheader>
  <resheader name="writer"><value>System.Resources.ResXResourceWriter, System.Windows.Forms, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089</value></resheader>
"""


def xml_escape(s):
    return sax.escape(s, {'"': "&quot;"})


def write_resx(path, entries, lang):
    lines = [HEADER.rstrip("\n")]
    for key in sorted(entries):
        val = entries[key].get(lang)
        if val is None:
            continue
        lines.append('  <data name="%s" xml:space="preserve">' % key)
        lines.append("    <value>%s</value>" % xml_escape(val))
        lines.append("  </data>")
    lines.append("</root>")
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(lines) + "\n")


def main():
    entries = json.load(open(STRINGS, encoding="utf-8"))
    missing = [k for k, v in entries.items() if not v.get("zh")]
    if missing:
        print("ERROR: %d keys have no zh translation: %s" % (len(missing), missing[:10]))
        sys.exit(1)

    # 1. resx
    write_resx(os.path.join(ROOT, "Properties", "Strings.resx"), entries, "en")
    write_resx(os.path.join(ROOT, "Properties", "Strings.zh-CN.resx"), entries, "zh")

    # 2. designer
    subprocess.check_call([sys.executable, os.path.join(ROOT, "tools", "gen_strings_designer.py")])

    # 3. rewrite sources
    occs = json.load(open(OCC, encoding="utf-8"))
    by_file = {}
    for o in occs:
        if o["kind"] == "xaml_text":
            continue  # inline text nodes are converted to Text= manually
        by_file.setdefault(o["file"], []).append(o)

    for rel, items in by_file.items():
        path = os.path.join(ROOT, rel)
        raw = open(path, "rb").read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        changed = 0
        for o in sorted(items, key=lambda x: x["start"], reverse=True):
            s, e = o["start"], o["end"]
            kind = o["kind"]
            if kind == "xaml":
                new = "{x:Static Properties:Strings.%s}" % o["key"]
            elif kind == "desc":
                new = '[LocalizedDescription("%s")]' % o["key"]
            elif kind == "cat":
                new = '[LocalizedCategory("%s")]' % o["key"]
            elif kind == "name":
                new = '[LocalizedDisplayName("%s")]' % o["key"]
            else:
                raise SystemExit("unknown kind %r" % kind)
            # for attribute kinds the span covers only the quoted literal inside
            # [Description("...")], so we must also swap the attribute name
            if kind in ("desc", "cat", "name"):
                attr_name = {"desc": "Description", "cat": "Category", "name": "DisplayName"}[kind]
                # locate the attribute name just before the quote
                prefix_start = text.rfind("[", 0, s)
                old = text[prefix_start:e + 2]
                if not old.startswith("[%s(" % attr_name):
                    raise SystemExit("unexpected attribute text %r in %s" % (old, rel))
                text = text[:prefix_start] + new + text[e + 3:]
            else:
                text = text[:s] + new + text[e:]
            changed += 1
        data = text.encode("utf-8")
        if bom:
            data = b"\xef\xbb\xbf" + data
        open(path, "wb").write(data)
        print("rewrote %s: %d occurrences" % (rel, changed))


if __name__ == "__main__":
    main()
