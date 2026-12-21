# -*- coding: utf-8 -*-
"""Apply Simplified Chinese UI text replacements to the checked-out exo sources.

Usage: python3 zh_patch.py <app-source-dir>   (default: app/EXO/EXO)
"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zh_patch_data as D


def replace_all(text, old, new):
    n = text.count(old)
    if n:
        text = text.replace(old, new)
    return text, n


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join("app", "EXO", "EXO")
    files = {}
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f.endswith(".swift"):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, root).replace("\\", "/")
                with open(p, encoding="utf-8") as fh:
                    files[rel] = fh.read()

    changed = set()
    misses = []

    # 1) SwiftUI literal-string translations, restricted to the Views/ tree.
    for rel, s in files.items():
        if not rel.startswith("Views/"):
            continue
        new = s
        for k, v in D.VIEWS_LITERALS.items():
            lit = '"' + k + '"'
            new, _ = replace_all(new, lit, '"' + v + '"')
        if new != s:
            files[rel] = new
            changed.add(rel)

    # 2) Explicit per-file replacements for strings that are not looked up via
    #    LocalizedStringKey (NSMenuItem titles, NSAlert texts, window titles,
    #    plain String parameters, status labels...).
    for rel, old, new in D.EXTRAS:
        if rel not in files:
            misses.append(("missing-file", rel, old[:60]))
            continue
        if old.startswith('"') and old.endswith('"') and not (
            new.startswith('"') and new.endswith('"')
        ):
            misses.append(("bad-replacement-quoting", rel, old[:80]))
            continue
        s = files[rel]
        n = s.count(old)
        if n == 0:
            misses.append(("no-match", rel, old[:80]))
            continue
        files[rel] = s.replace(old, new)
        changed.add(rel)

    for rel in changed:
        with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
            fh.write(files[rel])

    print("zh_patch: changed files:", len(changed))
    if misses:
        print("zh_patch: MISMATCHES:", len(misses))
        for kind, rel, sample in misses:
            print("  [%s] %s :: %s" % (kind, rel, sample))
        sys.exit(1)
    print("zh_patch: OK")


if __name__ == "__main__":
    main()
