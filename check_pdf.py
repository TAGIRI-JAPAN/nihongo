#!/usr/bin/env python3
"""Second proofreading pass, on the rendered pages.

Finds lines that wrap badly: a line whose tail spills onto the next line as
one or two orphan characters (…くださ / い), and small kana or punctuation
sitting at the start of a line (禁則処理違反).

    python3 check_pdf.py
"""
import glob, os, re, sys
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
NG_HEAD = "ぁぃぅぇぉっゃゅょァィゥェォッャュョー、。」）ー々"


def lines_of(page):
    for blk in page.get_text("dict")["blocks"]:
        if blk.get("type"):
            continue
        rows = []
        for ln in blk.get("lines", []):
            txt = "".join(sp["text"] for sp in ln["spans"])
            size = max((sp["size"] for sp in ln["spans"]), default=0)
            # only the text a reader actually reads: 基本フレーズ / 例文 / 答え /
            # シンハラ語 / つかいかた。furigana and pattern-box labels are excluded.
            if txt.strip() and any(abs(size - s) < 0.35
                                   for s in (15.5, 12.5, 12.0, 10.5, 9.2)):
                rows.append((txt, size, ln["bbox"]))
        if len(rows) > 1:
            yield rows


def main():
    stems = sorted(glob.glob(os.path.join(HERE, "*.pdf")))
    hits = []
    for f in stems:
        name = os.path.basename(f)[:-4]
        try:
            doc = pymupdf.open(f)
        except Exception:
            continue
        for pno, page in enumerate(doc, 1):
            for rows in lines_of(page):
                for i, (txt, size, bbox) in enumerate(rows):
                    if i == 0:
                        continue
                    t = txt.strip()
                    # a Japanese line that is only a tail of the previous word
                    jp = re.match(r"^[ぁ-んァ-ヴ一-龠]", t)
                    if jp and len(t) <= 3:
                        hits.append((name, f"{size:.0f}pt", f"…／{t}", rows[i - 1][0][-14:]))
                    elif t[0] in NG_HEAD:
                        hits.append((name, f"{size:.0f}pt", f"行頭に「{t[0]}」", rows[i - 1][0][-14:]))
        doc.close()

    for name, size, what, prev in hits:
        print(f"[{name}] {size} {what}   ←  …{prev}")
    print(f"\n--- {len(hits)} 件 / {len(stems)} ページ")


if __name__ == "__main__":
    main()
