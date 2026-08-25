#!/usr/bin/env python3
"""Regenerate CONTENTS.md from units.json so the 目次 can never drift."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

d = json.load(open(os.path.join(ROOT, "units.json"), encoding="utf-8"))
U = d["units"]
n5 = sum(1 for u in U if u["level"] == "N5")
n4 = sum(1 for u in U if u["level"] == "N4")
other = len(U) - n5 - n4

L = [f'# {d["title"]} — {d["total_units"]}単元 目次', "",
     f'全 {d["total_units"]} 単元 / {d["total_pages"]} ページ　'
     f'N5 {n5}・N4 {n4}・巻末 {other}', "",
     "| No | 単元 | ページ | Lv | JFT | 場面 |",
     "|---|---|---|---|---|---|"]

chapter = None
for u in U:
    if u["chapter"] != chapter:
        chapter = u["chapter"]
        L.append(f'| | **{chapter}** | | | | |')
    p = u["pages"]
    pg = f'{p["start"]}' if p["count"] == 1 else f'{p["start"]}–{p["start"]+p["count"]-1}'
    L.append(f'| {u["no"]} | {u["title_jp"]} | {pg} | {u["level"]} | '
             f'{"●" if u["jft_basic"] else ""} | {"・".join(u["scenes"])} |')

L += ["", "場面タグ：" + " / ".join(d["scene_tags"]), "",
      "各単元の相互参照は、かならず前の単元を指すように並べてあります。", ""]

with open(os.path.join(ROOT, "CONTENTS.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(L))
print("CONTENTS.md:", len(U), "units,", d["total_pages"], "pages")
