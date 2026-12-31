#!/usr/bin/env python3
"""Regenerate Properties/Strings.resx, Strings.zh-CN.resx and Strings.Designer.cs
from localization/strings.json (no source rewriting).

    python tools/gen_resx.py

Note: .NET resource names are CASE-INSENSITIVE, so two keys that differ only by
case (e.g. Ui_Stop / Ui_STOP) silently collapse into one. The scan script
prevents that; this script asserts it.
"""
import json
import os
import subprocess
import sys
import collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from localize_apply import write_resx  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRINGS = os.path.join(ROOT, "localization", "strings.json")


def main():
    entries = json.load(open(STRINGS, encoding="utf-8"))
    seen = collections.defaultdict(list)
    for k in entries:
        seen[k.lower()].append(k)
    dups = [v for v in seen.values() if len(v) > 1]
    if dups:
        raise SystemExit("case-insensitive key collision: %s" % dups)
    missing = [k for k, v in entries.items() if not v.get("zh")]
    if missing:
        raise SystemExit("untranslated keys: %s" % missing[:10])
    write_resx(os.path.join(ROOT, "Properties", "Strings.resx"), entries, "en")
    write_resx(os.path.join(ROOT, "Properties", "Strings.zh-CN.resx"), entries, "zh")
    subprocess.check_call([sys.executable, os.path.join(ROOT, "tools", "gen_strings_designer.py")])
    print("regenerated resx + designer for %d keys" % len(entries))


if __name__ == "__main__":
    main()
