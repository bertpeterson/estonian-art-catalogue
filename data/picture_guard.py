# -*- coding: utf-8 -*-
"""May a script read this picture? The one answer every picture reader takes -> readable()

robots_check.py hears the galleries' page hosts once a run, and stops the run on a refusal. It
never looked at where the pictures are, and four hosts that serve them refuse scripts. So every
script that opens a picture (shapes, colours, charts, CLIP) filters its to-do list here first:

    todo = readable(todo, url_of, "lookalikes")

A refused picture leaves the list before any request. It is not an error and is not retried, it
just stays as it is: what the caches already hold for it stays in use, a new picture goes without
a vector, a shape or colours, and the site still shows it, embedded from its holder as ever. Each
run prints how many it left out, per host. Should a host open up, its pictures are read again by
the next run that finds them on its list, once its line below is gone.

The rule is robots_check.py's own: no if the file refuses this path to all agents, to ours or to
ClaudeBot, wildcards included, or says no to the whole site. PINNED holds what the hosts' files
said when audited, 5 Nov 2026, so they stay shut with no request at all, even if a robots.txt
cannot be read. Any other host's file is read live, once a run; a missing or unreadable one is a
yes, as in robots_check.py. check_site.js keeps its headless Chrome off the same hosts.
"""
import collections, urllib.parse, urllib.request

from robots_check import OURS, UA, allowed, verdict

MUIS = "User-agent: *\nCrawl-delay: 30\nDisallow: /*/*\n"       # pisipilt, the dhmedia address, all of it
ALLEE = "User-agent: ClaudeBot\nDisallow: /\n"                  # only to ClaudeBot; allee_coming.py is the documented exception
PINNED = {"www.muis.ee": MUIS, "opendata.muis.ee": MUIS,
          "digikogu.ekm.ee": "User-agent: *\nDisallow: /static\n",     # the /ekm/search listing is allowed
          "cms.tutar.ee": "User-agent: *\nDisallow: /\n",              # www.tutar.ee, where the pages are, is fine
          "alleegalerii.ee": ALLEE, "www.alleegalerii.ee": ALLEE}
_live = {}          # host -> its robots.txt, read once a run


def refuses(txt, path):
    """robots_check.py's rule, for one path of one robots.txt"""
    return not verdict(txt)[0] or not all(allowed(txt, agent, path) for agent in OURS)


def _robots(scheme, host):
    if host not in _live:
        try:
            r = urllib.request.Request(f"{scheme}://{host}/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(r, timeout=20) as f: _live[host] = f.read().decode("utf-8", "replace") if f.status == 200 else ""
        except Exception:
            _live[host] = ""
    return _live[host]


def may_read(url):
    u = urllib.parse.urlsplit(url); host = (u.hostname or "").lower()
    path = (u.path or "/") + ("?" + u.query if u.query else "")
    if refuses(PINNED.get(host, ""), path): return False
    return not refuses(_robots(u.scheme or "https", host), path)


def readable(items, url=str, label="pictures"):
    """The items whose picture may be read, in order; url(item) gives its address. Prints the rest, per host."""
    keep, shut = [], collections.Counter()
    for it in items:
        u = url(it)
        if may_read(u): keep.append(it)
        else: shut[(urllib.parse.urlsplit(u).hostname or "").lower()] += 1
    hosts = ", ".join(f"{h} {n:,}" for h, n in sorted(shut.items())) or "no host"
    print(f"{label}: {sum(shut.values()):,} of {len(keep) + sum(shut.values()):,} pictures to read are refused by robots.txt and skipped ({hosts})", flush=True)
    return keep
