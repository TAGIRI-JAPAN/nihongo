#!/usr/bin/env python3
"""Proofreader. Finds broken Japanese conjugation and JP/romaji disagreement
across every unit, without rendering anything.

    python3 check.py
"""
import importlib, io, os, re, sys, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RT = re.compile(r"<rt>.*?</rt>", re.S)
TAG = re.compile(r"<[^>]+>")
ENT = {"&nbsp;": " ", "&amp;": "&", "&#39;": "'", "&quot;": '"',
       "&lt;": "<", "&gt;": ">", "&#8594;": "→"}


def plain(s):
    """HTML with ruby -> the Japanese a reader actually sees (no furigana)."""
    s = RT.sub("", str(s))
    s = TAG.sub("", s)
    for k, v in ENT.items():
        s = s.replace(k, v)
    return s.strip()


# ---------------------------------------------------------------- rule set

# after these endings only these characters may legally follow
AFTER = {
    "ます": "。、？！?かがけからのでとねよ」）　 ",
    "ました": "。、？！?かがけからのでとねよ」）　 ",
    "ません": "。、？！?かがけからのでとねよで」）　 ",
    "ましょう": "。、？！?かねよ」）　 ",
    "です": "。、？！?かがけからのでとねよ」）　 ",
    "でした": "。、？！?かがけからのでとねよ」）　 ",
}
# outright impossible strings
BAD = ["ないかった", "ますない", "ますませ", "ますました", "ますません",
       "ますます", "ますでした", "ませんました", "たいたい", "ってました",
       "ますて", "ましたた", "ないない", "てて ", "をを", "がが",
       "てましょう", "ますくだ", "ますおき", "ますない", "ますおい",
       "ってあとで", "たいです か", "ますましょう"]

# romaji marker -> the Japanese that must be present
PAIRS = [
    ("masen deshita", ["ませんでした"]),
    ("masen ka",      ["ませんか"]),
    ("mashou",        ["ましょう"]),
    ("nakatta",       ["なかった"]),
    ("kudasai",       ["ください"]),
    ("mashita",       ["ました", "でした"]),
    ("masen",         ["ません"]),
]


def check_sentence(jp, ro, en, where, out, limit=21.5):
    j, r = plain(jp), plain(ro).lower()
    rw = re.sub(r"[.,!?]", " ", r)

    for b in BAD:
        if b in j:
            out.append((where, "壊れた活用", f"「{b}」→ {j}"))

    for end, ok in AFTER.items():
        for m in re.finditer(re.escape(end), j):
            nxt = j[m.end():m.end() + 1]
            if nxt and nxt not in ok:
                # ましょう contains ます; skip the inner match
                if end == "ます" and j[m.start():m.start() + 4] == "ましょう":
                    continue
                if end == "ます" and j[m.start():m.start() + 3] == "ました":
                    continue
                if end == "ます" and j[m.start():m.start() + 3] == "ません":
                    continue
                if end == "です" and j[m.start():m.start() + 3] == "でした":
                    continue
                out.append((where, "活用のあと", f"「{end}{nxt}」→ {j}"))

    for marker, needs in PAIRS:
        has_ro = marker in rw
        has_jp = any(n in j for n in needs)
        if marker == "mashita" and "masen deshita" in rw:
            continue
        if marker == "masen" and ("masen ka" in rw or "masen deshita" in rw):
            continue
        if has_ro and not has_jp:
            out.append((where, "ローマ字と不一致",
                        f"ローマ字 {marker} / 日本語 {j}"))

    # reverse direction: past tense in Japanese must show in the romaji
    if "ました" in j and "mash" not in rw and "masen deshita" not in rw:
        out.append((where, "ローマ字と不一致", f"日本語は過去 / romaji {r}"))
    if j.endswith("ます。") and re.search(r"mashita\b", rw):
        out.append((where, "ローマ字と不一致", f"日本語 {j} / romaji {r}"))

    # a question mark in one language only
    q_jp = j.rstrip("。").endswith("か") or "？" in j
    q_ro = rw.rstrip().endswith("ka") or "?" in r
    if q_jp != q_ro:
        out.append((where, "疑問文のズレ", f"{j} / {r}"))

    # length -> will it wrap in the 52% column?
    w = max((sum(0.5 if c in " 　" else 1 for c in seg)
             for seg in re.split(r"[ 　]", j)), default=0)
    if w > limit:
        out.append((where, "文節が長い", f"{w:.0f}字 {j}"))


def dicts_in(mod):
    for name, v in vars(mod).items():
        if isinstance(v, dict) and "examples" in v and "no" in v:
            yield name, v


def main():
    out = []
    files = sorted(f for f in os.listdir(HERE)
                   if re.fullmatch(r"data_\d+\.py", f))
    for f in files:
        name = f[:-3]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                mod = importlib.import_module(name)
        except Exception as e:
            out.append((f, "読み込み失敗", repr(e)))
            continue
        for dname, p in dicts_in(mod):
            no = p["no"]
            if p.get("basic"):
                check_sentence(*p["basic"][:3], f"{no} {dname} 基本", out)
            for i, e in enumerate(p["examples"], 1):
                if e[0] == "QA":
                    check_sentence(*e[1][:3], f"{no} {dname} 例{i}Q", out)
                    check_sentence(*e[2][:3], f"{no} {dname} 例{i}A", out)
                else:
                    check_sentence(*e[:3], f"{no} {dname} 例{i}", out)
            for a in p.get("answers", []):
                check_sentence(*a[:3], f"{no} {dname} 答え", out)
            # the explanation and the pattern notes are prose, so only the
            # "this string cannot exist in Japanese" rules apply
            prose = [("つかいかた", p["use"][0])] if p.get("use") else []
            for blk in p.get("pattern", []):
                if isinstance(blk, str) and blk.startswith("NOTE:"):
                    prose.append(("注記", blk[5:]))
                elif isinstance(blk, list):
                    for cell in blk:
                        if isinstance(cell, tuple):
                            prose.append(("パターン", cell[0]))
            for label, s in prose:
                j = plain(s)
                for b in BAD:
                    if b in j:
                        out.append((f"{no} {dname} {label}", "壊れた活用",
                                    f"「{b}」→ {j[:60]}"))
                # a polite ending glued straight onto another verb ending is
                # always the string-substitution bug (ますない / ますました / ますくだ…)
                for m in re.finditer(r"(ます|ました|ません)(ない|まし|ませ|くだ|おき|おい|てく|なか)", j):
                    out.append((f"{no} {dname} {label}", "壊れた活用",
                                f"「{m.group(0)}」→ {j[:60]}"))

    order = {"壊れた活用": 0, "活用のあと": 1, "ローマ字と不一致": 2,
             "疑問文のズレ": 3, "文節が長い": 4}
    out.sort(key=lambda x: (order.get(x[1], 9), x[0]))
    for where, kind, msg in out:
        print(f"[{kind}] {where}: {msg}")
    print(f"\n--- {len(out)} 件")
    from collections import Counter
    for k, v in Counter(x[1] for x in out).most_common():
        print(f"    {k}: {v}")


if __name__ == "__main__":
    main()
