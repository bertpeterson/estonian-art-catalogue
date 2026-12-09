# -*- coding: utf-8 -*-
"""Read every gallery's and house's robots.txt before the monthly harvest; stop if one says no.

"No" is any of: `Disallow: /` for all agents, for this project's agent, or for ClaudeBot (the
agent of the assistant that runs this project -- it is treated as addressed to us); or a
Cloudflare Content-Signal line with `search=no` (a catalogue that lists works and links back is
search in that vocabulary). A missing file, or one that only fences off admin paths, is a yes.
Exit 1 stops the workflow before anything is fetched, the same way harvest_guard.py does after.
"""
import re, sys, urllib.request

HOSTS = ["haus.ee", "www.kogogallery.ee", "temnikova.ee", "www.tutar.ee", "www.artrovert.ee", "rukigalerii.ee",
         "vernissage.ee", "eestikunstioksjonid.ee", "www.vaal.ee", "oksjon.vaal.ee",
         "www.e-kunstisalong.ee", "ostanoortkunsti.ee", "kunstikoda.ee", "noba.ac", "konradmagi.ee", "artner.ee", "artandtonic.art", "tokkoarrak.ee", "www.artman.ee", "www.artisoon.ee", "artkeller.ee", "www.idla.ee", "avangardgallery.eu", "media.voog.com", "galeriitruus.ee"]
# Lihtsad Kipskassid (www.lihtsadkipskassid.ee and its R2 bucket) left on 22 Oct 2026: its robots.txt
# began to say Disallow: / to ClaudeBot. kipskassid.py is kept for the day the artist says yes.
# Allee galerii's stock is no longer read since 29 Oct 2026, for the same reason; its records stand as
# last read (allee.py is kept). Its coming auction
# lots are still read on the Mac by allee_coming.py, under the file's User-agent: * group.
UA = "EstonianArtCatalogue/1.0 (museaal.ee; contact info@museaal.ee)"
OURS = {"*", "estonianartcatalogue", "claudebot", "claude-user", "claude-searchbot", "anthropic-ai"}

def verdict(txt):
    """(ok, reason) for one robots.txt"""
    groups, last_ua = [], False          # a run of User-agent lines opens one group
    for raw in txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line: continue
        m = re.match(r"(?i)content-signal\s*:\s*(.*)", raw.strip())
        if m and re.search(r"search\s*=\s*no", m.group(1), re.I): return False, "Content-Signal search=no"
        k, _, v = line.partition(":"); k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if not last_ua: groups.append(([], []))
            groups[-1][0].append(v.lower()); last_ua = True
        else:
            last_ua = False
            if k == "disallow" and groups: groups[-1][1].append(v)
    for ags, dis in groups:
        if any(a in OURS or a.startswith("claude") for a in ags) and any(d in ("/", "/*", "*") for d in dis):
            return False, f"Disallow: / for {', '.join(ags)}"
    return True, "ok"

# The addresses the harvesters ask for, where a site's rules could close one path and
# not the rest: Tokko & Arrak's closes "?format=json" to every agent -- the whole site is
# open, the JSON view is not. Each is tested as this project's agent and as "*".
PATHS = {"artner.ee": ["/wp-json/wc/store/v1/products?per_page=100&page=1"], "www.artman.ee": ["/wp-json/wc/store/v1/products?per_page=100&page=1"],
         "artandtonic.art": ["/wp-json/wc/store/v1/products?per_page=100&page=1"],
         "artkeller.ee": ["/wp-json/wc/store/v1/products?per_page=100&page=1"],
         "www.idla.ee": ["/wp-json/wc/store/v1/products?per_page=100&page=1&category=349"],
         "galeriitruus.ee": ["/pood/", "/wp-content/uploads/2026/10/work.jpeg"],
         "avangardgallery.eu": ["/e-pood", "/et/products/work"], "media.voog.com": ["/0000/0038/5639/photos/work_block.jpg"],
         "www.artisoon.ee": ["/tooted", "/graafika/work", "/photos/work.webp"],
         "tokkoarrak.ee": ["/kunsti-muuk", "/kunsti-muuk?offset=200", "/kunsti-muuk/p/work"],
         "noba.ac": ["/wp-json/wc/store/v1/products?per_page=100&page=1", "/et/kunstnik/artist/", "/et/kunst/work/"],
         "vernissage.ee": ["/wp-json/wc/store/v1/products?per_page=100&page=1"]}
