# -*- coding: utf-8 -*-
"""Build the self-hosted static site: a light index loaded once, plus per-decade
detail shards fetched only when a record is opened. Nothing is dropped."""
import re, json, os, shutil, collections

SRC = "data/data.json"
OUT = "site"
# Only rendered inside an opened record. Everything else has to stay in the index:
# the search haystack is built from technique, material, inventory number, collection,
# category and date label, so moving those out would silently empty those searches.
# mi/oi/url only ever build the "source record" links in the detail panel.
# url stays in the index: a gallery row links to the gallery from the list itself,
# before any shard is fetched. 4,222 short strings, about 250 KB.
DETAIL = {"d", "de", "dm", "mem", "mi", "oi", "im"}

d = json.load(open(SRC, encoding="utf-8"))
W, A = d["works"], d["artists"]

# the six similar artists (data/similar.py) live beside the dataset, not in it
if os.path.exists("data/similar.json"):
    for _i, _s in json.load(open("data/similar.json", encoding="utf-8")).items(): A[int(_i)]["sim"] = _s

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(f"{OUT}/data/detail", exist_ok=True)

# static/ is copied in verbatim. The rmtree above removes everything in site/, so
# files that must persist — the Search Console verification file, a CNAME for a
# custom domain — cannot simply be placed there; they live in static/ and land here.
if os.path.isdir("static"):
    for name in os.listdir("static"):
        if name == "README.md": continue
        shutil.copy2(os.path.join("static", name), os.path.join(OUT, name))
        print(f"  static -> site/{name}")

import sys; sys.path.insert(0, "data")
from shape_of import shape_of

