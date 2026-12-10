# -*- coding: utf-8 -*-
"""What a tile cuts from a gallery's picture: "tb" (the empty border, gallery_trim.json) and "hp"
(where a square tile is cut so the heads stay in, stock_heads.json), given to a work.

merge.py gives them to every work as it writes data.json. The two files are measured on one machine
(CLIP; local_cuts.sh, daily), after the weekly run has brought the new stock in, so a build gives them
to the works that came since and have none yet (stock_check.py apply -> late()): the measurements
go live with the next build, not with the next merge.

Also here, what a person marked by eye in a museum's photograph (hand_crops.json, {picture: [side l|r|t|b or 0,
fraction, height over width]}): the museums refuse scripts, so a new photograph's colour card is cut where someone
looking at it said. charts() lays those marks over chart_side.py's, late() gives the work the photograph's shape.
"""
import json, os

here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    f = os.path.join(here, name)
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}


def cut(w, trim, heads):
    """one work's "tb" and "hp", where it has none; True if either is new"""
    im = w.get("im") or ""
    new = False
    # "tb" is what the tiles cut away, as CSS inset() takes it (top right bottom left), and the shape
    # becomes the shape of what is left
    if "tb" not in w and im.startswith("g:") and trim.get(im[2:]):
        l, t, r, b = (x / 1000 for x in trim[im[2:]])
        w["tb"] = " ".join(f"{x * 100:.1f}%" for x in (t, r, b, l))
        if w.get("ir"): w["ir"] = round(w["ir"] * (1 - t - b) / (1 - l - r), 3)
        new = True
    # "hp", as CSS object-position takes it, along the picture's long side
    if "hp" not in w and heads.get(im) is not None and w.get("ir"):
        w["hp"] = f"50% {heads[im]}%" if w["ir"] > 1 else f"{heads[im]}% 50%"
        new = True
    return new


def charts():
    """{picture: [side, fraction]} of the colour cards to cut away: chart_side.py's, then those marked by eye"""
    c = _load("chart_sides.json")
    c.update({im: [s, f] if s else 0 for im, (s, f, _) in _load("hand_crops.json").items()})
    return {im: v for im, v in c.items() if v}


# the museums most of whose checked photographs carry a colour card: Tartu about 85%, Pärnu 73%, Hiiumaa 68% (2026-12-10)
CARDED = {"Tartu Kunstimuuseum", "Pärnu Muuseum", "Hiiumaa Muuseumid"}


def unchecked(works, museums):
    """the positions of those museums' photographs that have no cut and that nobody has looked at: chart_side.py's
    "none" missed some cards, so only a mark by eye clears one. The landing wall's first page leaves them out."""
    c, hand = charts(), _load("hand_crops.json")
    return {i for i, w in enumerate(works) if (w.get("im") or "").startswith("m:") and w.get("mu") is not None
            and museums[w["mu"]] in CARDED and w["im"] not in c and w["im"] not in hand}


def late(works):
    """the works measured since data.json was written: how many were given a cut, or a shape seen by eye"""
    trim, heads, hand = _load("gallery_trim.json"), _load("stock_heads.json"), _load("hand_crops.json")
    n = 0
    for w in works:
        new = cut(w, trim, heads)
        v = hand.get(w.get("im"))
        if v and w.get("ir") != v[2]: w["ir"] = v[2]; new = True
        n += new
    return n
