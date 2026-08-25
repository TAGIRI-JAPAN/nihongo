#!/usr/bin/env python3
"""Write book.json — every page of the book as data, for the website to read.

    python3 make_book.py        -> ../book.json
"""
import contextlib, importlib, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from plan124 import ORDER
from levels import LEVEL
from scenes import S
from build_all import CHAPTERS

RT = re.compile(r"<rt>.*?</rt>", re.S)
TAG = re.compile(r"<[^>]*>")


def strip(s):
    return TAG.sub("", RT.sub("", str(s))).replace("&nbsp;", " ")


def quad(t):
    return {"jp": str(t[0]), "ro": t[1], "en": t[2], "si": t[3]}


def trio(t):
    return {"jp": str(t[0]), "en": t[1], "si": t[2]}


def pattern_of(p):
    out = []
    for blk in p.get("pattern", []):
        if blk == "ARROW":
            out.append({"t": "arrow"})
        elif isinstance(blk, str) and blk.startswith("NOTE:"):
            out.append({"t": "note", "html": blk[5:]})
        elif isinstance(blk, list):
            cells = []
            for c in blk:
                if c == "BLANK":
                    cells.append({"t": "blank"})
                elif c == "TO":
                    cells.append({"t": "to"})
                elif isinstance(c, tuple):
                    cells.append({"t": "cell", "jp": str(c[0]), "ro": c[1],
                                  "hi": bool(len(c) > 2 and c[2])})
            out.append({"t": "row", "cells": cells})
    return out


def examples_of(p):
    out, n = [], p.get("start", 0)
    for e in p.get("examples", []):
        n += 1
        if e[0] == "QA":
            out.append({"n": n, "q": quad(e[1]), "a": quad(e[2])})
        else:
            out.append({"n": n, **quad(e)})
    return out


def page_of(p, dname):
    skip = set(p.get("skip", ()))
    d = {"tag": p.get("tag"), "title_jp": p["title_jp"],
         "title_ro": p.get("title_ro", ""), "foot": p.get("foot", "")}
    if p.get("blocks"):                      # reference page (build2)
        d["kind"] = "ref"
        if p.get("intro"):
            d["intro"] = trio(p["intro"])
        d["html"] = "".join(str(b) for b in p["blocks"])
        return d
    d["kind"] = "pattern"
    if p.get("basic") and "basic" not in skip:
        d["basic"] = quad(p["basic"])
    if p.get("use") and "use" not in skip:
        d["use"] = trio(p["use"])
    if "pattern" not in skip:
        d["pattern"] = pattern_of(p)
    d["examples"] = examples_of(p)
    if p.get("answers"):
        d["answers_label"] = p.get("answers_label", ("", ""))[0]
        d["answers"] = [quad(a) for a in p["answers"]]
    return d


def main():
    units, chapter = [], None
    stems_by_unit = {}
    for no, kind, key, title, stem in ORDER:
        with contextlib.redirect_stdout(io.StringIO()):
            mod = importlib.import_module(f"data_{no}")
        # keep the same order the renderer uses
        src = open(os.path.join(HERE, f"data_{no}.py"), encoding="utf-8").read()
        names = re.findall(r"\(\s*(P[A-Za-z0-9_]*)\s*,\s*[\"']", src)
        if not names:
            names = [n for n, v in vars(mod).items()
                     if isinstance(v, dict) and "no" in v]
        pages = []
        for n in names:
            p = getattr(mod, n, None)
            if isinstance(p, dict) and "no" in p:
                pages.append(page_of(p, n))
        if no in CHAPTERS:
            chapter = CHAPTERS[no]
        lv, jft = LEVEL[no]
        units.append({"no": no, "chapter": chapter, "title": title,
                      "level": lv, "jft": jft, "scenes": S.get(no, []),
                      "pages": pages})
        stems_by_unit[no] = len(pages)

    out = {"title": "TAKANE-SHIKI GOLDEN RULES",
           "total_units": len(units),
           "total_pages": sum(stems_by_unit.values()),
           "scene_tags": sorted({t for v in S.values() for t in v}),
           "units": units}
    path = os.path.join(ROOT, "book.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"book.json: {len(units)} units, {out['total_pages']} pages, "
          f"{os.path.getsize(path)//1024} KB")


if __name__ == "__main__":
    main()