def allowed(txt, agent, path):
    """RFC 9309 with Google's wildcards: the group naming the agent, else "*"; the longest
    matching rule wins, Allow on a tie; "*" matches anything, "$" ends the path. (Python's
    urllib.robotparser knows no wildcards: it let "/*?format=json" through.)"""
    groups, cur, last_ua = [], None, False
    for raw in txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        k, _, v = line.partition(":"); k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if not last_ua: cur = ([], []); groups.append(cur)
            cur[0].append(v.lower()); last_ua = True
        elif k in ("allow", "disallow") and cur is not None:
            cur[1].append((k, v)); last_ua = False
        elif k: last_ua = False
    mine = [g for g in groups if any(a != "*" and agent.lower().startswith(a) for a in g[0])] or [g for g in groups if "*" in g[0]]
    rules = [r for g in mine for r in g[1] if r[1]]
    def match(pat):
        rx = "^" + re.escape(pat).replace(r"\*", ".*")
        if rx.endswith(r"\$"): rx = rx[:-2] + "$"
        return re.match(rx, path)
    hits = sorted(((len(v), k == "allow") for k, v in rules if match(v)), reverse=True)
    return not hits or hits[0][1]
def paths_ok(h, txt):
    shut = [p for p in PATHS.get(h, []) for ua in ("estonianartcatalogue", "*") if not allowed(txt, ua, p)]
    return (False, f"closes {shut[0]}") if shut else (True, "ok")

# Picture and museum hosts: their files are read and reported, never a stop (a refusal in HOSTS ends
# the run, and these refuse). data/picture_guard.py is what keeps scripts off them; its PINNED list
# is changed by hand, so a line here that differs from it is the prompt to look.
WATCH = {"www.muis.ee": ["/digitaalhoidla/api/meedia/pisipilt?id=1", "/dhmedia/1", "/OAIService/OAIService"],
         "opendata.muis.ee": ["/object/1", "/dhmedia/1"],
         "digikogu.ekm.ee": ["/static/preview/image/a/t2_b.jpg", "/ekm/search/"],
         "cms.tutar.ee": ["/uploads/gallery/a.jpeg"], "alleegalerii.ee": ["/wp-content/uploads/a.jpg"],
         "artrovert.ee": ["/wp-content/uploads/a.jpg"], "static1.squarespace.com": ["/static/a/b/c/1/a.jpg"],
         "images.auctionet.com": ["/a.jpg"]}
def watch():
    from picture_guard import PINNED, refuses
    print("\nPicture and museum hosts (warn only; data/picture_guard.py keeps scripts off them):")
    for h, paths in WATCH.items():
        pinned = [p for p in paths if refuses(PINNED.get(h, ""), p)]
        try:
            r = urllib.request.Request(f"https://{h}/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(r, timeout=30) as f: txt = f.read().decode("utf-8", "replace") if f.status == 200 else ""
        except Exception as e:
            print(f"  ?    {h:28} robots.txt unread ({e}){'; stays shut, pinned' if pinned else ''}"); continue
        shut = [p for p in paths if refuses(txt, p)]
        opened, closed = [p for p in pinned if p not in shut], [p for p in shut if p not in pinned]
        if opened: print(f"  WARN {h:28} no longer closes {opened[0]}; still pinned shut in picture_guard.py")
        elif closed: print(f"  WARN {h:28} closes {closed[0]}; the guard skips it, and it is not pinned")
        elif shut: print(f"  shut {h:28} closes {shut[0]}, as pinned")
        else: print(f"  ok   {h}")

def main():
    bad = []
    for h in HOSTS:
        try:
            r = urllib.request.Request(f"https://{h}/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(r, timeout=30) as f: txt = f.read().decode("utf-8", "replace") if f.status == 200 else ""
        except Exception as e:
            txt = ""
        ok, why = verdict(txt)
        if ok: ok, why = paths_ok(h, txt)
        print(f"  {'ok ' if ok else 'NO '} {h:28} {why}")
        if not ok: bad.append((h, why))
    try: watch()
    except Exception as e: print(f"\npicture and museum hosts not read: {e}")      # warn only, whatever happens
    print()
    if bad:
        print("ROBOTS: a source asks not to be collected from; the run stops here:", bad); sys.exit(1)
    print(f"ROBOTS: {len(HOSTS)} sources read, none says no")

if __name__ == "__main__":
    main()
