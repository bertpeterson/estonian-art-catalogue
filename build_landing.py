# -*- coding: utf-8 -*-
"""Bake the landing page's first paint into site/index.html: the door of sixteen names
and the opening of the artwall, as plain HTML, so a visitor sees the catalogue before
the 20 MB index has arrived. The app renders the same view when it boots and takes the
baked tile order for its first paint (data-keys), so nothing jumps. The order is the
app's: masterpieces first, each rank slipped up to 36 places by a seed fixed at
build time (data-seed), two key works dealt into every row of six, then the door's names
and everyone else in turn. That baked deal is what a reader without scripts gets; with them,
every view deals its own from the same pool before the first paint (WALL_JS in build_index.py),
and writes its seed and order where the app looks for them.
"""
import json, re, html, time, os, collections

d = json.load(open("data/data.json", encoding="utf-8")); A, W, V = d["artists"], d["works"], d["vocab"]
_ix = json.load(open("site/data/index.json", encoding="utf-8"))                  # r and rs live here, column by column
L = [{} for _ in range(_ix["n"])]
for _f, _c in _ix["cols"].items():
    if isinstance(_c, list):
        for _i, _v in enumerate(_c):
            if _v is not None: L[_i][_f] = _v
    else:
        _i = 0
        for _g, _v in zip(_c["i"], _c["v"]): _i += _g; L[_i][_f] = _v
I18N = json.load(open("i18n.json", encoding="utf-8"))
e = html.escape
name = lambda f, v: V[f][v] if isinstance(v, int) and f in V else v
CANON = re.search(r"const CANON = \[(.*?)\];", open("tpl_app.html", encoding="utf-8").read(), re.S).group(1)
CANON = re.findall(r'"([^"]+)"', CANON)
byname = {a["n"]: i for i, a in enumerate(A)}
canon = [byname[n] for n in CANON if n in byname]
MRANK = {"Painting": 0, "Watercolour": 1, "Sculpture": 2, "Mixed media": 3, "Installation": 3, "Drawing": 4, "Sketch": 5, "Photograph": 6, "Print": 7}

def fnv(s):
    h = 2166136261
    for c in s: h = ((h ^ ord(c)) * 16777619) & 0xFFFFFFFF
    return h
SEED = str(int(time.time()))[-6:]
key = lambda w: w.get("k") or re.sub(r"[^A-Z0-9:]", "", (w.get("nu") or "").upper())
counts = {}
for w in W: counts[w["a"]] = counts.get(w["a"], 0) + 1

# the doors
import unicodedata
def slug(n):    # the same slug build_pages.py gives the artist's page
    n = unicodedata.normalize("NFKD", n or "").encode("ascii", "ignore").decode()
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", n.lower())) or "artist"
# the door, the bars and the eras are baked in both languages: an Estonian visitor's page swaps in
# the Estonian copy while it is still arriving (tpl_head.html), so a reload never shows English first
num = lambda n, lang="en": f"{n:,}" if lang == "en" else (f"{n:,}".replace(",", "\u00a0") if n >= 10000 else str(n))   # as toLocaleString("et-EE")
# ...and the themes and moods beside them, read from the app's own lists
_app = open("tpl_app.html", encoding="utf-8").read()
WAYS = json.loads(re.search(r"const DOOR_WAYS = (\[.*?\]);", _app, re.S).group(1))
MOODS = json.loads(re.search(r"const DOOR_MOODS = (\[.*?\]);", _app, re.S).group(1))
# ...each led by those, then the rest: every subject page (build_hubs.py) and every mood
# word the mood page has a chip for, but its subjects (themes already) and the typed-only MORE
import build_hubs as _H
_seen = {x["href"] for x in WAYS}
WAYS += [{"en": s[2], "et": s[3], "href": f"#sub={s[0]}", "door": "s", "v": s[0]} for s in _H.SUBS if f"#sub={s[0]}" not in _seen]
_seen = {en for en, _et in MOODS}
MOODS += [[w["en"], w["et"]] for w in json.load(open("data/moods.json", encoding="utf-8"))["words"]
          if w["g"] in ("feeling", "light", "colour", "weather") and w["en"] not in _seen]
