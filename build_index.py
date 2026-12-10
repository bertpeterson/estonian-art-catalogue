# -*- coding: utf-8 -*-
"""Assemble site/index.html: the head from tpl_head.html (its empty labels filled in
English, the masthead figures and the description from the data, the preload and the
shared-link picture), the baked landing page from site/landing.json, and the app from
tpl_app.html with its data files' versions filled in. Run by build_site.sh after
build_site.py and build_landing.py. It used to live inline in build_site.sh, where it
also patched the app's shard loader and boot sequence into the template by text
substitution; those are in tpl_app.html itself now."""
import hashlib
def _v(p):
    # GitHub Pages serves data/*.json with cache-control: max-age=600, so for ten
    # minutes after a deploy a returning browser keeps the old copy -- which is how
    # a fixed i18n.json still rendered "th_auto" on the live site. Versioning each
    # URL by its own content means a changed file is a different URL and is fetched
    # immediately, while an unchanged one stays cached.
    return hashlib.sha1(open(p,'rb').read()).hexdigest()[:8]
V_INDEX, V_I18N = _v('site/data/index.json'), _v('site/data/i18n.json')
V_BIOS = _v('site/data/bios.json')     # its own key: a biography can change while the index does not
import json, re
import script_mark as SM  # the build's mark on its own inline scripts (csp.py)
_m = json.load(open('data/data.json',encoding='utf-8'))
_meta, _ys = _m['meta'], [w['y'] for w in _m['works'] if w.get('y')]
# Two descriptions shipped before -- one here, one in the template -- and the template's
# quoted "52,000 artworks by 3,600 artists" from whenever it was last typed. One, from the data.
DESC = ('<meta name="description" content="A catalogue of %s works of art by %s artists in Estonian public '
        'collections and galleries, %d\u2013%d. Museum records from MuIS and the EKM Digital Collection, gallery '
        'stock from the galleries\' own catalogues; every record links back to its source.">'
        % (f"{_meta['works']:,}", f"{_meta['artists']:,}", min(_ys), max(_ys)))
