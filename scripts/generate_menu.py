#!/usr/bin/env python3
"""Regenerate menu.svg + README links from config.json. Edit config.json only."""
import json, os, re, urllib.request, html
ROOT=os.path.join(os.path.dirname(__file__),'..')
cfg=json.load(open(os.path.join(ROOT,'config.json')))
def count(repo,fallback):
    req=urllib.request.Request(f"https://api.github.com/repos/{cfg['owner']}/{repo}/commits?per_page=1",headers={"Accept":"application/vnd.github+json",**({"Authorization":f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get('GITHUB_TOKEN') else {})})
    try:
        with urllib.request.urlopen(req,timeout=20) as r:
            m=re.search(r'[?&]page=(\d+)>; rel="last"',r.headers.get('Link',''))
            return int(m.group(1)) if m else len(json.load(r))
    except Exception as e:
        print(repo,e,'fallback',fallback); return fallback
def esc(s): return html.escape(s,quote=True)
icon=''
p=os.path.join(ROOT,'assets','los-angeles.svg')
if os.path.exists(p):
    raw=open(p).read()
    raw=re.sub(r'fill="[^"]*"','fill="#6f4e37"',raw)
    raw=re.sub(r'fill:[^;"}]+','fill:#6f4e37',raw)
    # strip outer svg, keep inner with viewBox scaling via nested svg
    m=re.search(r'viewBox="([^"]+)"',raw); vb=m.group(1) if m else '0 0 100 100'
    inner=re.sub(r'^.*?<svg[^>]*>','',raw,flags=re.S); inner=re.sub(r'</svg>\s*$','',inner)
    icon=f'<circle cx="760" cy="78" r="58" fill="#fff8ec" stroke="rgba(138,90,51,.20)" stroke-width="13"/><svg x="725" y="43" width="70" height="70" viewBox="{vb}" fill="#6f4e37">{inner}</svg>'
rows=''; y=250
for pr in cfg['projects']:
    c=count(pr['repo'],pr['fallback_commits'])
    rows+=f'<text x="64" y="{y}" class="item">{esc(pr["repo"])}</text><line x1="{82+13*len(pr["repo"])}" y1="{y-6}" x2="700" y2="{y-6}" stroke="#b49b78" stroke-width="2" stroke-dasharray="1 7" stroke-linecap="round"/><text x="816" y="{y}" text-anchor="end" class="price">{c:.2f}</text><text x="86" y="{y+30}" class="desc">{esc(pr["description"])}</text>'
    y+=86
note=''.join(f'<text x="64" y="{y+138+i*28}" class="blend">{esc(line)}</text>' for i,line in enumerate(cfg['baristas_note']))
height=y+138+len(cfg['baristas_note'])*28+50
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}" role="img" aria-label="{esc(cfg['title'])}">
<style>.h1{{font-family:"Segoe Script","Bradley Hand",cursive;font-size:52px;font-weight:600;fill:#2d2118}}.sub{{font-family:Georgia,serif;font-size:19px;fill:#5b4636}}.h2{{font-family:Georgia,serif;font-size:21px;letter-spacing:3px;fill:#6f4e37}}.item{{font-family:Georgia,serif;font-size:22px;font-weight:700;fill:#2d2118}}.price{{font-family:ui-monospace,Menlo,monospace;font-size:20px;fill:#8a5a33}}.desc{{font-family:Georgia,serif;font-size:16.5px;fill:#6b5744}}.blend{{font-family:Georgia,serif;font-size:18px;fill:#2d2118}}.foot{{font-family:Georgia,serif;font-size:14.5px;fill:#8a715a}}</style>
<rect width="880" height="{height}" rx="14" fill="#fff8ec"/><g stroke="#f3e5cd">{''.join(f'<line x1="0" y1="{i}" x2="880" y2="{i}"/>' for i in range(36,height,36))}</g>
<text x="64" y="96" class="h1">{esc(cfg['title'])}</text><text x="64" y="132" class="sub">{esc(cfg['subtitle'])}</text>{icon}
<text x="64" y="202" class="h2">TODAY'S MENU</text>{rows}
<text x="64" y="{y+18}" class="h2">PANTRY</text><text x="64" y="{y+52}" class="blend">{esc(cfg['pantry'])}</text>
<text x="64" y="{y+104}" class="h2">BARISTA'S NOTE</text>{note}
<text x="64" y="{height-24}" class="foot">{esc(cfg['footer'])}</text></svg>'''
open(os.path.join(ROOT,'menu.svg'),'w').write(svg)
links=' ·\n  '.join(f'<a href="{esc(l["url"])}">{esc(l["label"])}</a>' for l in cfg['links'])
readme=f'''<p align="center">\n  <img src="menu.svg" alt="{esc(cfg['title'])}" width="880">\n</p>\n\n<p align="center">\n  order here:\n  {links}\n</p>\n\n<!-- Edit config.json to change projects/text/links. Daily Action regenerates menu.svg + README. -->\n'''
open(os.path.join(ROOT,'README.md'),'w').write(readme)
print('generated',height)
