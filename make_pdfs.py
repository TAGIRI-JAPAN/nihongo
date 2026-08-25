#!/usr/bin/env python3
"""Split the book into the PDFs the website offers for download.

    python3 make_pdfs.py

Produces ../dist/pdf/:
    golden-rules-full.pdf      the whole book
    ch00 … ch11 / kanmatsu     one file per chapter
    n5.pdf / n4.pdf            everything at that level
    scene-mensetsu.pdf …       one file per situation tag
and writes ../downloads.json, which the site uses to build its buttons.
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIST = os.path.join(ROOT, "dist")
OUT = os.path.join(DIST, "pdf")
sys.path.insert(0, HERE)

SCENE_SLUG = {"面接": "mensetsu", "仕事": "shigoto", "学校": "gakkou",
              "買い物": "kaimono", "食事": "shokuji", "道・交通": "michi",
              "病院": "byouin", "役所": "yakusho", "電話メール": "denwa",
              "友だち": "tomodachi", "文字": "moji"}
CH_SLUG = {"序章 文字": "ch00", "第1章 基本の文": "ch01",
           "第2章 きもちを つたえる": "ch02", "第3章 すき・くらべる": "ch03",
           "第4章 ようす・すいそく": "ch04", "第5章 時・文を つなぐ": "ch05",
           "第6章 動詞の かたち": "ch06", "第7章 する・させる・される": "ch07",
           "第8章 たのむ・きんし": "ch08", "第9章 すすめる・あいさつ": "ch09",
           "第10章 ていどの ことば": "ch10", "第11章 敬語": "ch11",
           "巻末": "kanmatsu"}


def build(src, units, path, title):
    import pymupdf
    d = pymupdf.open()
    toc, page = [], 1
    for u in units:
        a = u["pages"]["start"] - 1
        n = u["pages"]["count"]
        d.insert_pdf(src, from_page=a, to_page=a + n - 1)
        toc.append((1, f'{u["no"]}  {u["title_jp"]}', page))
        page += n
    d.set_toc(toc)
    d.set_metadata({"title": f"{title} — TAKANE-SHIKI GOLDEN RULES"})
    try:
        d.subset_fonts()
    except Exception:
        pass
    d.save(path, garbage=4, deflate=True, clean=True)
    d.close()
    return os.path.getsize(path)


def main():
    import pymupdf
    os.makedirs(OUT, exist_ok=True)
    meta = json.load(open(os.path.join(ROOT, "units.json"), encoding="utf-8"))
    U = meta["units"]
    src = pymupdf.open(os.path.join(DIST, "TAKANE_GOLDEN_RULES_124.pdf"))

    groups = []                       # (slug, label, sublabel, units)
    groups.append(("golden-rules-full", "ぜんぶ", "全124単元", U))
    for lv in ("N5", "N4"):
        groups.append((lv.lower(), lv, f"{lv}の単元だけ",
                       [u for u in U if u["level"] == lv]))
    seen = []
    for u in U:
        if u["chapter"] not in seen:
            seen.append(u["chapter"])
    for ch in seen:
        us = [u for u in U if u["chapter"] == ch]
        slug = CH_SLUG.get(ch, "ch")
        # 第1章 is 27 units / 112 pages — far too big to download on a phone,
        # so it goes out in three pieces.
        if len(us) > 20:
            for k in range(0, len(us), 9):
                part = us[k:k + 9]
                groups.append((f"{slug}{chr(97 + k // 9)}",
                               f'{ch}（{part[0]["no"]}–{part[-1]["no"]}）',
                               f'{len(part)}単元', part))
        else:
            groups.append((slug, ch, f'{us[0]["no"]}–{us[-1]["no"]}', us))
    # only the situation sets that are a genuinely smaller slice than the book
    for tag in ("面接", "買い物", "病院", "役所", "電話メール"):
        us = [u for u in U if tag in u["scenes"]]
        if us and sum(x["pages"]["count"] for x in us) < 70:
            groups.append((f"scene-{SCENE_SLUG[tag]}", tag, f"{len(us)}単元", us))

    index = {"chapters": [], "levels": [], "scenes": [], "full": None}
    for slug, label, sub, us in groups:
        path = os.path.join(OUT, slug + ".pdf")
        size = (os.path.getsize(path) if os.path.exists(path)
                else build(src, us, path, label))
        pages = sum(u["pages"]["count"] for u in us)
        row = {"slug": slug, "file": f"pdf/{slug}.pdf", "label": label,
               "sub": sub, "units": len(us), "pages": pages,
               "mb": round(size / 1048576, 1),
               "from": us[0]["no"], "to": us[-1]["no"]}
        if slug == "golden-rules-full":
            index["full"] = row
        elif slug in ("n5", "n4"):
            index["levels"].append(row)
        elif slug.startswith("scene-"):
            index["scenes"].append(row)
        else:
            index["chapters"].append(row)
        print(f"{slug:24} {pages:>3}p  {row['mb']:>5} MB  {label}")

    with open(os.path.join(ROOT, "downloads.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"\n{len(groups)} files, {total/1048576:.0f} MB total")


if __name__ == "__main__":
    main()