import list_sync as LS   # My List across devices: its script, first in the head
h=SM.mark(open('tpl_head.html',encoding='utf-8').read())   # the build's own scripts marked before anything goes in
a=SM.mark(open('tpl_app.html',encoding='utf-8').read())
miss=[]
head='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
''' + DESC + '''
''' + LS.TAG + '''
'''
# The masthead figures are in the HTML from the first paint. They were "0" placeholders
# the app filled once the 11 MB index had loaded, so a reload showed 0 · 0 · 0 for a
# moment; the app still overwrites them, but with the same numbers.
_holders = {w['mu'] for w in _m['works'] if w.get('kind') == 'gallery'}
_auc = sum(1 for w in _m['works'] if w.get('kind') == 'auction')
for _id, _val in (('stat-w', _meta['works']), ('stat-a', _meta['artists']), ('stat-m', _meta['museums'] if 'museums' in _meta else len({w['mu'] for w in _m['works'] if w.get('kind', 'held') == 'held'})),
                  ('stat-g', len(_holders)), ('stat-au', _auc)):
    h = h.replace(f'<b id="{_id}">0</b>', f'<b id="{_id}">{_val:,}</b>', 1)
h = h.replace('id="stat-auc" hidden>', 'id="stat-auc">', 1)
# Every label the HTML leaves empty for the app to fill is filled at build time with
# its English text, from the same dictionary. The first paint then reads as a page,
# not a skeleton; the app re-applies the visitor's language on load as before. The
# subtitle's year placeholders are the real years. The "(hidden after load)" attributes
# that kept the empty header from showing are dropped for the same reason.
import re as _re
_I = json.load(open('i18n.json', encoding='utf-8'))
def _fill(m):
    tag, attrs, key = m.group(1), m.group(2), m.group(3)
    txt = _I['EN'].get(key, '')
    if key == 'sub': txt = _re.sub(r'\d{4}\s*[–-]\s*\d{4}', f'{min(_ys)}–{max(_ys)}', txt)
    return f'<{tag}{attrs}data-i18n="{key}"{m.group(4)}>{txt}</{tag}>'
h = _re.sub(r'<(\w+)([^>]*?)data-i18n="([a-z_0-9]+)"([^>]*)></\1>', _fill, h)
def _fillh(m):
    tag, attrs, key = m.group(1), m.group(2), m.group(3)
    return f'<{tag}{attrs}data-i18n-html="{key}"{m.group(4)}>{_I["HTML_EN"].get(key, "")}</{tag}>'
h = _re.sub(r'<(\w+)([^>]*?)data-i18n-html="([a-z_0-9]+)"([^>]*)></\1>', _fillh, h)
# the Artwall button, its count's place held until the app counts (#viewctl in tpl_head.html)
h = h.replace('<button id="v-wall" aria-pressed="true"></button>', '<button id="v-wall" aria-pressed="true">' + _I['EN']['v_wall'] + '<span class="v-n" style="visibility:hidden">00,000</span></button>', 1)
a=a.replace('__V_BIOS__',V_BIOS).replace('__V_INDEX__',V_INDEX).replace('__V_I18N__',V_I18N)
# the head's early Estonian (tpl_head.html): every label on the page, inline, so it is there at the first paint
_keys = set(_re.findall(r'data-i18n="([a-z_0-9]+)"', h + a)) | {"fs_lede", "searchph", "doctitle", "v_wall"}
_E = {k: _I['ET'][k] for k in sorted(_keys) if k in _I['ET']}
if 'sub' in _E: _E['sub'] = _re.sub(r'\d{4}\s*[–-]\s*\d{4}', f'{min(_ys)}–{max(_ys)}', _E['sub'])
_H = {k: _I['HTML_ET'][k] for k in sorted(set(_re.findall(r'data-i18n-html="([a-z_0-9]+)"', h + a))) if k in _I['HTML_ET']}
h = h.replace('__ET_STRINGS__', json.dumps({"E": _E, "H": _H}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), 1)
# the index's download starts as the head is parsed, not when the script at the foot
# of the page runs; crossorigin matches fetch()'s default mode, so the one download
# serves both. Not low priority any more: the wall's pictures past the first row wait
# until they near the screen (window.__lz), so the first row and the index share the
# connection instead of forty pictures taking it
h=h.replace('<meta property="og:type"', f'<link rel="preload" href="data/index.json?v={V_INDEX}" as="fetch" crossorigin>\n<meta property="og:type"',1)
body=h.replace('<meta charset="utf-8">\n','',1)
body=re.sub(r'<meta name="description"[^>]*>\n?','',body,count=1)   # the template's static copy
# the shared-link card: the same description, and the first of the chosen works as its
# picture -- the holder's own file, by reference, as on the wall
body=re.sub(r'<meta property="og:description" content="[^"]*">', DESC.replace('name="description"','property="og:description"'), body, count=1)
_top=min((w for w in _m['works'] if w.get('mp') is not None and w.get('im')), key=lambda w: w['mp'], default=None)
import html as _html
if _top:
    _im=_top['im']
    _src=(f"https://www.muis.ee/digitaalhoidla/api/meedia/pisipilt?id={_im[2:]}" if _im.startswith("m:")
          else "https://digikogu.ekm.ee/static/preview/image/"+re.sub(r"/([^/]+)$", r"/t2_\1", _im[2:]) if _im.startswith("e:") else _im[2:])
    _alt=(_top.get('t') or '')+', '+_m['artists'][_top['a']]['n']
    body=body.replace('<meta name="twitter:card" content="summary">',
        f'<meta property="og:image" content="{_html.escape(_src)}">\n<meta property="og:image:alt" content="{_html.escape(_alt)}">\n<meta name="twitter:card" content="summary_large_image">',1)
    print("og:image:", _alt)
# the landing page's first paint, baked (build_landing.py): the door and the opening of
# the artwall as plain HTML, cleared at once by an inline script when the address names
# another view, and replaced by the app when it boots
import json as _json, os as _os, html
# The eras under their bars from the first paint: the app's renderEras, run on the baked bars as
# the parser reaches them (the Estonian swap has run by then), so a reload no longer shows the
# band empty and then filled. Hidden on a wide screen until placed (tpl_head.html .eras.baked).
ERAS_JS=(SM.OPEN+'(function(){var el=document.getElementById("eras"),bars=document.getElementById("bars");'
 'if(!el||!bars||innerWidth<1001)return;var box=el.getBoundingClientRect(),cells=bars.querySelectorAll(".bar-btn[data-dec]"),early=bars.querySelector(".early-btn");'
 'el.querySelectorAll(".era").forEach(function(a){var lo=a.dataset.lo?+a.dataset.lo:null,hi=+a.dataset.hi,f=null,l=null;'
 'if(lo===null&&early)f=l=early;else cells.forEach(function(c){var m=+c.dataset.dec+5;if(m>=(lo===null?-1e9:lo)&&m<=hi){f=f||c;l=c}});'
 'if(!f){a.remove();return}var x=f.getBoundingClientRect().left-box.left,r=l.getBoundingClientRect().right-box.left;'
 'a.style.left=x.toFixed(1)+"px";a.style.width=Math.max(0,r-x-2).toFixed(1)+"px"});'
 'el.classList.remove("baked");el.querySelectorAll(".era").forEach(function(a){if(a.scrollWidth>a.clientWidth&&a.dataset.short)a.textContent=a.dataset.short})})()</script>')
# Every view deals its own artwall from the baked 72 and the pool beside them (build_landing.py, the same rule):
# the masterpieces by rank, each slipped up to 36 places, the first 36 of them and then twelve by chance; two key
# works a row of six, their artists taking turns. Laid into as many columns as the app's own wall has at this width
# (wallCols in tpl_app.html: six, four, three, or two on a phone -- 2026-11-16, the six baked columns wrapped two to
# a row there, three walls one under the other), shortest next, before the first paint; the seed and the order go
# where the app reads them (data-seed, data-keys), so its wall is this one. data-dealt takes the wrap off (tpl_head.html).
# A reader coming back keeps the wall they left (2026-11-16): by the Back button, or by a link from another page of
# the site (an artist's), the view takes the tab's last seed (sessionStorage museaal.deal) and so deals the same
# wall; a reload, or an arrival from anywhere else, deals afresh.
# /#wall-off=<record key> keeps a work off the first page in this browser alone (localStorage museaal.walloff), and
# /#wall-on=<record key> lets it back; the app leaves it out of its own deals too (noFirst in tpl_app.html).
# (that link is read before the script that clears the baked page for a deep link)
OFF_JS=('(function(){var ask=/^#wall-(off|on)=([A-Z0-9:]{4,60})$/.exec(location.hash),off=[];if(!ask)return;'
 'try{off=[].concat(JSON.parse(localStorage.getItem("museaal.walloff")||"[]"))}catch(e){}'
 'off=off.filter(function(x){return x!==ask[2]});if(ask[1]==="off")off.push(ask[2]);'
 'try{localStorage.setItem("museaal.walloff",JSON.stringify(off.slice(-200)));localStorage.removeItem("museaal.wallnext");sessionStorage.removeItem("museaal.wallnow")}catch(e){}'
 'history.replaceState(null,"",location.pathname+location.search)})();')
WALL_JS=(SM.OPEN+'(function(){try{var wall=document.querySelector("#register .wall[data-seed]"),pool=document.getElementById("wall-pool");if(!wall||!pool)return;'
 'var off=[];try{off=[].concat(JSON.parse(localStorage.getItem("museaal.walloff")||"[]"))}catch(e){}'
 'var seed=null,nav=((performance.getEntriesByType&&performance.getEntriesByType("navigation")[0])||{}).type,ref=null;try{ref=new URL(document.referrer)}catch(e){}'
 'try{if(nav==="back_forward"||(nav!=="reload"&&ref&&ref.origin===location.origin&&ref.pathname!==location.pathname))seed=sessionStorage.getItem("museaal.deal")}catch(e){}'
 'if(!/^\\d{1,6}$/.test(seed||""))seed=String(Math.random()).slice(2,8);try{sessionStorage.setItem("museaal.deal",seed)}catch(e){}'
  # a returning visitor's own wall, kept by the app at the last visit (wallNext in tpl_app.html): drawn now, if the list is still
 # the one it was dealt for. Back from a page of the site: the wall that was there. Built as elements, pictures from https only.
 'var fresh=nav==="reload"||!(nav==="back_forward"||(ref&&ref.origin===location.origin&&ref.pathname!==location.pathname)),S=null;'
 'try{var LS=localStorage,raw=(!fresh&&sessionStorage.getItem("museaal.wallnow"))||LS.getItem("museaal.wallnext");S=raw&&JSON.parse(raw);'
 'if(!S||S.v!==1||!S.t||S.t.length!==72||S.s!==(LS.getItem("museaal.shortlist")||"[]")+"|"+(LS.getItem("museaal.artists")||"[]")||Date.now()-S.at>2592e6)S=null;'
 'if(S)sessionStorage.setItem("museaal.wallnow",raw);else sessionStorage.removeItem("museaal.wallnow")}catch(e){S=null}'
 'var lay=function(out){var w=document.getElementById("register").clientWidth||innerWidth,n=w>=1100?6:w>=720?4:w>=480?3:2,cols=[];wall.textContent="";'
 'for(var j=0;j<n;j++){var d=document.createElement("div");d.className="wcol";wall.appendChild(d);cols.push({e:d,h:0})}'
 'out.forEach(function(t){var c=cols.reduce(function(a,b){return b.h<a.h?b:a}),i=t.querySelector("img[data-src]");'
 'if(!c.h&&i){i.src=i.getAttribute("data-src");i.removeAttribute("data-src")}c.h+=(+t.getAttribute("data-r")||1)+.32;c.e.appendChild(t)});'
 'wall.setAttribute("data-cols",n);wall.setAttribute("data-dealt","");wall.setAttribute("data-seed",seed);wall.setAttribute("data-keys",out.map(function(t){return t.getAttribute("data-wt")}).join(","));pool.remove()};'
 'if(S){try{var el=function(n,o){var e=document.createElement(n);for(var a in o)e.setAttribute(a,o[a]);return e},mine=S.t.map(function(x){'
 'if(!/^https:\\/\\//.test(x.u)||!/^#artist=/.test(x.h))throw 0;var r=(+x.r||1).toFixed(3),'
 'a=el("a",{"class":"wt","data-wt":x.k,"data-r":r,href:x.h,title:x.t+" \u00b7 "+x.a}),'
 'i=el("img",{src:"data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7","data-src":x.u,alt:x.t+", "+x.a,referrerpolicy:"no-referrer-when-downgrade"}),'
 'p=el("span",{"class":"wt-cap"}),b=el("i",{}),q=el("span",{});i.style.cssText="aspect-ratio:1/"+r+";"+x.c;if(x.tb)i.setAttribute("data-tb",x.tb);'
 'b.textContent=x.t;if(x.n){var g=el("span",{"class":"src-tag"});g.textContent="\u00d7"+x.n;b.appendChild(g)}q.textContent=x.l;p.appendChild(b);p.appendChild(q);a.appendChild(i);a.appendChild(p);return a});'
 'seed=String(S.seed);lay(mine);wall.setAttribute("data-mine","1");window.__wall=S;return}catch(e){try{sessionStorage.removeItem("museaal.wallnow")}catch(e){}}}'
 'var fnv=function(s){var h=2166136261;for(var i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return h>>>0},'
 'k=function(t){return t.getAttribute("data-wt")},by=function(f){return function(a,b){return f(a)-f(b)}},'
 'ts=[].slice.call(wall.querySelectorAll(".wt")).concat([].slice.call(pool.content.querySelectorAll(".wt"))).filter(function(t){return off.indexOf(k(t))<0});'
 'var M=ts.filter(function(t){return t.hasAttribute("data-m")}).map(function(t){return[+t.getAttribute("data-m")+fnv(k(t)+seed)%36,fnv(k(t)),t]})'
 '.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]}).map(function(x){return x[2]});'
 'M=M.slice(0,36).concat(M.slice(36).sort(by(function(t){return fnv(k(t)+seed+"m")})));'
 'var ka={},kl=[],K=[];ts.forEach(function(t){var a=t.getAttribute("data-a");if(a!==null)(ka[a]||(kl.push(ka[a]=[]),ka[a])).push(t)});'
 'kl.forEach(function(l){l.sort(by(function(t){return fnv(k(t)+seed+"k")}))});kl.sort(by(function(l){return fnv(k(l[0])+seed)}));'
 'for(var r=0;r<6;r++)kl.forEach(function(l){if(l[r])K.push(l[r])});'
  # the first rows: works with a small picture (MuIS has only the full scan)
 'var lead=function(l,n){var a=l.filter(function(t){var i=t.querySelector("img[data-src]");return i&&i.getAttribute("data-src").indexOf("//www.muis.ee/")<0}).slice(0,n);return a.concat(l.filter(function(t){return a.indexOf(t)<0}))};'
 'M=lead(M,12);K=lead(K,6);'
 'var out=[],m=0,q=0;for(var i=0;i<72;i++){var t=i%3===2?(K[q]?K[q++]:M[m++]):(M[m]?M[m++]:K[q++]);if(!t)break;out.push(t)}'
 'if(out.length<72)return;'
 'lay(out)}catch(e){}})()</script>')
if _os.path.exists('site/landing.json'):
    _L=_json.load(open('site/landing.json',encoding='utf-8'))
    _et=lambda k: '<template id="et-'+k+'">'+_L[k+'_et']+'</template>' if _L.get(k+'_et') else ''
    body=body.replace('<section class="doors" id="doors" hidden></section>',_et('doors')+'<section class="doors" id="doors" data-lists="'+html.escape(_L.get('door_lists',''))+'">'+_L['doors']+'</section>',1)
    body=body.replace('<div class="bars" id="bars"></div>',_et('bars')+'<div class="bars" id="bars">'+_L.get('bars','')+'</div>',1)
    body=body.replace('<div class="eras" id="eras"></div>',_et('eras')+'<div class="eras baked" id="eras">'+_L.get('eras','')+'</div>'+ERAS_JS,1)
    body=body.replace('<div class="fs-works" id="fs-works"></div>','<div class="fs-works" id="fs-works" data-more="'+_L.get('fs_more','')+'">'+_L.get('fs_works','')+'</div>',1)
    body=body.replace('<p class="fs-lede" id="fs-lede"></p>',_L.get('fs_lede','<p class="fs-lede" id="fs-lede"></p>'),1)
    body=body.replace('<main id="register"></main>','<main id="register">'+_L['register']+'</main>\n'+SM.OPEN+OFF_JS+'if(location.hash&&!/^#(lang=\\w+|theme=\\w+)(&|$)/.test(location.hash)){document.getElementById("register").innerHTML="";document.getElementById("doors").hidden=true;document.getElementById("bars").innerHTML="";document.getElementById("eras").innerHTML="";document.getElementById("forsale").hidden=true}</script>'+WALL_JS,1)
open('site/index.html','w',encoding='utf-8').write(head+body+"\n"+a+"\n</body>\n</html>\n")
import os
print("MISSED:",miss if miss else "none")
print("site/index.html %.0f KB"%(os.path.getsize('site/index.html')/1024))