def shard_of(w):
    return str(w["y"] // 10 * 10) if w.get("y") is not None else "und"

# works that look like this (data/lookalikes.py): by key there, by position here, into
# the record's shard; and every pictured work's address into pics.json, the one file
# the wall and the look-alike rows read their pictures from
_key = lambda w: w.get("k") or re.sub(r"[^A-Z0-9:]", "", (w.get("nu") or "").upper())
_kidx = {_key(w): i for i, w in enumerate(W) if _key(w)}
LA = {}
if os.path.exists("data/lookalikes.json"):
    for k, ks in json.load(open("data/lookalikes.json", encoding="utf-8")).items():
        if k in _kidx: LA[_kidx[k]] = [_kidx[x] for x in ks if x in _kidx]
# a work's sales history (data/sales_history.py): the other records of the same picture,
# by position, and the Auctionet lots, as facts and links -- into each member's shard
SH, CITY = {}, {}
if os.path.exists("data/sales_history.json"):
    _sh = json.load(open("data/sales_history.json", encoding="utf-8")); CITY = _sh.get("city", {})
    for c in _sh["chains"]:
        ms = [_kidx[k] for k in c["w"] if k in _kidx]
        for i in ms:
            if len(ms) + len(c["x"]) < 2: continue
            SH[i] = {"m": c["m"], "x": [j for j in ms if j != i]} | ({"f": c["x"]} if c["x"] else {})
# ...a lighter copy where there is one (data/thumbs.py: a gallery's 768px copy, EKM's
# 480px preview for a MuIS scan): the tile is under 300 pixels wide; the opened record
# reads the full picture from its shard
from thumbs import thumbs
SMALL = thumbs(W)
pics = {i: SMALL.get(w["im"], w["im"]) for i, w in enumerate(W) if w.get("im")}
json.dump(pics, open(f"{OUT}/data/pics.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
# ...and each museum picture's taste (data/taste.py), for the landing wall's "for you" deal: the first 32 of its 48
# bytes (the main directions come first), by position. [n: uint32][gap to each position: uint32 x n][32 bytes x n],
# little-endian, fetched only by a browser that has saved or opened works
import base64, struct
TV = json.load(open("data/taste_vecs.json", encoding="utf-8")) if os.path.exists("data/taste_vecs.json") else {}
_tw = [(i, base64.b64decode(TV[w["im"]])[:32]) for i, w in enumerate(W) if w.get("im") in TV]
_gaps = [i - (_tw[j - 1][0] if j else 0) for j, (i, _) in enumerate(_tw)]
open(f"{OUT}/data/taste-wall.bin", "wb").write(struct.pack(f"<I{len(_tw)}I", len(_tw), *_gaps) + b"".join(v for _, v in _tw))

# the colour charts data/chart_side.py found in the museums' photographs: {picture: [side, fraction]}
import picture_cuts; CHARTS = picture_cuts.charts()   # and the cards marked by eye (hand_crops.json)

UNCHECKED = picture_cuts.unchecked(W, d["vocab"]["mu"])   # cu: may show a card, so not on the landing wall's first page

index, detail = [], collections.defaultdict(dict)
for i, w in enumerate(W):
    # the light record: nothing that is null, nothing the reader can infer -- the
    # position is the handle (w.i is set at load), a count of one is the default, a
    # dating label equal to the year is the year. A fifth of the file, gone.
    light = {k: v for k, v in w.items() if k not in DETAIL and k != "ir" and v is not None}
    if light.get("n") == 1: light.pop("n")
    if "yl" in light and str(light["yl"]) == str(light.get("y")): light.pop("yl")
    heavy = {k: v for k, v in w.items() if k in DETAIL}
    if LA.get(i): heavy["la"] = LA[i]
    if i in SH: heavy["sh"] = SH[i]
    if heavy:
        light["h"] = 1                               # this record has detail to fetch
        # the wall needs to know which records have a picture before any shard is
        # fetched; the address itself stays in the shard
        if heavy.get("im"):
            light["p"] = 1
            if i in UNCHECKED: light["cu"] = 1
            # ...and the tile's shape, height over width, so the wall lays out right on
            # the first paint: the photograph's own shape, or the record's dimensions
            # when the photograph's is unknown. Where data/chart_side.py found a colour
            # chart along one edge, the tile and the record show the photograph less
            # that band -- rs says which side, rf how much of the width or height -- and
            # the shape is the photograph's without it.
            rp, rw = w.get("ir"), shape_of(heavy.get("dm"))
            ch = CHARTS.get(heavy["im"])
            r = rp or rw
            if ch and rp:
                side, f = ch
                r = rp / (1 - f) if side in "lr" else rp * (1 - f)
                light["rs"] = side; light["rf"] = round(f * 100)
            if r: light["r"] = round(min(2.2, max(0.45, r)) * 100)
        detail[shard_of(w)][str(i)] = heavy
    index.append(light)

# Detail shards are kept under SHARD_MAX, so opening one record never waits on a whole
# decade (the 1970s were 2.4 MB, the undated 4.2 MB). First, an artist whose works in a
# dated decade are over SHARD_MAX on their own (Wiiralt's 1920s, 839 KB) gets a file a
# year: <decade>-a<artist>-<year>; meta["byyear"] lists them as <decade>-<artist>.
SHARD_MAX = 300_000
blen = lambda x: len(json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode())
per = collections.defaultdict(int)
for k, v in detail.items():
    for i, heavy in v.items():
        w = W[int(i)]
        if w.get("y") is not None: per[(k, w["a"])] += blen(heavy)
byyear = {f"{k}-{a}" for (k, a), size in per.items() if size > SHARD_MAX}
for k in list(detail):
    for i in list(detail[k]):
        w = W[int(i)]
        if w.get("y") is not None and f"{k}-{w['a']}" in byyear:
            detail[f"{k}-a{w['a']}-{w['y']}"][i] = detail[k].pop(i)
    if not detail[k]: del detail[k]

# Then a decade still over SHARD_MAX is split by artist into n parts, a record going to
# part a % n, so an artist's works in a decade still come in one file. n starts at
# size / SHARD_MAX and grows until every part fits: a % n is lumpy, and at the first n
# one part could be 650 KB. The page finds the part from meta["split"].
split = {}
for k in [k for k in detail if "-" not in k]:
    if blen(detail[k]) <= SHARD_MAX: continue
    by_a = collections.defaultdict(int)
    for i, heavy in detail[k].items(): by_a[W[int(i)]["a"]] += blen(heavy)
    n = n0 = -(-sum(by_a.values()) // SHARD_MAX)
    while n < 4 * n0:
        parts = collections.defaultdict(int)
        for a, size in by_a.items(): parts[a % n] += size
        if max(parts.values()) <= SHARD_MAX: break
        n += 1
    split[k] = n
    for i, heavy in detail.pop(k).items():
        detail[f"{k}-{W[int(i)]['a'] % n}"][i] = heavy

meta = dict(d["meta"])
meta["shards"] = sorted(detail.keys())
meta["split"] = split
meta["byyear"] = sorted(byyear)
meta["city"] = CITY          # the houses' and galleries' cities, for a sales history's rows
# The biographies leave the index. They are read only on an artist's own page, in an
# opened record and in the artist-grouped list, yet every visitor downloaded all 896
# of them -- 0.44 MB of the 3.3 MB gzipped index -- before the catalogue would answer.
# bios.json holds them by artist position (0 where there is none); the app fetches it
# when it first needs a biography, and on idle after the landing page has painted.
BIO = {"b", "ben", "bs", "bens", "bmt", "wdesc"}
A_light = [{k: v for k, v in a.items() if k not in BIO} for a in A]
bios = [{k: v for k, v in a.items() if k in BIO and k != "bs"} or 0 for a in A]
for i, a in enumerate(A):
    if bios[i] and a.get("bs"): bios[i]["bs"] = a["bs"]
# The works go column by column: every record spelt out its field names -- 100,000
# times over -- and the first visit downloaded 2.8 MB and parsed 19 MB. A field most
# records carry is one array (null where a record has none); a rarer one is the gaps
# between the records that have it, and their values. 18% less to download, a third
# less to parse; the app rebuilds the records as they were (tpl_app.html, decode).
def columns(rows):
    order = list(dict.fromkeys(k for r in rows for k in r))
    cols = {}
    for f in order:
        at = [i for i, r in enumerate(rows) if f in r]
        if len(at) > 0.4 * len(rows): cols[f] = [r.get(f) for r in rows]
        else: cols[f] = {"i": [b - a for a, b in zip([0] + at, at)], "v": [rows[i][f] for i in at]}
    return cols
# The sales with a known day, first and last, for the masthead's "Auction today" (tpl_app.html, liveNow): the
# page asks the visitor's clock which of them is on, so the mark is right on a day the site was not rebuilt.
# A sale over several days has its last day in data/sales_by_hand.json, like the coming-sales page.
def sale_days():
    import os
    hand = json.load(open("data/sales_by_hand.json", encoding="utf-8")) if os.path.exists("data/sales_by_hand.json") else []
    days = {}
    for u in d.get("upcoming", []):
        if len(u.get("d") or "") == 10: days.setdefault((u["h"], u["d"]), u["d"])
    for x in hand:
        if len(x.get("date") or "") != 10: continue
        end = x.get("end") or x["date"]
        for k in [k for k in days if k[0] == x["house"] and x["date"] <= k[1] <= end]: del days[k]   # its lots, dated by the first day
        days[(x["house"], x["date"])] = end
    return sorted([h, a, b] for (h, a), b in days.items())
json.dump({"meta": meta, "artists": A_light, "vocab": d.get("vocab", {}), "n": len(index), "cols": columns(index), "upcoming": d.get("upcoming", []), "sales": sale_days()},
          open(f"{OUT}/data/index.json", "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
json.dump(bios, open(f"{OUT}/data/bios.json", "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
for k, v in detail.items():
    json.dump(v, open(f"{OUT}/data/detail/{k}.json", "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
shutil.copy("i18n.json", f"{OUT}/data/i18n.json")

ix = os.path.getsize(f"{OUT}/data/index.json")
ds = sum(os.path.getsize(f"{OUT}/data/detail/{f}") for f in os.listdir(f"{OUT}/data/detail"))
print(f"index.json      {ix/1048576:.2f} MB")
print(f"bios.json       {os.path.getsize(f'{OUT}/data/bios.json')/1048576:.2f} MB")
print(f"pics.json       {os.path.getsize(f'{OUT}/data/pics.json')/1048576:.2f} MB, {len(pics):,} pictures; look-alikes for {len(LA):,} works; "
      f"{sum(1 for l in index if l.get('rs')):,} tiles cropped of a colour chart")
print(f"detail shards   {ds/1048576:.2f} MB across {len(detail)} files")
print(f"largest shard   {max(os.path.getsize(f'{OUT}/data/detail/{f}') for f in os.listdir(f'{OUT}/data/detail'))/1024:.0f} KB")
print(f"records with detail: {sum(len(v) for v in detail.values()):,} of {len(W):,}")