def doors(lang):
    T, et = I18N[lang.upper()], lang == "et"
    head = lambda key, n: ('<div class="d-head"><h2>' + e(T[key]) + '</h2><button type="button" class="linkbtn d-more" aria-expanded="false">'
                           + e(T["doors_all"].replace("{n}", str(n))) + '</button></div><p>')
    return ('<div class="d-names"><h2>' + e(T["doors_name"]) + '</h2><ul>'
            # a link each, to the artist's own page: what a crawler follows from the landing
            # page, and what a reader gets before the app is here; the app intercepts the click
            + "".join(f'<li><a href="{"k" if et else "a"}/{slug(A[i]["n"])}" data-door="a" data-v="{i}"><span>{e(A[i]["n"])}</span><span class="n">{num(counts.get(i, 0), lang)}</span></a></li>' for i in canon) + "</ul></div>"
            + '<div class="d-ways"><div>' + head("doors_theme", len(WAYS))
            + " ".join(f'<a href="{e(x["het"] if et and x.get("het") else x["href"])}"' + (f' data-door="{x["door"]}" data-v="{e(x["v"])}"' if x.get("door") else "") + f'>{e(x[lang])}</a>' for x in WAYS)
            + '</p></div><div>' + head("doors_mood", len(MOODS))
            + " ".join(f'<a href="{"meeleolu" if et else "mood"}#w={en}">{e((et_ if et else en)[:1].upper() + (et_ if et else en)[1:])}</a>' for en, et_ in MOODS) + '</p></div></div>')
door = doors("en")
door_lists = json.dumps({"ways": WAYS, "moods": MOODS}, ensure_ascii=False, separators=(",", ":"))

# the wall: pictured works, masterpieces first (rank slipped by the seed), then the
# door's names and the highlights, then the rest -- artists taking turns within a medium
light = {key(w): lw for w, lw in zip(W, L)}
pics = [w for w in W if w.get("im")]
pics.sort(key=lambda w: (w.get("y") is None, w.get("y") or 0))
MULTI = {"Print", "Sculpture", "Relief", "Illustration", "Bookplate", "Poster"}
seen, uniq = set(), []
for w in sorted(pics, key=lambda w: ((w.get("mp") or 10**9), (w.get("hl") if w.get("hl") is not None else 10**9))):
    ev = name("e", w.get("e"))
    if ev in MULTI or (w.get("hl") is not None and ev != "Painting"):
        k = (w["a"], re.sub(r"[\s.,;:\"'«»„“”]+", " ", w["t"].lower()).strip(), "" if w.get("hl") is not None else (w.get("y") or ""))
        if k in seen: continue
        seen.add(k)
    uniq.append(w)
turns = {}
def turn(w):
    t = turns.get(w["a"], 0); turns[w["a"]] = t + 1; return t
canon_set = set(canon)
rows = []
for i, w in enumerate(sorted(uniq, key=lambda w: (w.get("y") is None, w.get("y") or 0))):
    mp = (w["mp"] + fnv(key(w) + SEED) % 36) if w.get("mp") else 10**9
    tier = 0 if (w.get("hl") is not None or w["a"] in canon_set) else 1
    rows.append((mp, tier, turn(w), MRANK.get(name("e", w.get("e")), 8), fnv(key(w)), i, w))
rows.sort(key=lambda r: r[:6])
# The first page, 72 tiles: four masterpieces and two key works a row of six (2026-11-16: the 75 masterpieces
# alone made it the same 72 pictures at every visit). The first 36 masterpieces keep their slipped rank (a slip
# of up to 36 places, not twelve, since 2026-11-16: the top dozen no longer open every wall); the other twelve places are drawn by the seed from the rest, so none
# is always on page two. The key works (highlights.json, studies left out) belong to thirteen artists, who take
# turns in the seed's order, a title once and never a masterpiece's own. The app follows this order (data-keys)
# and puts the masterpieces left over at the head of the next page.
_tk = lambda w: (w["a"], re.sub(r"[\s.,;:\"'«»„“”]+", " ", w["t"].lower()).strip())
_M = [r[6] for r in rows if r[6].get("mp")]
_M = _M[:36] + sorted(_M[36:], key=lambda w: fnv(key(w) + SEED + "m"))
_mt, _ka = {_tk(w) for w in _M}, collections.defaultdict(list)
for w in sorted(uniq, key=lambda w: fnv(key(w) + SEED + "k")):
    if w.get("hl") is not None and w["hl"] < 1000 and not w.get("mp") and _tk(w) not in _mt and not light[key(w)].get("cu"):   # cu: a colour card nobody has ruled out
        _mt.add(_tk(w)); _ka[w["a"]].append(w)
