#!/usr/bin/env python3
"""Fifth proofreading pass: furigana coverage.

The book promises a reading over every kanji. This finds any kanji in the
text a learner reads — 基本フレーズ, つかいかた, パターン, 注記, 例文, 答え —
that has no <ruby> on it. It also catches an f-string placeholder that was
written into a plain string and so prints as literal `{r(...)}` on the page.

    python3 check_ruby.py
"""
import importlib, io, os, re, sys, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RUBY = re.compile(r"<ruby>.*?</ruby>", re.S)
TAG = re.compile(r"<[^>]*>")
KANJI = re.compile(r"[一-鿿]")
LEAK = re.compile(r"\{r\(|\{[A-Z_][A-Z0-9_]*\}")


def pieces(p):
    out = []
    for key in ("use", "intro"):
        if p.get(key):
            out.append((key, p[key][0]))
    for blk in p.get("pattern", []):
        if isinstance(blk, str) and blk.startswith("NOTE:"):
            out.append(("注記", blk[5:]))
        elif isinstance(blk, list):
            for cell in blk:
                if isinstance(cell, tuple):
                    out.append(("パターン", cell[0]))
    if p.get("basic"):
        out.append(("基本", p["basic"][0]))
    for i, e in enumerate(p.get("examples", []), 1):
        if e[0] == "QA":
            out += [(f"例{i}Q", e[1][0]), (f"例{i}A", e[2][0])]
        else:
            out.append((f"例{i}", e[0]))
    for i, a in enumerate(p.get("answers", []), 1):
        out.append((f"答{i}", a[0]))
    return out


def main():
    gaps, leaks = [], []
    for f in sorted(os.listdir(HERE)):
        if not re.fullmatch(r"data_\d+\.py", f):
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            mod = importlib.import_module(f[:-3])
        for dname, p in vars(mod).items():
            if not (isinstance(p, dict) and "no" in p):
                continue
            for label, s in pieces(p):
                s = str(s)
                if LEAK.search(s):
                    leaks.append((p["no"], label, s[:70]))
                bare = KANJI.findall(TAG.sub("", RUBY.sub("", s)))
                if bare:
                    gaps.append((p["no"], label, "".join(sorted(set(bare))),
                                 TAG.sub("", RUBY.sub("", s))[:44]))

    for no, label, s in leaks:
        print(f"[置換もれ] 単元{no} {label}: {s}")
    for no, label, k, ctx in gaps:
        print(f"[ふりがな無し] 単元{no} {label}: 「{k}」 … {ctx}")
    print(f"\n--- 置換もれ {len(leaks)} 件 / ふりがな無し {len(gaps)} 件")


if __name__ == "__main__":
    main()
