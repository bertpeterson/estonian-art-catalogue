# -*- coding: utf-8 -*-
"""Galerii Truus (galeriitruus.ee) -> appends to gallery_records.json. Metadata only.

A Tallinn gallery (Lühike Jalg 5) of living artists, ten in November 2026: August Künnapu,
Juss Piho, Peeter Pere, Liivia Leškin, Rein Kelpman, Urve Küttner and others. The site is
WordPress with a theme of its own and no shop behind it: one page, /pood/, shows every work as
a tile -- the artist, the title, then lines for technique, year and size -- and a "Võta
ühendust" (get in touch) button, or "MÜÜDUD" on a work that is sold. A work has no page of its
own, so each links to the shop page narrowed to its artist, the page's own filter.
No price is shown, so none is read: the page's price filter sorts works into bands
("1001€ - 2000€"), and a band is not an asking price (CLAUDE.md, Prices).
The site answers 403 for /robots.txt, to a browser as to a script: no rule is stated, which
robots_check.py reads as no objection. One request a run; the page is cached for a day.
A work has no number either: its id is cut from artist, title, year and size, and from its
picture's name too where two works share all four.
"""
import json, re, html, hashlib
from urllib.parse import quote_plus
from scrape_util import U, cached
BASE = "https://galeriitruus.ee"
NUM = r"\d+(?:[.,]\d+)?"

page = cached(f"{BASE}/pood/", "truus_pood", pause=1)
tiles = page.split('<div class="event-box')[1:]
print("tiles:", len(tiles), flush=True)

def text(x): return U(html.unescape(re.sub(r"<[^>]+>", " ", x)))

recs, seen = [], set()
for t in tiles:
    t = t.split('class="modal', 1)[0]                                    # the enquiry form follows the last tile
    hs = re.findall(r'(?s)<h6 class="m-0( fw-normal)?">(.*?)</h6>', t)
    artist = next((text(b) for n, b in hs if not n and "<p" not in b and text(b)), "")
    title = next((text(b) for n, b in hs if n and text(b)), "")
    if len(artist.split()) < 2 or re.search(r"\d|\bja\b|&|\?|/", artist): continue
    det = next((b for n, b in hs if "<p" in b), "")
    ls = [x for x in (text(l) for l in re.split(r"(?i)<br\s*/?>|</p>", det)) if x]
    year = next((m.group(1) for l in ls for m in [re.match(r"^((?:19|20)\d\d)(?:\s*[-–/]\s*(?:19|20)?\d\d)?\.?$", l)] if m), None)
    dl = next((l for l in ls if re.search(rf"{NUM}\s*cm\b", l)), "")
    dm = re.search(rf"({NUM})\s*[x×]\s*({NUM})(?:\s*[x×]\s*({NUM}))?\s*cm", dl, re.I)
    dims = (" x ".join(g for g in dm.groups() if g) + " cm") if dm else dl
    tech = next((l for l in ls if l != dl and not re.match(r"^(?:19|20)\d\d\b", l)), "")
    im = re.search(r'<img[^>]+src="(https://galeriitruus\.ee/wp-content/uploads/[^"]+)"', t)
    img = html.unescape(im.group(1)) if im else ""
    sold = "MÜÜDUD" in text(t).upper() or "shopbutton" not in t
    h = hashlib.sha1("|".join([artist, title, year or "", dims]).encode()).hexdigest()[:10]
    if h in seen: h = hashlib.sha1((h + img).encode()).hexdigest()[:10]
    if h in seen: continue
    seen.add(h)
    recs.append({"gid": f"truus-{h}", "artist": artist, "title": title or "Nimetu", "year": year,
                 "tech": tech[:80], "dims": dims, "gallery": "Galerii Truus", "city": "Tallinn",
                 "url": f"{BASE}/pood/?title={quote_plus(artist)}&search=1",
                 **({"sold": True} if sold else {}),
                 **({"img": img} if img else {})})

if len(recs) < 20: raise SystemExit(f"ERR truus: {len(recs)} works read from {len(tiles)} tiles -- the page has changed, nothing written")
prev = json.load(open("gallery_records.json", encoding="utf-8"))
keep = [r for r in prev if not r["gid"].startswith("truus-")]
json.dump(keep + recs, open("gallery_records.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"TRUUS WORKS: {len(recs)}  artists: {len({r['artist'] for r in recs})}  sold: {sum(1 for r in recs if r.get('sold'))}  priced: 0")
print(f"  with year {sum(1 for r in recs if r['year'])}, with dims {sum(1 for r in recs if r['dims'])}, with tech {sum(1 for r in recs if r['tech'])}, with picture {sum(1 for r in recs if r.get('img'))}")
for r in recs[:4]: print(f"   {r['artist'][:20]:20} {r['title'][:26]:26} {r['year'] or '—':6} {r['dims']:14} {r['tech'][:22]}")