_kl = sorted(_ka.values(), key=lambda l: fnv(key(l[0]) + SEED))
_K = [l[r] for r in range(max(map(len, _kl), default=0)) for l in _kl if len(l) > r]
shown, _m, _k = [], iter(_M), iter(_K)
for i in range(72):
    w = next(_k if i % 3 == 2 else _m, None) or next(_m, None) or next(_k, None)
    if w is None: break
    shown.append(w)
if len(shown) < 72: shown += [r[6] for r in rows if r[6] not in shown][:72 - len(shown)]
# what a view's own deal draws on besides those 72 (2026-11-16: one deal a build was the same wall all day): the
# masterpieces left over and each artist's next key works, six an artist in all, kept in a <template>
_pool = [w for w in _M if w not in shown] + [w for l in _kl for w in l[:6] if w not in shown]

import sys; sys.path.insert(0, "data"); from thumbs import thumbs
SMALL = thumbs(W)   # the lighter copy for a tile: data/thumbs.py
def imsrc(im):
    im = SMALL.get(im, im)
    if im.startswith("m:"): return f"https://www.muis.ee/digitaalhoidla/api/meedia/pisipilt?id={im[2:]}"
    if im.startswith("e:"): return "https://digikogu.ekm.ee/static/preview/image/" + re.sub(r"/([^/]+)$", r"/t2_\1", im[2:])
    u = im[2:]                                          # a gallery's own picture: https only
    return re.sub(r"^http:", "https:", u) if re.match(r"https?://", u) else ""
cols = [{"h": 0, "t": []} for _ in range(6)]
for w in shown:
    lw = light.get(key(w), {}); r = (lw.get("r") or 100) / 100
    c = min(cols, key=lambda c: c["h"]); c["h"] += r + 0.32; c["t"].append((w, r, lw.get("rs")))
POS = {"l": "100% 50%", "r": "0% 50%", "t": "50% 100%", "b": "50% 0%"}   # the chart's side is the side cropped away
def tile(w, r, rs, j=1):
    lab = f'{w.get("y") if w.get("y") else "n.d."} · {e(name("mu", w["mu"]))}'
    zm = f';object-position:{POS[rs]}' if rs else ""
    # every picture waits in data-src: the view's deal (WALL_JS) gives the first tile of each column its picture
    # at once, and the rest get theirs as they come near the screen (window.__lz in tpl_head.html), so the
    # pictures in view and the catalogue's data are not queued behind forty that are not -- and none is
    # fetched for a place the deal then gives to another
    src = f'src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" data-src="{e(imsrc(w["im"]))}"'
    deal = f' data-m="{w["mp"]}"' if w.get("mp") else f' data-a="{w["a"]}"' if w.get("hl") is not None else ""
    return (f'<a class="wt" data-wt="{e(key(w))}" data-r="{r:.3f}"{deal} href="#artist={slug(A[w["a"]]["n"])}&open={e(key(w))}" title="{e(w["t"])} · {e(A[w["a"]]["n"])}">'
            f'<img {src} alt="{e(w["t"])}, {e(A[w["a"]]["n"])}" style="aspect-ratio:1/{r:.3f}{zm}" referrerpolicy="no-referrer-when-downgrade">'
            f'<span class="wt-cap"><i>{e(w["t"])}</i><span>{e(A[w["a"]]["n"])} · {lab}</span></span></a>')
npics = len(pics)
bar = I18N["EN"]["wall_line_home"].replace("{p}", f"{npics:,}") + " · " + I18N["EN"]["wall_imgs"]
wall = (f'<div class="wall" data-cols="6" data-seed="{SEED}" data-keys="{e(",".join(key(w) for w in shown))}">'
        + "".join('<div class="wcol">' + "".join(tile(*t, j) for j, t in enumerate(c["t"])) + "</div>" for c in cols) + "</div>"
        + '<template id="wall-pool">' + "".join(tile(w, (light.get(key(w), {}).get("r") or 100) / 100, light.get(key(w), {}).get("rs")) for w in _pool) + "</template>")
