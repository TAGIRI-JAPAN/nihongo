#!/usr/bin/env python3
"""Fourth proofreading pass: does the romaji actually read the Japanese?

Every kanji in the book carries furigana, so the exact reading of every
sentence is already in the source. This rebuilds the reading, romanises it,
and compares it with the romaji line the learner is given.

    python3 check_romaji.py
"""
import difflib, importlib, io, os, re, sys, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

RUBY = re.compile(r"<ruby>(.*?)<rt>(.*?)</rt></ruby>", re.S)
TAG = re.compile(r"<[^>]*>")

Y = {"ゃ": "ya", "ゅ": "yu", "ょ": "yo"}
DIG = {"き": "k", "ぎ": "g", "し": "sh", "じ": "j", "ち": "ch", "に": "n",
       "ひ": "h", "び": "b", "ぴ": "p", "み": "m", "り": "r"}
K = {
 "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
 "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
 "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
 "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
 "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
 "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
 "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
 "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
 "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
 "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
 "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
 "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
 "や": "ya", "ゆ": "yu", "よ": "yo",
 "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
 "わ": "wa", "を": "wo", "ん": "n",
 "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
}
KATA = {chr(c): chr(c - 0x60) for c in range(0x30A1, 0x30F7)}


def reading(html):
    """The Japanese as it is actually pronounced, in kana."""
    s = RUBY.sub(lambda m: m.group(2).replace(" ", ""), str(html))
    s = TAG.sub("", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&")
    return s


def romanise(kana):
    s = "".join(KATA.get(c, c) for c in kana)
    out, i = [], 0
    while i < len(s):
        c = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if c == "っ":
            j = i + 1
            if j < len(s) and s[j] in K:
                nx = K[s[j]]
                out.append(nx[0])
            i += 1
            continue
        if c == "ー":
            out.append(out[-1][-1] if out and out[-1] else "")
            i += 1
            continue
        if c in DIG and nxt in Y:
            out.append(DIG[c] + Y[nxt] if c not in "しじち"
                       else {"し": "sh", "じ": "j", "ち": "ch"}[c] + Y[nxt][1:])
            i += 2
            continue
        if c in K:
            out.append(K[c])
            i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def norm(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]", "", s)
    return s


def particles(kana):
    """は/へ as particles are read wa/e. They only ever appear that way at the
    end of a spaced 文節 in this book, which makes them safe to convert."""
    out = []
    for tok in re.split(r"([ 　])", kana):
        if tok in (" ", "　"):
            out.append(tok)
        elif tok.endswith("は") and len(tok) > 1:
            out.append(tok[:-1] + "わ")
        elif tok.endswith("へ") and len(tok) > 1:
            out.append(tok[:-1] + "え")
        else:
            out.append(tok)
    return "".join(out)


def compare(jp, ro):
    kana = particles(reading(jp))
    mine = norm(romanise(kana))
    given = norm(ro)
    if mine == given:
        return None
    r = difflib.SequenceMatcher(None, mine, given).ratio()
    return r, kana.strip(), mine, given


def main():
    bad, digits, n = [], 0, 0
    for f in sorted(os.listdir(HERE)):
        if not re.fullmatch(r"data_\d+\.py", f):
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            mod = importlib.import_module(f[:-3])
        for dname, p in vars(mod).items():
            if not (isinstance(p, dict) and "no" in p):
                continue
            pairs = []
            if p.get("basic"):
                pairs.append(("基本", p["basic"]))
            for i, e in enumerate(p.get("examples", []), 1):
                if e[0] == "QA":
                    pairs.append((f"例{i}Q", e[1]))
                    pairs.append((f"例{i}A", e[2]))
                else:
                    pairs.append((f"例{i}", e))
            for i, a in enumerate(p.get("answers", []), 1):
                pairs.append((f"答{i}", a))
            for label, t in pairs:
                jp, ro = t[0], t[1]
                if re.search(r"[0-9]", reading(jp)):
                    digits += 1
                    continue
                n += 1
                res = compare(jp, ro)
                if res and res[0] < 0.93:
                    bad.append((p["no"], dname, label, *res))

    bad.sort(key=lambda x: x[3])
    for no, dname, label, ratio, kana, mine, given in bad:
        print(f"[単元{no} {label}]  一致 {ratio:.2f}\n"
              f"    かな   {kana}\n"
              f"    読むと {mine}\n"
              f"    紙面は {given}")
    print(f"\n--- {len(bad)} 件 / 照合 {n} 文（数字を含む {digits} 文は目視）")


if __name__ == "__main__":
    main()
