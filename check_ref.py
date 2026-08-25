#!/usr/bin/env python3
"""Third proofreading pass: the unit numbers quoted inside the text.

The book constantly says things like 「78「〜ので」と おなじ」. If the number
and the thing it names disagree, the learner is sent to the wrong page.
This compares every quoted reference against the real title of that unit.

    python3 check_ref.py
"""
import importlib, io, os, re, sys, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from plan124 import ORDER
from check import plain

TITLE = {no: title for no, kind, key, title, stem in ORDER}
NUM = re.compile(r"(?<![0-9])(\d{2,3})(?![0-9])")
# a number followed by one of these is a quantity, not a cross-reference
UNIT_WORD = re.compile(r"^(分|時|年|歳|人|問|点|字|回|円|パーセント|％|%|"
                       r"ページ|さい|ぷん|ふん|じ|にち|日|月|かい|台|本)")


def grams(s, n=2):
    s = re.sub(r"[〜～\s・（）()「」『』]", "", s)
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def prose_of(p):
    out = []
    if p.get("use"):
        out.append(("つかいかた", p["use"][0]))
    if p.get("intro"):
        out.append(("intro", p["intro"][0]))
    for blk in p.get("pattern", []):
        if isinstance(blk, str) and blk.startswith("NOTE:"):
            out.append(("注記", blk[5:]))
    # `blocks` are the number / kana / exam tables — full of digits that are
    # data, not cross-references. Nothing useful to check there.
    return out


def main():
    rows = []
    for f in sorted(os.listdir(HERE)):
        if not re.fullmatch(r"data_\d+\.py", f):
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                mod = importlib.import_module(f[:-3])
        except Exception as e:
            print(f"[読み込み失敗] {f}: {e!r}")
            continue
        for dname, p in vars(mod).items():
            if not (isinstance(p, dict) and "no" in p):
                continue
            here = p["no"]
            for label, raw in prose_of(p):
                s = plain(raw)
                for m in NUM.finditer(s):
                    n = m.group(1)
                    tail = s[m.end():m.end() + 6]
                    if UNIT_WORD.match(tail):
                        continue
                    if n not in TITLE or n == here:
                        continue
                    ctx = s[max(0, m.start() - 12):m.end() + 18]
                    # does the surrounding text name what that unit is about?
                    if grams(TITLE[n]) & grams(ctx):
                        continue
                    rows.append((here, label, n, TITLE[n], ctx))

    for here, label, n, title, ctx in rows:
        print(f"[単元{here} {label}] 「{n}」= {title}\n"
              f"        本文: …{ctx}…")
    print(f"\n--- 要確認 {len(rows)} 件"
          f"（数量表現は除外済み。引用語と単元名が一致しないものだけ）")


if __name__ == "__main__":
    main()