# The histogram and the eras, baked: the app draws them from the index, so for the
# seconds before it arrives -- five on a phone -- the page had an empty band where they
# go, and drawing them pushed everything under it down. The same markup as the app's
# renderBars for the untouched page (EN), links where the app has buttons: a decade to
# its static page, the early band to decades/before.html. The app redraws them in place.
EN = I18N["EN"]
_ordn = lambda n: f"{n}" + ("th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
rnd = lambda x: int(x + 0.5)
live = [w for w in W if not (w.get("ac") and not w.get("al"))]               # the app's latestLot
ys = [w["y"] for w in live if w.get("y") is not None]
DEC = list(range(min(ys) // 10 * 10, max(ys) // 10 * 10 + 1, 10))
cnt = collections.Counter((w["y"] // 10 * 10) if w.get("y") is not None else "und" for w in live)
mx = max(1, max(cnt[d] for d in DEC))
# the decades with a static page, by build_hubs.py's rule (it runs later in the build):
# twenty works or more that are not auction lots
_hd = collections.Counter(w["y"] // 10 * 10 for w in W if w.get("y") and (w.get("kind") or "held") in ("held", "shown", "gallery", "known"))
HUB = {f"{d}.html" for d, n in _hd.items() if d >= 1800 and n >= 20}
def bake_bars(lang):
  EN = I18N[lang.upper()]
  ordn = (lambda n: f"{n}.") if lang == "et" else _ordn
  dec = "kumnendid" if lang == "et" else "decades"
  def cell(key, lab, title, cls=""):
      c = cnt[key]; h = rnd(6 + (min(c, mx) / mx) * 66) if c else 2
      href = f"{dec}/{key}" if f"{key}.html" in HUB else f"#decade={key}"
      tip = f"{title} — " + (EN["oneworkc"] if c == 1 else EN["nworks"].replace("{n}", str(c)))
      return (f'<a class="bar-btn {cls}" data-dec="{key}" href="{href}" title="{e(tip)}">'
              f'<span class="bar-n">{c or ""}</span><span class="bar-fill" style="height:{h}px"></span><span class="bar-lab">{lab}</span></a>')
  cents = []
  for d in DEC:
      if not cents or cents[-1][0] != d // 100: cents.append((d // 100, []))
      cents[-1][1].append(d)
  total = sum(cnt[d] for d in DEC); lead = 0
  while lead < len(cents) - 1 and (cents[lead][0] <= 17 or sum(cnt[d] for d in cents[lead][1]) < total * 0.01): lead += 1
  early, rest = (cents[:lead], cents[lead:]) if lead >= 2 else ([], cents)
  cent = lambda c, ds: (f'<div class="cent" style="flex:{len(ds)}"><div class="cent-bars">'
                        + "".join(cell(d, str(d) if d % 100 == 0 else str(d)[2:], f"{d}s") for d in ds)
                        + f'</div><div class="cent-lab"><span class="cl-full">{e(EN["century"].replace("{n}", ordn(c + 1)))}</span><span class="cl-abbr">{c + 1}.</span></div></div>')
  bars = ""
  if early:
      et = sum(cnt[d] for _, ds in early for d in ds)
      lab = EN["earlyband"].replace("{a}", ordn(early[0][0] + 1)).replace("{b}", ordn(early[-1][0] + 1))
      eh = max(3, rnd(6 + (min(et, mx) / mx) * 66)) if et else 2
      bars += (f'<div class="cent early" style="flex:0 0 118px"><div class="cent-bars">'
               f'<a class="early-btn" id="early-toggle" href="{dec}/before" title="{e(lab)} — {e(EN["nworks"].replace("{n}", str(et)))}">'
               f'<span class="bar-n">{et or ""}</span><span class="early-fill" style="height:{eh}px"></span><span class="early-lab"><span class="cl-full">{e(lab)}</span><span class="cl-abbr">&lt;{early[-1][0] + 1}00</span></span></a>'
               f'</div><div class="cent-lab">&nbsp;</div></div>')
  bars += "".join(cent(c, ds) for c, ds in rest)
  bars += (f'<div class="cent nd" style="flex:1"><div class="cent-bars">{cell("und", EN["nd"], EN["undated"], "undated")}</div>'
           f'<div class="cent-lab" title="Undated — works whose record carries no dating">&nbsp;</div></div>')
  return bars
bars = bake_bars("en")
# the eras as links to the periods, placed under their bars as the parser reaches them (the
# script after #eras, build_index.py) and again by the app; a phone shows them as its own wrapping row
_app = open("tpl_app.html", encoding="utf-8").read()
_PER = re.findall(r'\[(\d{4}),(\d{4}),"(\w+)","[^"]+"\]', _app[_app.index("const PERIODS"):_app.index("const PERIOD_NOTE")])
def bake_eras(lang):
    L = I18N[lang.upper()]
    PER = [(None, 1699, L["p_pre"], "")] + [(int(a), int(b), I18N["PERIOD_" + lang.upper()][k], L.get("era_short_" + k, "")) for a, b, k in _PER]
    # data-lo/-hi/-short: what the inline script after them (build_index.py) needs to place them before the first paint
    return "".join(f'<a class="era" data-era="{i}" data-lo="{lo or ""}" data-hi="{hi}" data-short="{e(sh)}" href="#{"from=" + str(lo) + "&" if lo else ""}{"to=" + str(hi) if hi != 2099 else ""}">{e(lab)}</a>'.replace("&\"", "\"")
                   for i, (lo, hi, lab, sh) in enumerate(PER))
eras = bake_eras("en")
# Buy art, baked: 120 works for sale with a picture and a price, one an artist, from the 120
# artists the museums hold most of (the names a visitor is likeliest to know), turned by the build's seed. Six show
# at a time and the row scrolls sideways for the rest; each page view deals its own six from the 120, four paintings
# (data-p) and two other works, leaving out what this browser was last shown first (tpl_head.html; 2026-10-22: with
# eighteen and one build a day, a visitor saw the same six all day; 2026-11-04: six fixed sixes still came round too often; 2026-11-16: sixty from sixty artists still read as the same names, now 120 from 120). In each six, four paintings and two other works, alternating
# (2026-10-02: the best-held names are often printmakers and the row read as a print shop; then paintings alone
# read as too narrow)
import random as _random
_rng = _random.Random(SEED)
_held = collections.Counter(w["a"] for w in W if (w.get("kind") or "held") in ("held", "shown"))
_sale = [w for w in W if w.get("kind") == "gallery" and (w.get("im") or "").startswith("g:https://") and (w.get("url") or "").startswith("http")]
_galleries = {name("mu", w.get("mu")) for w in _sale}
from moods import PAINT as _PAINT
_PRINTED = re.compile(r"giclée|giclee|serigraaf|litograaf|digitrük|\bprint", re.I)
_tech = lambda w: f'{name("tc", w.get("tc")) or ""} {name("tce", w.get("tce")) or ""}'
# works kept off this row by hand (2026-10-26); they stay on Buy art and the artist pages
_NOT_HOME = {"https://www.e-kunstisalong.ee/Maastik_13793", "https://www.e-kunstisalong.ee/Allee_Ilse_Leetaru_4463",
             "https://vernissage.ee/toode/tonis-laanemaa-valge-puri-1969-akvarell-guass-paber-lm-431-x-50-cm/"}
_ok = [w for w in _sale if 150 <= (w.get("pr") or 0) <= 20000 and not re.search(r"müüdud|\bsold\b", _tech(w), re.I)
       and w["url"] not in _NOT_HOME]
_painting = lambda w: name("e", w.get("e")) in _PAINT and not _PRINTED.search(_tech(w))
def _row(sixes=6):
    by_p, by_o = collections.defaultdict(list), collections.defaultdict(list)
    for w in _ok: (by_p if _painting(w) else by_o)[w["a"]].append(w)
    top = lambda by: sorted(by, key=lambda a: -_held[a])[:120]
    tp, to = top(by_p), top(by_o); _rng.shuffle(tp); _rng.shuffle(to)
    ps = [_rng.choice(by_p[a]) for a in tp[:4 * sixes]]
    os_ = [_rng.choice(by_o[a]) for a in to if a not in tp[:4 * sixes]][:2 * sixes]
    out = []
    for k in range(sixes):
        p, o = ps[4 * k:4 * k + 4], os_[2 * k:2 * k + 2]
        out += [p[0], p[1], o[0], p[2], o[1], p[3]] if len(p) == 4 and len(o) == 2 else p + o
    return out
eurf = lambda n: "€" + f"{n:,}".replace(",", "\u00a0")
# the pictures wait until the row is scrolled near them: the page deals its own first six and makes those eager, so
# none baked eager is fetched for nothing
_first = _row(20)
_lazy = lambda i: ' loading="lazy"'
# a gallery's file less its empty border (data/gallery_trim.py); data-tb lets the hover picture size itself by what is left
_tb = lambda w: f' data-tb="{w["tb"]}" style="object-view-box:inset({w["tb"]})"' if w.get("tb") else ""
# the square tile is cut where the picture's heads stay in (data/stock_heads.py), not from its middle
def _tile(w):
    if not w.get("hp"): return _tb(w)
    return (f' data-tb="{w["tb"]}" style="object-view-box:inset({w["tb"]});' if w.get("tb") else ' style="') + f'object-position:{w["hp"]}"'
fs_works = "".join(
    f'<a class="fs-w" href="{e(w["url"])}" data-k="{e(key(w))}"{" data-p" if _painting(w) else ""} target="_blank" rel="noopener"><img src="{e(imsrc(w["im"]))}" alt="{e(w.get("t") or "")}, {e(A[w["a"]]["n"])}" decoding="async"{_lazy(i)}{_tile(w)} referrerpolicy="no-referrer-when-downgrade">'
    f'<span class="fs-cap"><i>{e(w.get("t") or "")}</i><span>{e(A[w["a"]]["n"])}</span><b>{eurf(w["pr"])}</b></span>'
    # the whole picture, uncropped, while the pointer is on the card (the same file, so no second download). Both are the
    # gallery's own 768-pixel copy where it keeps one (img_small.py): the uploads ran to 1 MB, and on a phone six of them
    # held back the catalogue's index behind them
    f'<span class="fs-pop"><img src="{e(imsrc(w["im"]))}" alt="" decoding="async"{_lazy(i)}{_tb(w)} referrerpolicy="no-referrer-when-downgrade"></span></a>'
    for i, w in enumerate(_first))
# ... and past those, the row goes on without end: every other work for sale with a picture, fetched from
# data/fs-more.json only once a visitor scrolls near the last of them. In rounds, one work an artist each: the
# best-held artists first, sixty at a time in the seed's order, and within a round the same four paintings to two
# other works
def _rest(first):
    srcs, urls = {imsrc(w["im"]) for w in first}, {w["url"] for w in first}
    by_a = collections.defaultdict(list)
    for w in _ok:
        if imsrc(w["im"]) not in srcs and w["url"] not in urls: by_a[w["a"]].append(w)
    for ws in by_a.values(): _rng.shuffle(ws)
    ranked = sorted(by_a, key=lambda a: -_held[a])
    tiers = [ranked[i:i + 60] for i in range(0, len(ranked), 60)]
    for t in tiers: _rng.shuffle(t)
    artists, out = [a for t in tiers for a in t], []
    while artists:
        rnd = [by_a[a].pop() for a in artists]
        p, o = [w for w in rnd if _painting(w)], [w for w in rnd if not _painting(w)]
        while p or o:
            for want in "ppopop":
                q = (p if want == "p" else o) or p or o
                if q: out.append(q.pop(0))
        artists = [a for a in artists if by_a[a]]
    seen = set(srcs) | set(urls); res = []
    for w in out:
        sv = imsrc(w["im"])
        if sv and sv not in seen and w["url"] not in seen:
            seen |= {sv, w["url"]}; res.append([w["url"], sv, w.get("t") or "", A[w["a"]]["n"], w["pr"]] + [w.get("tb") or "", w.get("hp") or "", key(w)])   # the last: the work's key, for the tile's My List mark
    return res
import hashlib as _hashlib
_more = json.dumps(_rest(_first), ensure_ascii=False, separators=(",", ":"))
os.makedirs("site/data", exist_ok=True)
open("site/data/fs-more.json", "w", encoding="utf-8").write(_more)
fs_more = "data/fs-more.json?v=" + _hashlib.sha1(_more.encode()).hexdigest()[:10]
fs_lede = f'<p class="fs-lede" id="fs-lede" data-n="{len(_sale)}" data-g="{len(_galleries)}">' + e(EN["fs_lede"].replace("{n}", f"{len(_sale):,}").replace("{g}", str(len(_galleries)))) + "</p>"
json.dump({"doors": door, "door_lists": door_lists, "register": wall, "bars": bars, "eras": eras, "seed": SEED, "fs_works": fs_works, "fs_more": fs_more, "fs_lede": fs_lede,
           "doors_et": doors("et"), "bars_et": bake_bars("et"), "eras_et": bake_eras("et")}, open("site/landing.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"  landing baked   {len(shown)} tiles + {len(_pool)} in the pool, seed {SEED}, first: {shown[0]['t']} · {A[shown[0]['a']]['n']}")
