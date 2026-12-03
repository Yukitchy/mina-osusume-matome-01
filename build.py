#!/usr/bin/env python3
"""おすすめまとめページ 5案ビルダー。packs/<名前>/pack.json だけ差し替えれば同じ5案が出る。
usage: python3 build.py [pack名]  → a/ b/ c/ d/ e/ と見比べボード index.html を出力"""
import json, sys, shutil, pathlib, html
R = pathlib.Path(__file__).parent
PK = sys.argv[1] if len(sys.argv) > 1 else 'akiba-tonkatsu-ramen'
P = json.loads((R/'packs'/PK/'pack.json').read_text())
for f in ['img', 'logo-eat-1line.png', 'favicon.png']:
    s, d = R/'packs'/PK/f, R/f
    if s.is_dir(): shutil.copytree(s, d, dirs_exist_ok=True)
    else: shutil.copy(s, d)
S = P['shops']; N = len(S); E = html.escape
CAT = P['cats']; CN = {k: sum(1 for s in S if s['cat'] == k) for k in CAT}
for i, s in enumerate(S, 1): s['n'] = i; s['nn'] = f'{i:02d}'; s['color'] = CAT[s['cat']]['color']
TITLE = f"{P['title']} in {P['area']}"
FONTS = 'https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Noto+Sans+JP:wght@500;700&family=Fraunces:ital,opsz,wght@0,9..144,400..800;1,9..144,400..600&display=swap'

PIN = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>'

def page(css, body, js='', lf=True, theme='#F1EFEA'):
    leaf = ('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">'
            '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>') if lf else ''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(TITLE)} | {P['site']}</title><meta name="description" content="{E(P['lede'])}">
<meta property="og:title" content="{E(TITLE)}"><meta property="og:description" content="{E(P['lede'])}">
<meta property="og:image" content="../{S[0]['photos'][0]}"><meta name="theme-color" content="{theme}">
<link rel="icon" href="../favicon.png"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS}" rel="stylesheet">{leaf}
<style>*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%}}body{{margin:0}}img{{display:block;max-width:100%}}a{{color:inherit}}
.leaflet-container{{font:inherit;background:#e8e6e1}}.tl-mono{{filter:grayscale(1) contrast(.9) brightness(1.06)}}.tl-soft{{filter:saturate(.35) brightness(1.04)}}.lp{{width:30px;height:30px;border-radius:50%;color:#fff;font:800 14px/30px Archivo,sans-serif;text-align:center;border:3px solid #fff;box-shadow:0 1px 4px #0005;margin:-3px}}.lp.on{{transform:scale(1.3);box-shadow:0 0 0 3px #D9342B}}
{css}</style></head><body>{body}
<script>const S={json.dumps(S, ensure_ascii=False)};
function tokyo(){{const f=new Intl.DateTimeFormat('en-US',{{timeZone:'Asia/Tokyo',hour12:false,weekday:'short',hour:'2-digit',minute:'2-digit'}});const o={{}};f.formatToParts(new Date()).forEach(x=>o[x.type]=x.value);return{{d:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(o.weekday),m:(+o.hour%24)*60+ +o.minute}}}}
const mn=t=>{{const[h,m]=t.split(':').map(Number);return h*60+m}};
function isOpen(s){{const n=tokyo(),p=(n.d+6)%7;return s.open.some(r=>{{const o=mn(r.o),c=mn(r.c);return(r.d.includes(n.d)&&n.m>=o&&n.m<c)||(c>1440&&r.d.includes(p)&&n.m<c-1440)}})}}
document.querySelectorAll('[data-open]').forEach(el=>{{const s=S.find(x=>x.id===el.dataset.open),o=isOpen(s);el.textContent=o?'Open now':'Closed now';el.classList.add(o?'is-open':'is-closed')}});
function mkmap(id,o={{}}){{const m=L.map(id,{{scrollWheelZoom:false,zoomControl:!o.nozoom,attributionControl:true}});
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{attribution:'© OpenStreetMap',maxZoom:19,className:'tl-'+(o.tile||'mono')}}).addTo(m);
const mk={{}};S.forEach(s=>{{mk[s.id]=L.marker([s.lat,s.lng],{{icon:L.divIcon({{className:'',html:'<div class="lp" style="background:'+s.color+'">'+s.n+'</div>',iconSize:[30,30],iconAnchor:[15,15]}})}}).addTo(m).on('click',()=>o.onpin?o.onpin(s):location.hash='s'+s.n)}});
m.fitBounds(S.map(s=>[s.lat,s.lng]),{{padding:o.pad||[28,28]}});return{{m,mk}}}}
{js}</script></body></html>'''

def gmaps(s, cls='', label='Open in Google Maps'):
    return f'<a class="{cls}" href="{E(s["maps"])}" target="_blank" rel="noopener">{PIN}<span>{label}</span></a>'

FOOT = lambda cls='': f'<footer class="{cls}"><img src="../logo-eat-1line.png" alt="EAT MAP" width="120" height="22"><p>Picked from {P["site"]} data. Hours checked on {P["checked"]}. {P["rating_note"]} Photos: Tabelog and Google Maps users.</p></footer>'

# ───────── A: MAP DNA（eatmap踏襲・紙色/黒罫/極太） ─────────
def A():
    cards = ''
    for k in CAT:
        ss = [s for s in S if s['cat'] == k]
        cards += f'<div class="bar" style="--c:{CAT[k]["color"]}"><h2>{CAT[k]["label"].upper()}</h2><span>{ss[0]["n"]}–{ss[-1]["n"]}</span></div>'
        for s in ss:
            ph = ''.join(f'<img src="../{p}" alt="" loading="lazy">' for p in s['photos'])
            cards += f'''<article class="card" id="s{s['n']}" style="--c:{s['color']}">
