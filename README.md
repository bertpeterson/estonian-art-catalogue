# Estonian Art Catalogue · Eesti Kunstikataloog

A browsable catalogue of **121,360 artworks** by **7,866 artists** — museum holdings from **32 Estonian public
collections**, plus what twelve commercial galleries and dealers, one artist's own shop and the NOBA marketplace are selling right now,
aggregated from the national museum databases and the galleries' own listings and presented as a static site.

Every record is a real object with a real holder and links back to its source record. Nothing here is
invented, reconstructed, or filled in by hand; where a judgement was made instead of a count, the page
says so with an *ed* tag.

**Live site (canonical):** https://museaal.ee/

**Contact:** [info@museaal.ee](mailto:info@museaal.ee) — corrections, removals and questions. A holder, a rights
holder or an artist can ask for any record, picture or biographical detail to be corrected or taken down, and it
will be.

---

## Sources

| Source | Records | What it is |
|---|---|---|
| [MuIS](https://www.muis.ee) | 86,154 | Muuseumide Infosüsteem — the shared catalogue of all Estonian museums; the art collections of the Art Museum of Estonia, Tartu Art Museum, the History, National, Maritime and Tartu City museums and the regional museums, the later ones read through its OAI-PMH service; since September 2026 also Tallinn City Museum, the Theatre and Music Museum, the Under and Tuglas Literature Centre, the Võrumaa, Järvamaa, Saaremaa, Harju and Valga museums, the Academy of Arts and Tartu University art museums, the Museum of New Art, the Open Air Museum and Vabamu (`data/muis_oai.py`, SETS) |
| [EKM Digital Collection](https://digikogu.ekm.ee) | 32,492 | The Art Museum of Estonia's own database, behind Kumu |
| [CCA Estonia](https://cca.ee) | 58 bios | Centre for Contemporary Art — artist biographies, Venice Biennale archive |
| [EKKM](https://ekkm.ee) | — | Contemporary Art Museum of Estonia |
| Vaal galerii | 115 artists | Life dates printed beside every lot's artist in its sales, taken for artists no museum, Wikidata or biography dates, tagged *Vaal* |
| [Wikidata](https://www.wikidata.org) | 1,629 artists | Dates, birthplace, description, training and art-historical affiliation — matched on name, gated on dates and occupation (see *Rules*) |
| Seventeen galleries and dealers, and NOBA | 8,494 | Haus, Vernissage, Allee, E-Kunstisalong, Temnikova & Kasela, Tütar, Artrovert, Kogo, Ruki, Tokko & Arrak, Art & Tonic, Avangard (Pärnu), Galerii Truus and the dealers Artner, Artisoon, Art Keller and Idla Antiik — current stock from each gallery's own site; and [NOBA](https://noba.ac), the Nordic-Baltic marketplace, for artists the catalogue already holds or whose NOBA page places them in Estonia. Metadata, and the asking price of a work still for sale where the gallery states one; never what a work sold for |
| Auction results: Haus Galerii, E-Kunstisalong, Allee galerii, Vernissage, Vaal galerii, Eesti Kunsti Oksjonid | 14,493 lots | Every lot in Haus Galerii's hundred sales since 1998, E-Kunstisalong's thirty-five since 2008, Allee galerii's fifteen since 2020, Vernissage's fifteen since 2021, Vaal galerii's nine since 2022 and Eesti Kunsti Oksjonid's eighteen since 2023, as the house published it, plus five earlier record prices as the press reported them (`data/press_results.json`): starting price, hammer price, sold or unsold. A record of what happened at auction, not a valuation |
| Konrad Mägi Foundation — catalogue of works | 99 works | The foundation's list of every Mägi painting, sketch and lost work it knows of (konradmagi.ee); the works in Estonian museums are here already, the rest enter as *known*: in a private collection, unnamed, or of unknown whereabouts |

Of the works for sale, 2,830 are NOBA listings, 5,664 the galleries' own. NOBA also supplies a short
biography, written by the artist or NOBA, for 544 artists who have none from a museum, and a birth year
read from that biography for 301 — both tagged *NOBA* on the page.

21,675 objects appear in both MuIS and the EKM database and are merged on inventory number
(MuIS `Number` = digikogu `Tulmenumber` + `Kogunumber`), which is why 110,009 source objects
collapse to 121,360 works.

**Only attributed works are included.** Anonymous and unattributed objects are excluded by design — including 485 objects catalogued under the name *Tundmatu kunstnik* ("unknown artist"), which is the absence of an attribution written into the name field rather than a name. Notnames stay: *Püha Lucia legendi meister* and its kind identify a hand recognised across several works, and art history treats that as an attribution.

Metadata in MuIS is published under CC0. This repository redistributes **metadata only** — no
image file is copied or served; where the site shows a picture it is loaded from the holder's or
the gallery's own server (see *Images* below). Each record carries the identifiers needed to reach
the original entry at its holding institution.

## What's in the repository

```
site/                 the static site, built by ./build_site.sh — not committed, see below
  data/index.json     everything the list, search and facets need, column by column
  data/detail/<decade>.json  shards — descriptions, dimensions, collapsed duplicates
  a/<artist>.html     a static page per artist, plus redirects for retired spellings
  404.html            for stale addresses
data/data.json        the merged dataset (see Schema below); written by merge.py only — the build reads it, never writes it
data/*.py             the harvest, enrichment and merge scripts
data/lookalikes.py    visual look-alikes of the museum pictures (CLIP, local; run deliberately)
data/moods.py         the museum pictures scored against 36 mood words (CLIP, local; after lookalikes.py)
tpl_head.html         markup + CSS for the app
tpl_app.html          the application itself
i18n.py               the EN/ET dictionary — the source; i18n.json is generated from it on every build
build_site.py/.sh     rebuilds site/ from data/data.json
build_index.py        assembles site/index.html: head, baked landing page, the app
static/sw.js          the service worker — caches the content-named data files for return visits
check_site.js         opens the built site in headless Chrome; the deploy stops if it fails
.github/workflows/    pages.yml builds, checks and deploys on push; reharvest.yml runs monthly
```

`site/` is derived from `data/data.json` and is not in the repository. On every push
`pages.yml` builds it on the runner, opens the result in headless Chrome
(`check_site.js`: the landing page paints, an artist's wall and record open, search
and auction lists fill, the Estonian text is there, the artist pages and stats pages
exist, no script error) and deploys only a build that passes; a last job then fetches the live domain —
the page, the index it names, the worker, an artist page — so a DNS or Pages fault fails the run too. It was committed for a
year before that, which is why `.git` is large.

The ~640 MB of cached source pages (`data/cache/`, `data/dkcache/`) are **not** committed —
they are large and genuinely disposable.

The parsed harvest they produced **is**, gzipped, in `data/raw/` (7.7 MB). That is
deliberate. `records.json` is the output of 48,655 fetches against MuIS, whose robots.txt
disallows us; the decision not to re-crawl is what makes that file irreplaceable rather
than merely inconvenient to lose. From a fresh clone:

    python3 data/unpack.py     # expands data/raw/*.gz into data/
    ./build_site.sh            # merge, validate, export, build

Everything then rebuilds without fetching anything from anyone.

## Security

The site is static: no server of its own, no accounts, no forms, no database, nothing a visitor can
write. What it has to defend against is its own data — 100,000 records harvested by machine from
museums and galleries, any of which could carry markup or a hostile address — and the deploy path.

- **Harvested text is escaped** everywhere the page writes it into markup (`esc`), and a harvested
  address reaches an `href` only if it is a web address: `data/merge.py` drops anything else at merge,
  and the page checks again (`href`) before it writes one.
- **A Content-Security-Policy on every page** (`csp.py`, run last in the build; GitHub Pages sets no
  headers, so it travels in a `<meta>` tag). Scripts run only from this site, GoatCounter and the
  inline scripts the build itself wrote, each named by the SHA-256 of its exact text; the page has no
  inline event handlers. Pictures from any https server (the holders'), styles inline and from Google
  Fonts, connections to this site and GoatCounter; no plugins, no `<base>`, no forms.
- **Nothing secret on the client.** The one key (Anthropic, for the monthly translation) lives in an
  Actions secret and is never printed. GoatCounter counts page views without cookies.
- **The deploy is gated**: build, 29 checks in headless Chrome, deploy, then a probe of the live domain;
  the same probe runs daily (`probe.yml`) and a failure is mailed. The workflows' actions are pinned to
  commit SHAs, with Dependabot proposing moves; each workflow holds the least permission it needs.
- **The data is the backup**: `data/data.json` and the compressed harvest are in git; a bad monthly run
  is refused by `harvest_guard.py` and `data_guard.py` before anything is committed; every deploy is a commit that can be
  reverted.

## Rules the data follows

These are the decisions between the sources and the page. Each is in `data/merge.py` with its reasons.

**Attribution.** Only attributed work. Objects catalogued as *Tundmatu kunstnik* or with a trailing `(?)`
are out; notnames (*Püha Lucia legendi meister*) stay. A workshop, copy or "after" is never merged with
its master.

**One person, one page.** Two spellings are one artist when they share the surname and birth year and
their first names are a letter apart or one a subsequence of the other (Johan/Johann Köler, Erich
Kügelgen / Erich von Kügelgen). A generation qualifier — *sen.*, *jun.*, *vanem*, *noorem* — must agree.
56 spellings merged; the retired address of each redirects to the survivor.

**Dates.** A range wider than thirty years (*ca 1800–1899*) is a period, not a year: the museum's words
stay as the label, the page shows the century. A year written at the end of a title is used only when
the dating field said nothing at all. A work dated before its artist was born or after they died keeps
the museum's date and carries a flag (`f: pre | post`; 30 and 169) that the page explains and the
artist's activity span ignores. Two source records with a death before a birth are corrected and tagged
*ed*.

**Wikidata.** Matched on the name label, then kept only if the birth year agrees with the museum's, or —
where the museum gives no dates — sits ten to ninety years before the artist's earliest work; and only
if the item's recorded occupations include an artistic one (an item with none recorded is kept). 165
matches were the wrong person by that last rule alone: a veterinarian, a wrestling coach, a footballer
born in 2003. Where the museum gave no dates and Wikidata does, the date is filled and tagged *Wikidata*.

**Galleries.** Only what is purchasable now: past auction lots and Kogo's sold works are excluded
from the stock, and any price phrase is stripped before parsing. One listing per work per gallery. NOBA
lists most works twice, once per site language, with the title translated; pairs are folded on artist,
year, size and medium where that leaves exactly one of each, keeping the Estonian. A work a gallery
lists on its own site and again on NOBA keeps the gallery's listing. NOBA links go to the artwork page
(`/kunst/`, `/artwork/`) where one exists — 5,717 of 8,885 — and otherwise to the product page, which
for the rest is the only page there is.

**Impossible dates.** A print, a cast or a copy can honestly be dated after its author's death; a drawing,
a watercolour or a painting cannot. The 85 unique works whose record does so keep the museum's date as
their label, marked `1993?` with a note, and sit among the undated rather than on the timeline — Kristjan
Raud (d. 1943) stood in 1993 and 1994 on his own page for two drawings MuIS dates so. The date inference
below does not learn from such years.

**Inferred dates.** Where a museum's dating field says nothing at all, three inferences are allowed, each
tagged in `dsrc` and marked ≈ on the page: a year or decade written inside the title (`title`); the year
another impression of the same print, bookplate, poster or cast carries, when the artist has that title dated
exactly once and it is not a generic one like *Maastik* (`impression`); and a decade, *ca 1910s*, where the
artist's dated works all fall within thirty years or the whole working life fits in thirty (`artist`).
A museum's *dateerimata* or a range wider than thirty years is left as the museum's word. 1,621 works.

**Shown, not for sale.** A gallery's exhibition or portfolio page (Temnikova & Kasela's exhibitions, Kogo's
*works*) says a work was shown there, not that it is for sale: those enter as `kind: shown` with the gallery
as holder and the page linked, never counted among works for sale.

**Known works.** A catalogue raisonné records what no public source can: works in private hands and works
lost. The Konrad Mägi Foundation's catalogue enters as `kind: known` — title, date, medium, size and the
holder as the catalogue gives it, with one deliberate loss: a private holder of any kind, named or not on
the foundation's page, is *Erakogu* here, a private collection with no name, city or country. Whose house a
painting hangs in is not a fact this catalogue needs, and the foundation's page, linked from every record,
remains the place that says more. A work the foundation places in an Estonian museum is not added twice.

**Past listings.** A work a gallery has sold is still a work that exists and passed through a known
hand. Where the gallery says so — Allee's *Müüdud*, Vernissage's *MÜÜDUD*, Kogo's *Sold*, Artrovert's
out-of-stock badge — the record is kept, marked *sold*, and is never counted as for sale. Where a listing
simply disappears between two monthly harvests it is kept as *no longer listed*, since sold and withdrawn
cannot be told apart from outside. A NOBA product whose artwork page was already private when first seen
is left out altogether: nobody — not NOBA's own site, not this catalogue — ever saw it listed, and a
record no one vouches for is not a record; `ledger.py` keeps the month each
listing was first and last seen. The masthead figure is therefore the number of works the catalogue has
ever verified with a holder, and only grows; the *for sale* figure is current stock and moves both ways.
A sale price is never taken: what a gallery work sold for stays between the gallery and the buyer. The asking price
of a work still for sale is kept where the gallery's own page states it (`data/asking_price.py`) and dropped when the
work sells; the [Buy art](https://museaal.ee/find.html) page uses it for a visitor's budget.

**Auction results** are a kind of their own, neither a holding nor stock. Haus Galerii publishes its
whole archive — a page per sale since 1997, a figure per lot with starting price, last bid and hammer
price, kroon-era prices shown by the house in euro at the fixed rate — except a dozen lots where the hammer
field still held the kroon figure (28 000 on a Wiiralt woodcut started at 1 790 €: 28 000 kroons is 1 790 €);
a round hammer price on a kroon-era lot that reads as the start or more at the fixed rate, or as eight times
the start, is converted and marked. One published figure is set aside by hand rather than by rule: Haus
prints €26,000 as the hammer price of Mägi's *Oberstdorfi maastik* in 1999, with no bid recorded — the sum the
same painting made at Haus in 2019 — so the 1999 lot stands as offered at €6,391 and unsold, with the reason
on the record (`data/auction_doubt.json`). Allee galerii keeps a page per sale
with the lot line, starting and hammer price, and the medium on the lot's own page; those pages were read
until October 2026 and no longer are, so Allee's results stand as then recorded, and its coming sales are
entered by hand (`data/sales_by_hand.json`) with a link to its catalogue. Eesti Kunsti Oksjonid keeps each
online sale's page up with the final bid on every lot — *Lõpppakkumine – (0)* for a lot nobody bid on — but prints no
date, so the sale is placed by the day its name gives and the month its lots were listed. Vaal galerii's site draws each
sale from a small JSON API — lots by day with the date, technique, starting and hammer price, year and size — and that is
read as the page reads it. E-Kunstisalong's sale pages carry each lot with its outcome — *Alg: € 1 500,
lõpp: € 1 700*; *müüdud* for a sale at the start price — back to 2008; the earlier pages have no lots.
Vernissage lists every lot it has
offered in the same shop feed as its stock, with the outcome in the lot's name: *Alghind 1800 €,
Haamrihind 1800 €*; *Haamrihind: €* for a lot that found no buyer; *MÜÜDUD* for one sold after the
sale at a price the house did not print. All are kept — an unsold lot is a result too, and leaving it
out would bias every artist's line upward — with the starting price, the hammer price where there is
one, and the sale. A lot that drew no bid in the sale and was sold afterwards, at the start price or
at a price the house then agreed, reads *sold* like any other; the record notes that no one bid: Haus prints such a sale as *Haamrihind* on
the sale page beside a dash for the last bid, Vernissage as *Haamrihind: müüdud*, EKO as *Müüdud (0)*.
A lot in a sale that has not yet taken place is not a result and waits; a lot the house could not
attribute, or attributed to two hands, is left out. The two prices are the only prices
in the catalogue: gallery asking prices are never taken.

**House spellings.** The houses write names their own way — *Amandus Heinrich Adamson*, *Carl Timoleon
von Neff*, *Woldemar Tank* — and each spelling was becoming an artist beside the museum's. A gallery or
house name is taken as a catalogued artist's when the surname matches and every given name of the
shorter form has a close match in the longer (C/K, W/V, X/KS folded; one letter of slack, none for
names under four letters), with one candidate only and the generation word agreeing. 49 resolved.

**Biographies** are the holder's text, whole: MuIS's are two or three paragraphs and an earlier
harvest kept only the longest, which opened Priidu Aavik's life at "on returning to Estonia".

**Translations.** The biographies and record descriptions are Estonian, as the holders wrote them, and
that text is the canonical one. The English interface shows a machine translation of each — made once
with the Claude API (`data/translate.py`, Sonnet 5), cached by a hash of the source text so a text is never
sent twice, and marked *translated* wherever it appears with the note that it is unedited. Names, titles,
inventory numbers, measurements and quoted inscriptions are kept as written; the prompt forbids
summarising, adding or omitting. 895 biographies and 17,160 descriptions; the monthly run translates
whatever is new. The 57 English biographies from the Centre for Contemporary Art are theirs, not translations.

**Similar artists.** Six per artist, computed, not chosen (`data/similar.py`): the same decades, the same
media and techniques, the same subjects in the titles — landscape, portrait, nude, still life, city, sea —
and, where the record knows it, the same movement, school or museum category, each a cosine, weighted
with period and medium first; only artists with five or more works are offered as neighbours. It is a
"more like this" for a reader who liked what they saw, not a statement of influence.

**Works that look like this.** Under every picture, the six pictures nearest to it by a visual
embedding (`data/lookalikes.py`: CLIP ViT-B/32, run on this machine — each picture read once into memory,
embedded and discarded, as the shape reads were; nothing is stored but the numbers). Every pictured work
gets a row; the works offered in it are museum pictures and the Foundation's known works — gallery stock
changes monthly and a row pointing into it would go stale. Other artists only, at most two by any one, one
per title of theirs, and nothing below a similarity of 0.6. It is *similar artists* at the level of the
single picture: a Mägi Otepää beside Laikmaa's Capri and a Burman spring. Computed deliberately, not
monthly; `data/lookalikes.json` is committed, the embeddings are not.

**Art by mood.** `mood.html` / `meeleolu.html`: a visitor picks up to three words from 36 moods and 26
subjects (solemn, misty, tender, stormy… sea, horses, still life…) or describes in their own words what they
would like to see, and sees the museum pictures that answer to them. The same
embeddings, against the words: `data/moods.py` writes each word as a few short phrases, embeds them with
CLIP's text side and scores every picture by its cosine to them, taken relative to the picture's own mean
over its set (moods against moods, subjects against subjects: what it is more than anything else) and made
z-scores per word, so several words add up evenly. Another 24 moods (hopeful, cosy, majestic…) are not chips;
typed descriptions reach them. Paintings, works on paper and all art are ranked apart; the best 400 of each are kept, by
work key, in the committed `data/moods.json`. A typed description goes to a small Cloudflare Worker
(`worker/`, set up as `worker/README.md` says; its address in `data/mood_api.json`), which asks Claude Haiku
for up to five of the 86 words, most important first — about $0.0012 a search; the sentence is not stored.
Without the Worker, typed words are matched to the vocabulary by stems in both languages (`build_mood.py`).
No model runs in the browser. A guide to looking, not a judgement of the work.

**Editorial.** The sixteen names on the landing page are chosen, not counted, and tagged *ed*. Decade
notes and the English medium vocabulary are editorial. Everything else on a record is the holder's.

## The site

The register groups by decade, artist or **auction sale** — every filter applying to each. A broad view
opens on a mosaic, one column per century and a cell per decade, each as large as its share. **For sale**
in the masthead opens everything a gallery is selling; **auctioned** opens the results, sale by sale.
Every gallery row links out with *For sale ↗*; every lot with its hammer price. The
**shortlist** (bookmark on each row) is kept in the browser, exports as CSV and shares as a link that
carries the keys. Each decade bar shows its for-sale share hatched, because since NOBA the 2020s bar
is 98% gallery stock and unsplit it read as the most-collected decade in Estonian history.

`site/a/` holds a static page per artist for crawlers in English and `site/k/` the same page in Estonian
(*k* for kunstnik), each naming the other as its `hreflang` alternate — the people who look these artists up
search in Estonian. Each links to related artists by school and period; the title and the snippet say what a
searcher wants to know (how many works, where, what kinds, when); the sitemap lists both languages with
alternates; the landing page's sixteen names are plain links to the pages, so a crawler has a way in. `site/404.html`
prefills a search from any stale artist address. Between the landing page and those leaves stand 188 hub
pages (`build_hubs.py`): by decade (`/decades/1920.html`, `/kumnendid/1920.html`), by medium, by museum and
by subject — a word in the title: *maastik*, *portree*, *Kalevipoeg*, *Toompea*, *kolhoos* — each with the
artists most represented, a wall of pictures and links onward, in both languages.

## One build

`site/` is the catalogue. It shards its data and fetches on demand, so it has no size limit, and it is built
and deployed by the push itself. A single-file snapshot (`register.html`, once published as a Claude
Artifact) was retired in September 2026: an artifact caps at 16 MB and cannot fetch at runtime, and the
catalogue outgrew it at around 52,000 works.

## Reusing the data

`data/data.json` is dictionary-encoded and nested, which suits the site and suits
nobody else. Flat exports with every value resolved, one row per work:

    site/data/export/works.csv.gz      122,668 rows
    site/data/export/artists.csv.gz     7,866 rows
    site/data/export/works.jsonl.gz     one JSON object per line

Rebuild them with `python3 data/export_csv.py`. `data/validate.py` runs the sanity
checks — no orphan artists, no impossible years, no undecoded HTML entities, no
Wikidata description contradicting a museum's own dates — and exits non-zero on a
failure, so a bad merge stops the build rather than shipping.

## Schema

`data/data.json` has four top-level keys: `meta`, `artists`, `works`, `vocab`.

Repeated string values are dictionary-encoded: fields listed in `meta.encoded` hold an integer
index into the same-named array in `vocab`. So `w.mu == 0` means
`vocab.mu[0] == "Eesti Kunstimuuseum"`.

**works** — one entry per artwork:

| Key | Meaning |
|---|---|
| `a` | index into `artists` |
| `t` | title |
| `y` | year (integer, `null` when undated) |
| `yl` | the date as the museum wrote it (`"ca 1840"`, `"1930s"`) |
| `e` / `ee` | object type, EN / ET *(encoded)* |
| `tc` / `tce` | technique, EN / ET *(encoded)* |
| `m` / `me` | material, EN / ET *(encoded)* |
| `mu` | holding museum *(encoded)* |
| `co` | collection within the museum *(encoded)* |
| `c` | EKM collection category *(encoded)* |
| `s` | source catalogue *(encoded)* |
| `kind` | `held` in a museum, `gallery` at a commercial gallery, `sold` a past gallery listing, `shown` exhibited, `auction` an auction result, `known` recorded in a catalogue raisonné (`kc`: painting, sketch or lost) |
| `gs`, `gl` | past listings only: 1 the gallery marked it sold / 0 no longer listed; month last seen for sale |
| `an`, `ad`, `as`, `ap`, `ao` | auction results only: sale name, sale month `YYYY-MM`, starting price €, hammer price €, sold (1/0) |
| `nu` | inventory number |
| `d` | description, as recorded by the museum |
| `dm` | dimensions, as recorded |
| `mi` / `oi` | MuIS and EKM object identifiers, for linking back |
| `n` | how many source objects this record represents |

**artists** — `n` name, `l` [birth, death], `b` biography, `c` work count, `cit` citizenships,
`born` birthplace, `qid` Wikidata ID, `wdesc` Wikidata description, `aff` art-historical
affiliation, `ben` English biography (CCA), `ls`/`bs`/`bens` provenance of each of those.

A note on `aff`: it is derived from the Wikidata description, not from citizenship. Citizenship
turned out to be the wrong instrument — P27 lists every state a person was ever subject to, so
it cannot tell Johann Köler (Estonian) from Otto Friedrich Theodor von Möller (Baltic German)
when both read "Russian Empire". `aff` **labels** origin; it does not filter anything out.

## Building

```bash
./build_site.sh          # rebuilds site/ from data/data.json (needs python3 and numpy)
node check_site.js site  # the smoke test the deploy runs (needs node and Chrome)
```

The site itself is plain HTML, CSS and JavaScript with no dependencies. It does use
`fetch` to load the data, so it needs to be served over HTTP — `file://` will not work:

```bash
cd site && python3 -m http.server 8000
```

## How this was collected

Museum records come from MuIS and the EKM Digital Collection. The first harvest read MuIS
per artist and per collection, cached locally, then parsed, with part of it through the bulk RDF
files MuIS publishes at `/rdf/collection/`. Everything since goes through **MuIS's OAI-PMH service**
(`muis_oai.py`): the interface MuIS provides for harvesters, which lists a museum's objects by
collection and returns each record in LIDO — maker with role and dates, title, work type,
technique, measurements, description, the pictures' media ids and pixel sizes. Tartu Art Museum's
prints, watercolours, portfolios, ex-libris, sculpture and new media, the Art Museum of Estonia's
print collection, and the art collections of the National, History, Maritime and Tartu City museums
came in this way, twelve requests in flight and every answer cached; records the museum has withdrawn
(`status="deleted"`) and objects without a maker are left out. The monthly run asks the service for
new objects in those collections only. Requests identify themselves as `EstonianArtCatalogue/1.0`;
the metadata is CC0 by MuIS's own statement. MuIS's object pages are never fetched again.

Gallery records come from each gallery's own public listings — WooCommerce's documented Store API
where one exists (Vernissage, NOBA), otherwise the pages themselves. NOBA's artist pages were read
once each for the artist's stated country of location, biography, and the addresses of their artwork
pages. Prices are never collected, and every record links back to the gallery's page. A site's
`robots.txt` is read before it is collected from, and the monthly run re-reads every one
(`data/robots_check.py`) and stops if any source says no, so a site that changes its mind is heard the
next month. Taavi Eelmaa's Lihtsad Kipskassid was taken out on 22 Oct 2026, when its file began
to refuse ClaudeBot, and Allee galerii's stock is no longer read since 29 Oct 2026, for the same reason (its records
stand as last read); Allee's coming auction lots
are still read from the Mac. Pictures go by the same rule: every script that opens one asks `data/picture_guard.py` first, so since 5 Nov 2026 none reads MuIS's, EKM's `/static`, `cms.tutar.ee` or Allee's, whose files refuse it; what was read before stays in the caches, and new pictures there go without. Each is fetched at the pace its file asks — `alleegalerii.ee`'s ten-second delay, for one —
and a page already read is not read again.

**Gallery stock is re-harvested monthly** by `.github/workflows/reharvest.yml`, at 04:00 UTC on the
1st: every gallery fetched afresh, new MuIS objects taken through OAI-PMH, rebuilt and smoke-tested,
README figures updated, the data committed (the push then builds and deploys the site). `data/harvest_guard.py`
refuses the run if any gallery comes back empty or down more than 40%, and `data/data_guard.py` refuses a
merge whose works, artists, pictures, museum holdings or auction lots fall more than 3% — or any of the fifty
largest artists more than 15% — against the committed dataset; so a redesigned site fails
loudly rather than vanishing quietly. The museum sources are never re-crawled by it.

**Images, for public-domain works only.** A museum record shows the holder's own photograph — loaded
from the museum's server when the record is opened, never copied or stored here — when the work is out
of copyright: the artist dead more than seventy years, or born more than 156 years ago with no death
recorded. A faithful photograph of a public-domain work is not itself protected: Autoriõiguse seadus § 5 p. 9
(in force 7 January 2022, implementing Directive (EU) 2019/790 art. 14) takes the Act away from *any material
obtained by reproducing a work of visual art whose term of protection has expired*, unless the reproduction is
an original creation of its own — which a museum's record photograph is not. That holds whatever a catalogue's
rights label says; MuIS marks most images *rights undetermined*, EKM's notice claims its site's content. Images
appear only inside a record, are never offered for download, and any holder can have one removed by asking. Everything by a later artist has no image — a rule of this catalogue, recomputed each January
from life + 70, not a line the law draws at 1955. MuIS's open-data RDF says it in one sentence: *metadata can be used
according to CC0 licence; usage of digital images may be subject to restrictions* — and for a faithful photograph
of a public-domain work no such restriction can rest on copyright. MuIS images come by media id from the record,
the same id MuIS's persistent identifier `opendata.muis.ee/dhmedia/<id>` names, which the picture links to;
EKM's by the file path the search listing pairs with each object (`data/ekm_images.py`) — the object
pages sit behind a login and show a highlights carousel to everyone else, which an earlier pass had
read as the object's image.

A work a gallery is selling now shows the gallery's own photograph, embedded from the gallery's server
and captioned with the gallery, for as long as the listing is live — the one case where the party who
owns the picture wants it seen. A lot in a coming auction is treated the same way: the house's
photograph, embedded from the house's server, while the sale is ahead. Once a listing or a sale is
over, only a work by a public-domain artist keeps its picture — no copyright is left in the work, and
a plain photograph of it gets none either (art. 14 of the EU copyright directive); for a later artist,
nobody but this catalogue has an interest in illustrating a past sale, and the artist and the buyer may
have one against. Any holder or rights holder can have an image removed by asking.

**First paint.** The landing page's door and the opening of the artwall are baked into `index.html` at build
(`build_landing.py`), so a visitor sees the catalogue in the first quarter-second; the app, once its index
(2.9 MB gzipped, 18 MB parsed) has arrived, takes over with the same tiles in the same order. A link into any
other view clears the baked landing at once. A wall reads its pictures' addresses from `data/pics.json`,
one file for every pictured work, not from the decade shards it used to fetch for them. The biographies are not in the index: `data/bios.json` is fetched
on idle after the landing has painted, or the moment an artist's page asks for one.

**Typing.** A search is matched once per query, and a query that extends the last one is looked for only
among the last one's results; the decades below the fold are laid out only when scrolled to
(`content-visibility`). An open record stays where it is on the screen when the register is redrawn.

**Coming up at auction.** The six auction harvesters read the houses' coming sales as well as their past
ones, and keep a coming sale's lots apart (`data/upcoming.py` → `upcoming_records.json`): artist, work, the
starting price as the house published it, the sale and its date, a link to the lot, the house's picture of it. `merge.py` joins them to
artists already in the catalogue (a coming lot adds no artist) and to any earlier sale of the same title.
They show on the artist's page and on `/upcoming.html` · `/tulemas.html`, beside the artist's record at
auction; never counted as works, never with bids (they change by the hour), each with the house's picture embedded
from the house's server, and gone once the sale's day has passed. A house puts its catalogue online two to four weeks ahead,
so the houses are read weekly (`.github/workflows/auctions.yml`, Mondays), past sales from a cache. A sale in
the current month with no hammer price on any lot counts as coming, so it is never recorded as a sale
where nothing sold.

**For sale, weekly.** Gallery stock is read every Thursday (`.github/workflows/galleries.yml`): the ten
galleries and NOBA afresh, the ledger, a merge, the same guards as the monthly run (a collapsed harvest or a
merge that loses records stops it), and the deploy. Monthly, a work sold on the 3rd stayed for sale until the
1st. The museum sources stay monthly. The three data jobs share one lock, so they never run side by side, and
every job gives the smoke test one retry before failing: a headless browser on a shared runner can miss a beat.

**Embeds.** Every artist, decade and subject has a strip for other people's pages — `/embed/<slug>.html`,
`/embed/et/<slug>.html` (`build_embed.py`): six pictures from the holders' own servers, the count, a link
back, nothing else — no prices, no auction line, no header. It follows the host page's light or dark scheme,
its links open in the host page, and it is not indexed; the embed code offered on each artist and hub page
pairs the iframe with a plain link to the page, which is the link that counts. The rule for the pictures is
the wall's: public-domain works and live gallery stock, embedded, never copied.

**Dark by default.** The page's own colour is dark; *Light* is a choice the browser remembers
(`localStorage`), stamped on `<html>` before the first paint so a light reader never sees a flash of
dark. There is no *auto*: the catalogue does not follow the operating system. The static artist and
stats pages follow the same rule. A link does not carry the theme.

**Return visits.** The data files are named by their content (`index.json?v=<hash>`), so a copy can never be
stale, and `sw.js` — a service worker — keeps them in the browser's Cache Storage: the second visit reads the
index from disk and downloads nothing until the data changes, when the new file is a new address and the old
one is dropped. Pages themselves always come from the network; the last copy opens offline.

**The first visit.** Measured on a phone-speed processor at 10 Mbps, the catalogue took 9 s to answer, 18 s at
5 Mbps: the landing wall's pictures loaded first — 25 of them, 7 MB, on a phone showing four — and took the
connection from the data, which then parsed 19 MB. Now a wall's first row loads at once and the rest as it
comes within 600px of the screen (`window.__lz` in `tpl_head.html`; the browser's own lazy loading fetched
everything within 1,250–2,500px), the index is no longer queued at low priority, and the works ship column
by column (`build_site.py`, `columns`; the app rebuilds the same records): 2.8 → 2.3 MB to download, 19 → 13 MB
to parse. 4.8 s at 10 Mbps, 7.9 s at 5 Mbps. The baked landing wall, six columns, wraps to three or two on a
narrower screen — on a phone it had been six tiles 48 pixels wide. `.dev/gzserve.js` serves `site/` gzipped
as GitHub Pages does, for measuring (`MBPS`, `CPU` and `PROFILE` in `.dev/cdp.js`; `.dev/` is not committed).

**Less on the page.** The masthead is the title, the two switches and the four figures (two of them doors:
*for sale* and *auctioned*); the tagline, the standfirst and the source note went (the stats page and this
README carry them), with the *Link to this view* button (the address bar is the link), the count line over
the wall, the source tags on rows (the record keeps them), the counts on the door's names, and two of the
footer's three paragraphs. Nothing the site could do was removed; it stopped being on the first screen.

**The artwall.** The untouched page opens on it — the fifty-four chosen works, then the door's names — with
the histogram, the door and the search as the ways into everything else; and a view with twelve pictures
or more — an artist, a decade, a search — opens as an artwall of them, paintings first, the works without a
picture listed beneath; *List* and *Artwall* switch it for that view — change the artist, decade or search and the rule decides again — and a choice travels in the link. The tiles
are the same images as the records, loaded from the holders' and galleries' servers as they scroll
into view, seventy-two at a time. On an artist's own wall the key works come first; on a mixed wall
— a decade, a search, the whole catalogue — the sixteen names of the door and every highlighted work
come first and the artists take turns, dealt in a fixed shuffle rather than by year; and before all of
that, fifty-four works chosen by hand (`data/masterpieces.json`, in order: *Norra maastik männiga*, *Truu
valvur*, *Põrgu*, *Lennuk*, *Linda kivi kandmas*, *Marie Underi portree* …) open the whole catalogue's wall. Nothing is on the artwall
that is not in a record.

**The colour chart.** A museum's photograph often has a colour chart or a grey scale standing beside the
painting. `data/chart_side.py` reads each museum photograph once (as the shape and embedding reads did;
nothing is kept) and looks for the chart itself — a patch of twenty-four pixels holding four vivid hues,
three of them cool, is a chart, not a painting's edge — and records which side it is on and how much of
the width or height it takes. The tile and the record's picture then show the photograph less that band,
cropped from the chart's side only, so the painting keeps all its edges; the link opens the whole file.
An earlier rule cropped from the centre wherever the photograph's shape differed from the record's
dimensions, which found charts where there were none — a frame, an oval, a sheet measured differently —
and cut the painting itself. A photograph without a chart is shown whole. The monthly run reads the new
photographs (only those not read before); `data/chart_sides.json` is committed.

**The galleries' smaller copies.** A gallery's photograph was the file it uploaded — 1,300 to 2,700 pixels across,
500 to 750 KB — for a tile under 300 pixels wide. The WordPress galleries (Allee, Vernissage, Kogo, Artrovert) keep
a copy of every upload 768 pixels wide on their own servers; `data/img_small.py` works out each one's name from the
picture's shape, checks it is there, and records it in `data/img_small.json` (committed; each picture checked once,
in the monthly run). The wall, the landing page and the hub pages show the copy; an opened record the full picture.
The For sale wall's first 72 tiles went from 35.5 MB to 14.5 MB. MuIS, NOBA and Tütar serve one size only.

**What comes first on an artist's wall.** Paintings, then watercolours, sculpture, drawings and prints; and for
thirteen artists whose key works are a matter of record — Wiiralt's *Põrgu* and *Kabaree*, Mägi's Norway and
Saaremaa pictures, Köler's *Truu valvur*, Raud's and Kallis's Kalevipoeg cycles — those works come before the
rest, in the order `data/highlights.json` gives them, the finished work before its studies. A hand-kept list,
open to correction. Impressions of one print, casts of one sculpture and the versions of a highlighted
composition show as one tile, marked ×n.

**Visits are counted, visitors are not.** The site loads GoatCounter, which keeps a count of page
views by page, referrer and country, without cookies and without storing anything that identifies
a person.

## Licence

Code: MIT (see `LICENSE`).

**Data is mixed, and the split is in the data itself.** Records marked `kind: held` —
97,006 of them, 79.9% — derive from museum metadata published under CC0, which carries no
restriction on reuse, commercial included. The 9,985 records marked `kind: gallery` come from
commercial galleries and the NOBA marketplace, which grant no licence; they are included as a
public catalogue of current work, and anyone reusing this dataset should decide for themselves
whether to keep them. One filter on `kind` separates the two. Biographies and birth years tagged
*NOBA* are NOBA's or the artist's own text.

Attribution to the holding institution is carried in every record, and every record links back
to its source.

**What this catalogue adds is not licensed for reuse.** The writing on museaal.ee and in this
repository — page texts, circle and hub descriptions, translations — and the selection behind the
artwall, the moods and the circles are © Bert Peterson, all rights reserved, and the catalogue as a
whole is protected as a database under EU law. The records and exports are free to reuse on the
terms above; mirroring or republishing the site itself is not. Ask at info@museaal.ee.

Corrections and removal requests are welcome — open an issue on this repository.
