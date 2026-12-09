# museaal.ee — Estonian Art Catalogue

Static site at https://museaal.ee, built from `data/data.json`. This repo is public on GitHub: keep
anything private (keys, accounts, personal plans, correspondence) out of this file and out of commits.

## Build, test, deploy

- After data changes: `cd data && python3 merge.py`, then `./build_site.sh` (writes `site/`, which is
  gitignored; `i18n.json` is generated from `i18n.py` there).
- Smoke test: `node check_site.js` (headless Chrome over `site/`).
- Local preview with the live assistant: `.claude/launch.json` "museaal-local" (port 8767) serves `site/`
  and answers `/ask` with the current `worker/mood-worker.js` (`.dev/serve.mjs`). Build first.
- Deploy = push to `main`; `.github/workflows/pages.yml` builds and deploys. Commit locally and push only
  when the user says to publish.
- Scheduled workflows: `probe.yml` daily, `auctions.yml` Mondays, `galleries.yml` Thursdays,
  `reharvest.yml` on the 1st of the month.

## Rules

- Images (2026-12-09, user's call): every picture the sources have, whatever the artist's dates:
  museum works from MuIS / EKM, gallery stock and past listings, auction lots coming and past, all
  embedded from the holder's own server and named. Embed, never copy. Removal on request via info@.
- Prices: asking prices of current stock (`data/asking_price.py`). A sold gallery work keeps a price
  only when its own page still shows it (Allee: "12 000 € Müüdud."), read fresh from that page and
  shown as "sold · listed at X €" (`lp`), never as what it sold for and never from an older snapshot.
  
- "The artwall" means the curated first page of the landing wall, `data/masterpieces.json`. Removing
  a work from it never removes it from the catalogue.
- Scripts read a picture only through `data/picture_guard.py` (`readable()`): MuIS, EKM `/static`, `cms.tutar.ee`
  and Allee refuse scripts in robots.txt, so new pictures there get no vectors, shapes or colours. Any new picture
  reader goes through it. Visitors' browsers embedding pictures are a separate matter and unchanged.
- Never print or echo an API key in tool output.
- Never sign in to an account (Cloudflare, Google, GitHub) for the user.

## Pipelines

- Art by mood: CLIP runs locally only, in `data/.venv-clip`. After new pictures (those `data/picture_guard.py` allows), run
  `lookalikes.py`, `same_pictures.py`, `moods.py`, then `taste.py`, and commit `lookalikes.json` +
  `same_pictures.json` + `moods.json` + `taste_vecs.json`;
  CI cannot run CLIP on museum pictures. Never refit `taste_proj.npz` without redoing `stock_taste.json` too.
- Picture borders: `data/gallery_trim.py` (run locally in `data/.venv-clip`, then `merge.py`) measures the empty
  border a gallery's file carries (Artrovert and Idla Antiik, `HOSTS`); tiles draw the picture without it
  (`tb`: `object-view-box`, and `trim.js` from `data-tb` in Safari and Firefox; `?tb=js` forces the latter).
  CI does not run it: `data/local_cuts.sh` does, daily on the local machine (launchd, `ee.museaal.local-cuts`),
  for this and the heads below, against the published data.json. It commits nothing: the two files go out with
  the next push, and the build gives new works their cuts (`data/picture_cuts.py`), no merge needed.
  `--sheet` writes a before/after contact sheet.
- Heads in the Buy Art row: `data/stock_heads.py` (locally in `data/.venv-clip`, then `merge.py`) finds the faces in
  stock pictures that are not square; the home row's square tile is cut where they stay in (`hp`, object-position).
  CI does not run it: new stock is cut from the middle until the daily local run's files are pushed.
- Buy art (`find.html` / `leia.html`): `build_ask.py` writes the pages and `site/data/stock.json`;
  stock moods and taste vectors come from `data/stock_moods.py`. "For you" ranks stock by My List
  (`museaal.shortlist` in the browser, same list as the register's bookmark).
- My List has two halves: works (`museaal.shortlist`) and artists (`museaal.artists`, page slugs). Signed in,
  both sync as one Worker list, artists as `@slug`. Saved artists and works lead the landing wall; saved
  artists are marked in the coming sales (register and /upcoming).
- Worker: edit `worker/template.js`; it generates `worker/mood-worker.js`, which the user pastes into
  Cloudflare. Any Worker change needs that re-paste before it is live.
- Translations: `data/translate.py`, cached in `data/translations.json`, applied in `merge.py`.