<div class="hd"><b class="no">{s['nn']}</b><div><span class="g">{E(s['genre'])}</span><h3>{E(s['name'])}</h3></div></div>
<div class="ph">{ph}</div><p class="jp" lang="ja">{E(s['jp'])}</p><p class="tx">{E(s['note'])}</p>
<dl class="facts"><div><dt>Hours</dt><dd>{E(s['hours'])}</dd></div><div><dt>Walk</dt><dd>{s['walk']} min</dd></div><div><dt>{P['rating_src']}</dt><dd>{s['rating']:.2f}</dd></div></dl>
<div class="act">{gmaps(s,'btn','Google Maps')}<span class="st" data-open="{s['id']}"></span></div></article>'''
    hero = ''.join(f'<img src="../{s["photos"][0]}" alt="">' for s in S[1::2][:3])
    body = f'''<main class="col"><div class="top"><img src="../logo-eat-1line.png" alt="EAT MAP" width="132" height="24"><span>PICKS</span></div>
<h1>{E(P['title']).replace('&amp;','<em>&amp;</em>')}<small>in {P['area']}</small></h1>
<div class="hero">{hero}<div class="vt" lang="ja">{P['area_jp']}</div></div>
<div class="hb">{''.join(f'<span style="color:{"#fff" if i==0 else "#7BD69A"}">{CN[k]} {CAT[k]["label"]}</span>' for i,k in enumerate(CAT))}</div>
<p class="lede">{E(P['lede'])}</p>
<div class="maphd"><h2>The map</h2><span>Tap a pin</span></div><div id="map"></div>
<div class="lg">{''.join(f'<span><i style="background:{CAT[k]["color"]}"></i>{CAT[k]["label"]}</span>' for k in CAT)}</div>
{cards}</main>{FOOT('col ft')}'''
    css = '''body{background:#F1EFEA;color:#121212;font:16px/1.5 Archivo,"Noto Sans JP",sans-serif}
.col{max-width:620px;margin:0 auto;padding:0 18px}
.top{display:flex;justify-content:space-between;align-items:end;padding:18px 0 10px;border-bottom:4px solid #121212;font:800 13px/1 Archivo;letter-spacing:.16em}.top img{mix-blend-mode:multiply;height:24px;width:auto}
h1{margin:16px 0 18px;font:900 clamp(46px,14vw,80px)/.9 Archivo;font-stretch:72%;text-transform:uppercase;letter-spacing:-.01em}h1 em{font-style:normal;color:#D9342B}h1 small{display:block;font:800 15px/1 Archivo;letter-spacing:.16em;color:#D9342B;margin-top:12px}
.hero{position:relative;display:grid;grid-template-columns:2fr 1fr;grid-template-rows:1fr 1fr;gap:4px;height:300px;margin:0 -18px}.hero img{width:100%;height:100%;object-fit:cover}.hero img:first-child{grid-row:span 2}
.vt{position:absolute;left:14px;top:0;background:#D9342B;color:#fff;font:700 30px/1.05 "Noto Sans JP";writing-mode:vertical-rl;padding:12px 9px;letter-spacing:.08em}
.hb{background:#121212;display:flex;justify-content:space-between;padding:14px 16px;margin:0 -18px;font:800 15px/1 Archivo;letter-spacing:.08em;text-transform:uppercase}
.lede{font-size:17px;font-weight:600;margin:20px 0 30px}
.maphd{display:flex;justify-content:space-between;align-items:baseline;border-bottom:4px solid #121212;padding-bottom:6px}.maphd h2{margin:0;font:900 30px/1 Archivo;font-stretch:72%;text-transform:uppercase}.maphd span{font:800 13px Archivo;letter-spacing:.12em;text-transform:uppercase;color:#5D5A54}
#map{height:340px;border:4px solid #121212;border-top:0}
.lg{display:flex;gap:18px;margin:10px 0 0;font-weight:700;font-size:14px}.lg i{display:inline-block;width:14px;height:14px;margin-right:6px;vertical-align:-2px}
.bar{display:flex;justify-content:space-between;align-items:baseline;margin:46px 0 0;border-bottom:4px solid var(--c);padding-bottom:6px}.bar h2{margin:0;font:900 40px/1 Archivo;font-stretch:72%;color:var(--c)}.bar span{font:800 15px Archivo}
.card{padding:22px 0 28px;border-bottom:2px solid #121212;scroll-margin-top:12px}
.hd{display:flex;gap:14px;align-items:center}.no{font:900 58px/.8 Archivo;font-stretch:62%;color:var(--c)}.g{font:800 12px Archivo;letter-spacing:.14em;text-transform:uppercase;color:#5D5A54}.hd h3{margin:2px 0 0;font:900 24px/1.05 Archivo;font-stretch:80%}
.ph{display:flex;gap:4px;overflow-x:auto;scroll-snap-type:x mandatory;margin:16px -18px 0;padding:0 18px;scrollbar-width:none}.ph img{flex:0 0 84%;aspect-ratio:4/3;object-fit:cover;scroll-snap-align:start;scroll-margin-left:18px}
.jp{margin:12px 0 4px;font:700 15px "Noto Sans JP";color:#5D5A54}.tx{margin:0 0 14px}
.facts{display:grid;grid-template-columns:1.6fr .7fr .8fr;margin:0;border-top:2px solid #121212;border-bottom:2px solid #121212}.facts div{padding:9px 8px 9px 0}.facts div+div{border-left:1px solid #12121233;padding-left:10px}.facts dt{font:800 11px Archivo;letter-spacing:.14em;text-transform:uppercase;color:#5D5A54}.facts dd{margin:2px 0 0;font-weight:800;font-size:14px;line-height:1.3}
.act{display:flex;gap:12px;align-items:center;margin-top:14px}.btn{flex:1;display:flex;gap:8px;justify-content:center;align-items:center;background:#121212;color:#fff;text-decoration:none;font:800 15px Archivo;letter-spacing:.06em;text-transform:uppercase;padding:15px}
.st{font:800 12px Archivo;letter-spacing:.08em;text-transform:uppercase;padding:7px 9px;background:#c9c5bc}.st.is-open{background:#1F8A4C;color:#fff}
.ft{padding:30px 18px 50px;font-size:13px;color:#5D5A54}.ft img{mix-blend-mode:multiply;width:120px;height:auto}'''
    return page(css, body, "mkmap('map',{tile:'mono'})")

# ───────── B: 雑誌編集型（白・セリフ・全幅写真・特集記事） ─────────
def B():
    def tc(n): return ' '.join(w.capitalize() if len(w) > 2 or w == 'go' else w.upper() for w in n.split())
    toc = ''.join(f'<li><a href="#s{s["n"]}"><b>{s["nn"]}</b><span>{E(tc(s["name"]))}</span><i>{E(s["genre"])}</i></a></li>' for s in S)
    arts = ''
    for s in S:
        first, *rest = s['note'].split('. ', 1)
        arts += f'''<article id="s{s['n']}"><img class="lead" src="../{s['photos'][0]}" alt="" loading="lazy">
<div class="w"><p class="kick" style="color:{s['color']}">No. {s['nn']} &nbsp;·&nbsp; {E(s['genre'])}</p><h2>{E(tc(s['name']))}</h2>
<p class="deck">{E(first.rstrip('.'))}.</p>{f'<p class="body">{E(rest[0])}</p>' if rest else ''}
<div class="pair"><img src="../{s['photos'][1]}" alt="" loading="lazy"><img src="../{s['photos'][2]}" alt="" loading="lazy"></div>
<dl><dt>Hours</dt><dd>{E(s['hours'])}</dd><dt>Walk</dt><dd>{s['walk']} min from {P['station']}</dd><dt>{P['rating_src']}</dt><dd>{s['rating']:.2f}</dd><dt>Show this</dt><dd lang="ja" class="jp">{E(s['jp'])}</dd></dl>
{gmaps(s,'go','Google Maps')}</div></article>'''
    body = f'''<header class="mast"><img src="../logo-eat-1line.png" alt="EAT MAP" width="110" height="20"><span>Picks · {P['area']}</span></header>
<section class="cover"><p class="kick">A short guide · {N} places</p><h1>{E(P['title'])}<br><em>in {P['area']}</em></h1>
<img src="../{S[1]['photos'][0]}" alt=""><p class="stand">{E(P['lede'])}</p></section>
<nav class="w toc"><h3>In this guide</h3><ol>{toc}</ol></nav>{arts}
<section class="w route"><p class="kick">The route</p><h2>All {N} on one map</h2><div id="map"></div></section>{FOOT('w ft')}'''
    css = '''body{background:#FBFAF7;color:#1a1a1a;font:17px/1.65 Fraunces,Georgia,serif;font-optical-sizing:auto}
.w{max-width:600px;margin:0 auto;padding:0 22px}
.mast{display:flex;justify-content:space-between;align-items:center;padding:16px 22px;border-bottom:1px solid #1a1a1a;font:600 12px Archivo;letter-spacing:.18em;text-transform:uppercase}.mast img{mix-blend-mode:multiply;height:20px;width:auto}
.kick{font:700 12px/1.3 Archivo,sans-serif;letter-spacing:.18em;text-transform:uppercase;margin:0 0 10px}
.cover{max-width:600px;margin:0 auto;padding:40px 22px 10px}.cover h1{font:500 clamp(44px,12.5vw,72px)/.98 Fraunces;letter-spacing:-.025em;margin:0 0 26px}.cover h1 em{font-weight:400;color:#B4442D}
.cover img{width:calc(100% + 44px);max-width:none;margin:0 -22px;aspect-ratio:4/5;object-fit:cover}.stand{font-size:21px;line-height:1.45;font-style:italic;margin:22px 0 0}
.toc{margin-top:44px}.toc h3{font:700 12px Archivo;letter-spacing:.18em;text-transform:uppercase;border-bottom:1px solid;padding-bottom:10px;margin:0}.toc ol{list-style:none;margin:0;padding:0}
.toc a{display:grid;grid-template-columns:36px 1fr;text-decoration:none;padding:12px 0;border-bottom:1px solid #1a1a1a22}.toc b{font:500 15px Archivo;color:#B4442D;grid-row:span 2}.toc span{font-size:20px;line-height:1.2}.toc i{font:400 14px Archivo;color:#666;font-style:normal}
article{margin-top:72px;scroll-margin-top:0}.lead{width:100%;aspect-ratio:3/2;object-fit:cover}
article .w{padding-top:22px}article h2{font:500 38px/1.02 Fraunces;letter-spacing:-.02em;margin:0 0 14px}
.deck{font-size:22px;line-height:1.4;font-style:italic;margin:0 0 16px}.body{margin:0 0 22px}.body::first-letter{float:left;font-size:58px;line-height:.85;padding:6px 8px 0 0;font-weight:600;color:#B4442D}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 22px}.pair img{width:100%;aspect-ratio:1;object-fit:cover}
dl{display:grid;grid-template-columns:88px 1fr;margin:0 0 20px;border-top:1px solid #1a1a1a}dt,dd{padding:10px 0;border-bottom:1px solid #1a1a1a22;margin:0}dt{font:700 11px/1.9 Archivo;letter-spacing:.16em;text-transform:uppercase;color:#666}dd{font:500 15px/1.5 Archivo}.jp{font-family:"Noto Sans JP";font-weight:700}
.go{display:inline-flex;gap:8px;align-items:center;font:700 14px Archivo;letter-spacing:.1em;text-transform:uppercase;text-decoration:none;border-bottom:2px solid #B4442D;padding:6px 0;color:#B4442D}
.route{margin-top:80px}.route h2{font:500 36px/1 Fraunces;margin:0 0 16px}#map{height:380px}
.ft{padding:40px 22px 60px;font:400 13px/1.6 Archivo;color:#666}.ft img{mix-blend-mode:multiply;width:110px;height:auto}'''
    return page(css, body, "mkmap('map',{tile:'mono'})", theme='#FBFAF7')

# ───────── C: カード比較グリッド型（絞り込み・並べ替え・下からシート） ─────────
def C():
    chips = f'<button class="on" data-f="all">All <small>{N}</small></button>' + ''.join(f'<button data-f="{k}"><i style="background:{CAT[k]["color"]}"></i>{CAT[k]["label"]} <small>{CN[k]}</small></button>' for k in CAT) + '<button data-f="open">Open now</button>'
    grid = ''.join(f'''<button class="cd" data-i="{s['n']-1}" data-k="{s['cat']}" data-w="{s['walk']}" data-r="{s['rating']}" data-id="{s['id']}">
<span class="im"><img src="../{s['photos'][0]}" alt="" loading="lazy"><b style="background:{s['color']}">{s['n']}</b><em data-open="{s['id']}"></em></span>
<span class="nm">{E(s['short'])}</span><span class="gn">{E(s['genre'])}</span><span class="mt"><span>★ {s['rating']:.2f}</span><span>{s['walk']} min</span></span></button>''' for s in S)
    body = f'''<header><div class="tb"><img src="../logo-eat-1line.png" alt="EAT MAP" width="96" height="18"><span>{P['area']}</span></div>
<h1>{E(P['title'])}</h1><p>{E(P['lede'])}</p></header>
<div class="bar"><div class="chips">{chips}</div><div class="sort"><span>Sort</span><button class="on" data-s="w">Nearest</button><button data-s="r">Top rated</button></div></div>
<main><div class="grid" id="g">{grid}</div><p class="note">★ = {P['rating_src']} score. {P['rating_note']}</p>
<details class="mapbox"><summary>Show all on a map</summary><div id="map"></div></details></main>{FOOT('ft')}
<div class="sh" id="sh" hidden><div class="bg" data-x></div><div class="pn" role="dialog" aria-modal="true"><button class="x" data-x aria-label="Close">×</button><div id="pc"></div></div></div>'''
    css = '''body{background:#F4F3F0;color:#121212;font:15px/1.45 Archivo,"Noto Sans JP",sans-serif}
header{padding:16px 16px 6px;max-width:720px;margin:0 auto}.tb{display:flex;justify-content:space-between;align-items:center;font:700 12px Archivo;letter-spacing:.14em;text-transform:uppercase;color:#666}.tb img{mix-blend-mode:multiply;height:18px;width:auto}
h1{font:800 34px/1.05 Archivo;font-stretch:88%;margin:18px 0 6px;letter-spacing:-.01em}header p{margin:0;color:#555}
.bar{position:sticky;top:0;z-index:5;background:#F4F3F0ee;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);padding:12px 16px;border-bottom:1px solid #0001}
.chips,.sort{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;max-width:720px;margin:0 auto}.sort{margin-top:8px;align-items:center;font-size:13px;color:#666}.sort span{margin-right:4px}
.bar button{flex:none;border:1px solid #12121233;background:#fff;color:#121212;font:600 14px Archivo;padding:8px 13px;border-radius:999px;cursor:pointer;display:flex;gap:6px;align-items:center}.bar button small{color:#888;font-weight:600}.bar button i{width:9px;height:9px;border-radius:50%}
.bar button.on{background:#121212;color:#fff;border-color:#121212}.bar button.on small{color:#aaa}.sort button{padding:5px 11px;font-size:13px}
main{max-width:720px;margin:0 auto;padding:14px 16px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px 10px}
.cd{all:unset;cursor:pointer;display:flex;flex-direction:column;min-width:0}.cd[hidden]{display:none}.im{position:relative;display:block;border-radius:10px;overflow:hidden;aspect-ratio:1}.im img{width:100%;height:100%;object-fit:cover}
.im b{position:absolute;left:8px;top:8px;width:26px;height:26px;border-radius:50%;color:#fff;font:800 13px/26px Archivo;text-align:center;border:2px solid #fff}
.im em{position:absolute;right:8px;bottom:8px;font:700 11px Archivo;font-style:normal;padding:4px 7px;border-radius:6px;background:#fffd}.im em.is-open{background:#1F8A4C;color:#fff}
.nm{font:700 16px/1.2 Archivo;margin-top:8px}.gn{color:#666;font-size:13px}.mt{display:flex;gap:10px;font-size:13px;font-weight:700;margin-top:3px}
.note{font-size:12px;color:#777;margin:18px 0}.mapbox summary{font:700 15px Archivo;padding:14px;background:#fff;border-radius:10px;cursor:pointer}#map{height:340px;border-radius:10px;margin-top:8px}
.ft{max-width:720px;margin:0 auto;padding:20px 16px 50px;font-size:12px;color:#777}.ft img{mix-blend-mode:multiply;width:96px;height:auto}
.sh{position:fixed;inset:0;z-index:2000}.bg{position:absolute;inset:0;background:#0007}.pn{position:absolute;left:0;right:0;bottom:0;max-height:88vh;overflow:auto;background:#fff;border-radius:18px 18px 0 0;padding:20px 18px 30px;max-width:720px;margin:0 auto;animation:up .25s ease-out}@keyframes up{from{transform:translateY(40px);opacity:0}}
.x{position:absolute;right:12px;top:10px;border:0;background:#eee;width:34px;height:34px;border-radius:50%;font-size:20px;cursor:pointer}
.pk{display:flex;gap:6px;overflow-x:auto;scroll-snap-type:x mandatory;margin:14px -18px;padding:0 18px;scrollbar-width:none}.pk img{flex:0 0 80%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;scroll-snap-align:center}
.pn h2{font:800 24px/1.1 Archivo;margin:0 40px 2px 0}.pn .g{color:#666}.pn .jp{font:700 15px "Noto Sans JP";margin:0 0 10px}.pn ul{list-style:none;padding:0;margin:12px 0 16px;display:grid;gap:6px;font-size:14px}.pn li b{display:inline-block;width:70px;color:#666;font-weight:600}
.gm{position:sticky;bottom:0;display:flex;gap:8px;justify-content:center;align-items:center;background:#121212;color:#fff;text-decoration:none;font:700 16px Archivo;padding:15px;border-radius:12px;box-shadow:0 -10px 0 #fff}'''
    js = '''let F='all',SO='w',mp=null;const g=document.getElementById('g'),sh=document.getElementById('sh');
function apply(){const cs=[...g.children];cs.sort((a,b)=>SO==='w'?a.dataset.w-b.dataset.w:b.dataset.r-a.dataset.r).forEach(c=>{g.appendChild(c);c.hidden=!(F==='all'||(F==='open'?isOpen(S[c.dataset.i]):c.dataset.k===F))})}
document.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{F=b.dataset.f;document.querySelectorAll('[data-f]').forEach(x=>x.classList.toggle('on',x===b));apply()});
document.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{SO=b.dataset.s;document.querySelectorAll('[data-s]').forEach(x=>x.classList.toggle('on',x===b));apply()});
function openS(s){document.getElementById('pc').innerHTML=`<span class="g">${s.nn} · ${s.genre}</span><h2>${s.name}</h2><p class="jp" lang="ja">${s.jp}</p><div class="pk">${s.photos.map(p=>`<img src="../${p}" alt="">`).join('')}</div><p>${s.note}</p><ul><li><b>Hours</b>${s.hours}</li><li><b>Walk</b>${s.walk} min</li><li><b>Tabelog</b>${s.rating.toFixed(2)}</li></ul><a class="gm" href="${s.maps}" target="_blank" rel="noopener">Open in Google Maps</a>`;sh.hidden=false}
g.onclick=e=>{const c=e.target.closest('.cd');if(c)openS(S[c.dataset.i])};sh.onclick=e=>{if(e.target.closest('[data-x]'))sh.hidden=true};
document.querySelector('.mapbox').addEventListener('toggle',e=>{if(e.target.open&&!mp)mp=mkmap('map',{onpin:openS,tile:'soft'})});apply();'''
    return page(css, body, js, theme='#F4F3F0')

# ───────── D: 地図主役型（全画面マップ＋下のカードを横スワイプ） ─────────
def D():
    cards = ''.join(f'''<article class="cd" id="s{s['n']}" data-i="{s['n']-1}"><img src="../{s['photos'][0]}" alt="" loading="lazy">
<div class="in"><span class="g"><b style="background:{s['color']}">{s['n']}</b>{E(s['genre'])}</span><h3>{E(s['name'])}</h3>
<p class="mt">{s['walk']} min walk · {P['rating_src']} {s['rating']:.2f} · <span data-open="{s['id']}"></span></p>{gmaps(s,'gm','Directions')}</div></article>''' for s in S)
    lst = ''.join(f'''<li style="--c:{s['color']}"><b>{s['n']}</b><div><h4>{E(s['name'])}</h4><p class="jp" lang="ja">{E(s['jp'])}</p><p>{E(s['note'])}</p>
<div class="ph">{''.join(f'<img src="../{p}" alt="" loading="lazy">' for p in s['photos'])}</div><p class="hr">{E(s['hours'])}</p>{gmaps(s,'gm2','Google Maps')}</div></li>''' for s in S)
    body = f'''<div class="stage"><div id="map"></div>
<header class="pill"><img src="../logo-eat-1line.png" alt="EAT MAP" width="92" height="17"><div><h1>{E(P['title'])}</h1><span>{P['area']} · {N} places</span></div></header>
<div class="lg">{''.join(f'<span><i style="background:{CAT[k]["color"]}"></i>{CAT[k]["label"]}</span>' for k in CAT)}</div>
<div class="rail" id="rail">{cards}</div><a class="more" href="#list">See all {N} as a list ↓</a></div>
<section id="list"><h2>All {N} places</h2><p class="ld">{E(P['lede'])}</p><ol>{lst}</ol></section>{FOOT('ft')}'''
    css = '''body{background:#121212;color:#121212;font:15px/1.45 Archivo,"Noto Sans JP",sans-serif}
.stage{position:relative;height:100svh;min-height:560px}#map{position:absolute;inset:0}
.pill{position:absolute;z-index:1000;top:max(12px,env(safe-area-inset-top));left:12px;right:12px;background:#fff;border-radius:14px;padding:10px 14px;display:flex;gap:12px;align-items:center;box-shadow:0 4px 18px #0003}
.pill img{width:72px;height:auto;flex:none}.pill h1{font:800 18px/1.1 Archivo;font-stretch:90%;margin:0}.pill span{font-size:12px;color:#666;font-weight:600}
.lg{position:absolute;z-index:1000;top:calc(max(12px,env(safe-area-inset-top)) + 68px);left:12px;display:flex;gap:6px}.lg span{background:#fff;border-radius:999px;padding:5px 10px;font:700 12px Archivo;box-shadow:0 2px 8px #0002}.lg i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
.rail{position:absolute;z-index:1000;left:0;right:0;bottom:44px;display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:0 7.5vw;scrollbar-width:none}
.cd{flex:0 0 85vw;max-width:420px;scroll-snap-align:center;background:#fff;border-radius:16px;overflow:hidden;display:grid;grid-template-columns:38% 1fr;box-shadow:0 6px 24px #0004;min-height:150px}
.cd img{width:100%;height:100%;object-fit:cover}.in{padding:12px 12px 12px 14px;display:flex;flex-direction:column;min-width:0}
.g{display:flex;gap:6px;align-items:center;font:700 12px Archivo;color:#666}.g b{width:20px;height:20px;border-radius:50%;color:#fff;font:800 11px/20px Archivo;text-align:center}
.cd h3{font:800 16px/1.15 Archivo;font-stretch:90%;margin:5px 0 4px}.mt{font-size:12px;color:#444;margin:0 0 auto}.mt .is-open{color:#1F8A4C;font-weight:700}.mt .is-closed{color:#B4442D;font-weight:700}
.gm{display:flex;gap:5px;align-items:center;justify-content:center;background:#121212;color:#fff;text-decoration:none;font:700 13px Archivo;padding:9px;border-radius:9px;margin-top:8px}
.more{position:absolute;z-index:1000;bottom:12px;left:50%;transform:translateX(-50%);color:#fff;background:#121212cc;border-radius:999px;padding:6px 14px;font:700 12px Archivo;text-decoration:none;white-space:nowrap}
#list{background:#fff;padding:30px 16px 10px;max-width:none}#list h2{font:800 30px Archivo;font-stretch:85%;margin:0 0 6px}.ld{color:#555;margin:0 0 10px}
#list ol{list-style:none;padding:0;margin:0}#list li{display:grid;grid-template-columns:34px 1fr;gap:10px;padding:20px 0;border-top:1px solid #0002;scroll-margin-top:10px}#list li>b{width:30px;height:30px;border-radius:50%;background:var(--c);color:#fff;font:800 14px/30px Archivo;text-align:center}
#list h4{font:800 19px/1.15 Archivo;margin:3px 0 2px}#list p{margin:0 0 8px}.jp{font-weight:700;color:#555}.ph{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;margin:0 -16px 8px 0}.ph img{flex:0 0 70%;aspect-ratio:4/3;object-fit:cover;border-radius:8px}.hr{font-size:13px;font-weight:700}
.gm2{display:inline-flex;gap:5px;align-items:center;font:700 14px Archivo;color:#121212}
.ft{background:#fff;padding:20px 16px 50px;font-size:12px;color:#777}.ft img{width:96px;height:auto}'''
    js = '''const rail=document.getElementById('rail'),cds=[...rail.children];let cur=-1;
const {m,mk}=mkmap('map',{tile:'soft',nozoom:true,pad:[60,60],onpin:s=>cds[s.n-1].scrollIntoView({behavior:'smooth',inline:'center',block:'nearest'})});
m.fitBounds(S.map(s=>[s.lat,s.lng]),{paddingTopLeft:[30,130],paddingBottomRight:[30,230]});
function sel(i){if(i===cur)return;cur=i;S.forEach((s,j)=>mk[s.id].getElement().firstChild.classList.toggle('on',j===i));m.panTo([S[i].lat,S[i].lng])}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)sel(+e.target.dataset.i)}),{root:rail,threshold:.6});cds.forEach(c=>io.observe(c));'''
    return page(css, body, js, theme='#ffffff')

# ───────── E: ストーリー縦スクロール型（1軒=1画面・写真全面） ─────────
def E5():
    secs = ''
    for s in S:
        ph = ''.join(f'<img src="../{p}" alt="" loading="lazy"{" class=on" if j==0 else ""}>' for j, p in enumerate(s['photos']))
        bars = ''.join(f'<i{" class=on" if j==0 else ""}></i>' for j in range(len(s['photos'])))
        secs += f'''<section class="st" id="s{s['n']}"><div class="ph">{ph}</div><div class="pb">{bars}</div>
<div class="tx"><p class="k"><b style="background:{s['color']}">{CAT[s['cat']]['label']}</b><span>{s['nn']} / {N:02d}</span></p>
<h2>{E(s['name'])}</h2><p class="jp" lang="ja">{E(s['jp'])}</p><p class="nt">{E(s['note'].split('. ')[0])}.</p>
<ul><li>{s['walk']} min walk</li><li>{P['rating_src']} {s['rating']:.2f}</li><li data-open="{s['id']}"></li></ul><p class="hr">{E(s['hours'])}</p>
{gmaps(s,'go')}</div></section>'''
    mos = ''.join(f'<img src="../{s["photos"][0]}" alt="">' for s in S[:6])
    body = f'''<main id="m"><section class="st cv"><div class="mos">{mos}</div><div class="tx"><img class="lg" src="../logo-eat-1line.png" alt="EAT MAP" width="120" height="22">
<h1>{E(P['title'])}</h1><p class="ar">{P['area']} · {N} places</p><p class="nt">{E(P['lede'])}</p><p class="sw">Swipe up ↑ &nbsp; Tap a photo for the next one</p></div></section>
{secs}<section class="st end"><div class="tx"><h2>All {N} on the map</h2><div id="map"></div><ol>{''.join(f'<li><a href="#s{s["n"]}"><b style="background:{s["color"]}">{s["n"]}</b>{E(s["short"])}<span>{s["walk"]} min</span></a></li>' for s in S)}</ol>{FOOT('ft')}</div></section></main>'''
    css = '''html,body{height:100%}body{background:#0c0c0c;color:#fff;font:15px/1.45 Archivo,"Noto Sans JP",sans-serif}
main{height:100svh;overflow-y:auto;scroll-snap-type:y mandatory}.st{position:relative;height:100svh;scroll-snap-align:start;scroll-snap-stop:always;overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end}
.ph{position:absolute;inset:0}.ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .35s}.ph img.on{opacity:1}
.st:not(.end)::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,#0006 0,#0000 22%,#0000 38%,#000d 72%,#000 100%);pointer-events:none}
.pb{position:absolute;z-index:2;top:max(12px,env(safe-area-inset-top));left:12px;right:12px;display:flex;gap:4px}.pb i{flex:1;height:3px;border-radius:2px;background:#fff5}.pb i.on{background:#fff}
.tx{position:relative;z-index:2;padding:0 20px max(26px,env(safe-area-inset-bottom));max-width:560px;width:100%;margin:0 auto;pointer-events:none}.tx a,.tx ol{pointer-events:auto}
.k{display:flex;justify-content:space-between;align-items:center;margin:0 0 10px;font:700 13px Archivo;letter-spacing:.12em}.k b{padding:5px 9px;text-transform:uppercase;border:1px solid #fff6}
h1{font:900 clamp(50px,15vw,84px)/.9 Archivo;font-stretch:68%;text-transform:uppercase;margin:16px 0 10px}
.st h2{font:900 clamp(36px,10.5vw,56px)/.92 Archivo;font-stretch:66%;text-transform:uppercase;margin:0 0 6px}.jp{font-weight:700;color:#fffc;margin:0 0 10px}.nt{font-size:17px;line-height:1.4;margin:0 0 14px}
ul{list-style:none;padding:0;margin:0 0 6px;display:flex;flex-wrap:wrap;gap:6px}ul li{font:700 13px Archivo;padding:6px 10px;background:#ffffff1f;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);border-radius:999px}ul li.is-open{background:#1F8A4C}
.hr{font-size:13px;color:#fffb;margin:0 0 16px}.go{display:flex;gap:8px;justify-content:center;align-items:center;background:#fff;color:#121212;text-decoration:none;font:800 16px Archivo;padding:15px;border-radius:12px}
.cv .mos{position:absolute;inset:0;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr}.cv .mos img{width:100%;height:100%;object-fit:cover}.cv .lg{width:120px;height:auto;background:#fff;padding:6px 8px;border-radius:6px}
.ar{font:800 14px Archivo;letter-spacing:.14em;text-transform:uppercase;color:#7BD69A;margin:0 0 10px}.sw{font:700 12px Archivo;letter-spacing:.1em;text-transform:uppercase;color:#fff9;margin:0}
.end{justify-content:flex-start;background:#F1EFEA;color:#121212;overflow-y:auto}.end .tx{padding-top:max(26px,env(safe-area-inset-top));pointer-events:auto}.end h2{font-size:44px}#map{height:42svh;border-radius:12px;margin:12px 0}
.end ol{list-style:none;padding:0;margin:0}.end li a{display:flex;gap:10px;align-items:center;padding:9px 0;border-bottom:1px solid #0002;text-decoration:none;font:700 16px Archivo}.end li b{width:24px;height:24px;border-radius:50%;color:#fff;font:800 12px/24px Archivo;text-align:center}.end li span{margin-left:auto;color:#666;font-size:13px}
.ft{font-size:12px;color:#666;padding:16px 0}.ft img{width:96px;height:auto;mix-blend-mode:multiply}'''
    js = '''document.querySelectorAll('.st .ph').forEach(ph=>{const st=ph.parentNode,is=[...ph.children],bs=[...st.querySelectorAll('.pb i')];let i=0;
st.addEventListener('click',e=>{if(e.target.closest('a'))return;const back=e.clientX<innerWidth/3;i=(i+(back?is.length-1:1))%is.length;is.forEach((x,j)=>x.classList.toggle('on',j===i));bs.forEach((x,j)=>x.classList.toggle('on',j<=i))})});
mkmap('map',{tile:'mono'});'''
    return page(css, body, js, theme='#0c0c0c')

PLANS = [
 ('a', A, 'EAT MAP踏襲型', '紙色・黒の太罫・極太コンデンス。いまのeatmap本体と同じ顔で、写真は横スワイプ。', 'mapサイトから来た人が迷わない'),
 ('b', B, '雑誌編集型', '白地にセリフ体。1軒ごとに全幅写真から始まる特集記事。目次→記事→最後に地図。', '読み物として渡したい時'),
 ('c', C, 'カード比較グリッド型', '2列の写真カード。ジャンル・営業中で絞り込み、近い順/評価順で並べ替え。タップで下から詳細。', '件数が多いまとめ（10軒以上）'),
 ('d', D, '地図主役型', '全画面の地図＋下のカードを横スワイプ。カードを送るとピンが動く。リストは下にスクロール。', '歩きながら現地で使う'),
 ('e', E5, 'ストーリー縦スクロール型', '1軒＝1画面の写真全面。上下スワイプで次の店、写真タップで次の写真。最後に地図と一覧。', 'ツアー前のワクワク用'),
]
for d, fn, *_ in PLANS:
    (R/d).mkdir(exist_ok=True); (R/d/'index.html').write_text(fn())

# ───────── 見比べボード ─────────
cards = ''.join(f'''<article><div class="h"><b>{i}</b><div><h2>{n}</h2><p>{E(desc)}</p><p class="u">向いている場面: {E(use)}</p></div></div>
<a class="sh" href="{d}/" target="_blank" rel="noopener"><img src="shots/{d}.jpg" alt="案{i} {n} のスマホ表示" loading="lazy"></a>
<a class="op" href="{d}/" target="_blank" rel="noopener">案{i}を実物で開く →</a></article>''' for i, (d, fn, n, desc, use) in enumerate(PLANS, 1))
(R/'index.html').write_text(f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>おすすめまとめページ 5案 | 見比べボード</title><link rel="icon" href="favicon.png"><link href="{FONTS}" rel="stylesheet">
<meta property="og:title" content="おすすめまとめページ 5案 見比べボード"><meta property="og:image" content="shots/a.jpg">
<style>*{{box-sizing:border-box}}body{{margin:0;background:#F1EFEA;color:#121212;font:15px/1.6 Archivo,"Noto Sans JP",sans-serif}}
header{{max-width:1500px;margin:0 auto;padding:28px 20px 8px;border-bottom:4px solid #121212}}header img{{mix-blend-mode:multiply;width:130px;height:auto}}
h1{{font:900 clamp(28px,5vw,44px)/1.15 "Noto Sans JP";margin:12px 0 8px}}header p{{margin:0 0 14px;max-width:760px}}
.row{{max-width:1500px;margin:0 auto;padding:24px 20px 60px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:30px 22px}}
.h{{display:flex;gap:12px;min-height:150px}}.h b{{font:900 54px/.85 Archivo;font-stretch:62%;color:#D9342B}}h2{{font:900 18px/1.3 "Noto Sans JP";margin:0 0 4px}}.h p{{margin:0;font-size:14px}}.u{{color:#5D5A54}}
.sh{{display:block;border:4px solid #121212;border-radius:22px;overflow:hidden;background:#fff;aspect-ratio:390/664}}.sh img{{width:100%;height:100%;object-fit:cover;object-position:top}}
.op{{display:block;text-align:center;margin-top:10px;background:#121212;color:#fff;text-decoration:none;font-weight:700;padding:12px}}
footer{{max-width:1500px;margin:0 auto;padding:0 20px 50px;font-size:13px;color:#5D5A54}}</style></head><body>
<header><img src="logo-eat-1line.png" alt="EAT MAP"><h1>おすすめまとめページ 5案</h1>
<p>mapサイトのデータからテーマ別に抜き出して渡すページの型です。中身はどれも同じ（秋葉原のとんかつ3軒＋ラーメン4軒）で、骨格だけが違います。スマホで開いて番号で選んでください。</p></header>
<main class="row">{cards}</main><footer>共通: EAT MAPロゴ／番号つきピン（とんかつ=黒・ラーメン=緑）／Googleマップボタン／営業中表示（東京時間）／食べログ点。データは packs/{PK}/pack.json の1ファイルで、差し替えると5案とも作り直せます。</footer></body></html>''')
print('built', [p[0] for p in PLANS])
