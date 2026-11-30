#!/usr/bin/env python3
"""Refresh public profile data and local SVG assets, without dependencies."""
import argparse
import html
import json
import os
from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OWNER = 'hemanth-reddy18'
ASSETS = ROOT / 'profile-assets'
START, END = '<!-- PROJECTS:START -->', '<!-- PROJECTS:END -->'

def api(path):
    headers = {'Accept':'application/vnd.github+json','User-Agent':'hemanth-profile-refresh','X-GitHub-Api-Version':'2022-11-28'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request('https://api.github.com'+path, headers=headers), timeout=30) as response:
        return json.load(response)

def repositories():
    all_repos = []
    page = 1
    while True:
        batch = api(f'/users/{OWNER}/repos?type=owner&sort=pushed&direction=desc&per_page=100&page={page}')
        all_repos.extend(batch)
        if len(batch) < 100: break
        page += 1
    return sorted((r for r in all_repos if not r.get('private') and not r.get('fork') and not r.get('archived') and not r.get('disabled') and r['name'].lower()!=OWNER.lower()), key=lambda r: r.get('pushed_at') or '', reverse=True)

def clean(value):
    return html.escape(' '.join(str(value or '').split()), quote=True).replace('|','&#124;').replace('`','&#96;').replace('*','&#42;').replace('[','&#91;').replace(']','&#93;')

def project_table(repos):
    if repos is None:
        return 'Project catalogue will populate after the first successful sync. [Browse repositories](https://github.com/'+OWNER+'?tab=repositories).'
    if not repos:
        return 'No eligible public projects yet. New public repositories will appear automatically.'
    rows = ['| Project | Description | Language | Stars | Updated (UTC) |','|:--|:--|:--|--:|:--|']
    for r in repos:
        link = f'https://github.com/{OWNER}/{quote(r["name"],safe="")}'
        project = f'**[{clean(r["name"])}]({link})**'
        if r.get('homepage'):
            project += f' · [site]({clean(r["homepage"])})'
        rows.append(f'| {project} | {clean(r.get("description")) or "—"} | {clean(r.get("language")) or "—"} | {r.get("stargazers_count", 0)} | {(r.get("pushed_at") or "—")[:10]} |')
    return '\n'.join(rows)

def stack_table(repos):
    if repos is None:
        return 'Stack will populate after the first successful sync.'
    counts = {}
    for repo in repos:
        language = repo.get('language')
        if language:
            counts[language] = counts.get(language, 0) + 1
    if not counts:
        return 'No primary languages are reported by the current public projects.'
    return ' · '.join(f'`{clean(name)}`' for name, _ in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:8])

PALETTE = {
    'dark': dict(bg='#05070B',card='#0D1117',ink='#F5F7FA',muted='#A9B3C1',line='#333B46',accent='#7DB7FF',glow='#19314A',gold='#C8A96A'),
    'light': dict(bg='#f3f6fa',card='#ffffff',ink='#172230',muted='#596777',line='#d7e0e9',accent='#315f9b',glow='#c4dcf7',gold='#9A7840')}

def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Arial,sans-serif">{body}</svg>\n'

def header(theme, now):
    p=PALETTE[theme]; e=html.escape
    time = now.strftime('%H:%M:%S') if now else '--:--:--'
    date = now.strftime('%A, %d %B %Y') if now else 'Awaiting first sync'
    synced = now.strftime('%H:%M') if now else '--:--'
    return svg(900,224,f'''<defs>
<radialGradient id="ambient"><stop stop-color="{p['glow']}" stop-opacity=".82"/><stop offset="1" stop-color="{p['bg']}" stop-opacity="0"/></radialGradient>
<linearGradient id="foil" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{p['gold']}" stop-opacity=".8"/><stop offset=".48" stop-color="{p['accent']}" stop-opacity=".38"/><stop offset="1" stop-color="{p['gold']}" stop-opacity=".2"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#FFFFFF" stop-opacity=".075"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity=".025"/><stop offset="1" stop-color="{p['accent']}" stop-opacity=".045"/></linearGradient>
</defs>
<style>.ambient{{animation:glow 22s ease-in-out infinite}}@keyframes glow{{0%,100%{{opacity:.45}}50%{{opacity:.72}}}}@media(prefers-reduced-motion:reduce){{.ambient{{animation:none}}}}</style>
<rect x="1" y="1" width="898" height="222" rx="27" fill="{p['bg']}" stroke="#FFFFFF" stroke-opacity=".13"/>
<ellipse class="ambient" cx="360" cy="80" rx="330" ry="150" fill="url(#ambient)"/>
<rect x="14" y="14" width="558" height="196" rx="21" fill="url(#glass)" stroke="#FFFFFF" stroke-opacity=".1"/>
<path d="M33 43v137" stroke="url(#foil)" stroke-width="1.2" stroke-linecap="round"/>
<path d="M49 48h70" stroke="{p['gold']}" stroke-opacity=".8" stroke-width="1"/>
<text x="49" y="39" font-size="9" font-weight="600" letter-spacing="2.1" fill="{p['muted']}">HEMANTH REDDY  /  BENGALURU</text>
<text x="49" y="103" font-size="35" font-weight="560" letter-spacing="-.8" fill="{p['ink']}">Hemanth Reddy</text>
<text x="50" y="132" font-size="13" letter-spacing=".1" fill="{p['muted']}">On-device AI  ·  Product Design  ·  AI Engineer</text>
<circle cx="54" cy="171" r="3" fill="{p['gold']}"/><text x="66" y="175" font-size="11" letter-spacing="1.2" fill="{p['muted']}">BENGALURU, INDIA</text>
<path d="M516 78v92M525 87h27M525 103h21M525 119h27M525 135h18" stroke="#FFFFFF" stroke-opacity=".16" stroke-width="1"/>
<text x="525" y="185" font-size="8" letter-spacing="1.2" fill="{p['gold']}">HR  /  01</text>
<rect x="585" y="14" width="301" height="196" rx="21" fill="url(#glass)" stroke="#FFFFFF" stroke-opacity=".15"/>
<path d="M605 15h118" stroke="url(#foil)" stroke-width="1.4" stroke-linecap="round"/>
<text x="609" y="43" font-size="9" letter-spacing="1.9" font-weight="600" fill="{p['muted']}">BENGALURU  /  IST</text>
<text x="607" y="101" font-size="45" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="400" letter-spacing="-2.2" fill="{p['ink']}">{e(time)}</text>
<text x="610" y="126" font-size="11" fill="{p['muted']}">{e(date)}</text>
<path d="M609 143h252" stroke="#FFFFFF" stroke-opacity=".12"/>
<text x="610" y="162" font-size="8" letter-spacing="1.2" fill="{p['muted']}">SNAPSHOT  ·  REFRESHED {e(synced)} IST</text>
<text x="610" y="188" font-size="9" font-weight="600" letter-spacing="1.25" fill="{p['accent']}">OPEN LIVE CLOCK  ↗</text>
''')

ICONS = {
'projects':'<rect x="7" y="10" width="26" height="22" rx="4"/><path d="M7 15V9q0-2 2-2h9l3 3"/>',
'clock':'<circle cx="20" cy="20" r="13"/><path d="M20 12v9l6 4"/>',
'activity':'<path d="M5 25h6l5-13 7 19 5-12h7"/>',
'code':'<path d="m14 12-9 8 9 8m12-16 9 8-9 8m-3-20-6 24"/>',
'profile':'<circle cx="20" cy="13" r="6"/><path d="M7 33v-3a13 13 0 0 1 26 0v3"/>',
}

def dock(theme,key):
    p=PALETTE[theme]
    return svg(72,72,f'<defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="{p["card"]}"/><stop offset="1" stop-color="{p["bg"]}"/></linearGradient></defs><rect x="2" y="2" width="68" height="68" rx="19" fill="url(#g)" stroke="{p["line"]}"/><path d="M17 6h38" stroke="{p["accent"]}" opacity=".35" stroke-linecap="round"/><g transform="translate(16 16)" stroke="{p["accent"]}" fill="none" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</g>')

def expertise(theme):
    p=PALETTE[theme]
    labels=[
        ('01','On-device AI','Local models & inference','<circle cx="20" cy="20" r="5"/><circle cx="8" cy="9" r="2"/><circle cx="32" cy="9" r="2"/><circle cx="8" cy="31" r="2"/><circle cx="32" cy="31" r="2"/><path d="m11 11 6 6m6 0 6-6m-12 12-6 6m12-6 6 6"/>'),
        ('02','Product Design','Interfaces & experiences','<rect x="5" y="8" width="24" height="22" rx="4"/><path d="M11 13h23v19a3 3 0 0 1-3 3H11a3 3 0 0 1-3-3"/><path d="M11 15h12"/>'),
        ('03','AI Engineer','Intelligent systems','<circle cx="20" cy="8" r="4"/><circle cx="9" cy="31" r="4"/><circle cx="31" cy="31" r="4"/><path d="M18 12 11 27m11-15 7 15M13 31h14"/>')]
    parts=[]
    for i,(n,title,desc,icon) in enumerate(labels):
        x=1+i*305
        parts.append(f'<rect x="{x}" y="1" width="288" height="109" rx="18" fill="{p["card"]}" stroke="#FFFFFF" stroke-opacity=".13"/><path d="M{x+18} 2h78" stroke="{p["gold"]}" stroke-opacity=".7"/><text x="{x+18}" y="25" font-size="9" fill="{p["gold"]}" letter-spacing="1.8">{n}</text><g transform="translate({x+231} 13)" fill="none" stroke="{p["accent"]}" stroke-opacity=".82" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">{icon}</g><text x="{x+18}" y="60" font-size="18" font-weight="600" fill="{p["ink"]}">{title}</text><text x="{x+18}" y="84" font-size="12" fill="{p["muted"]}">{html.escape(desc)}</text>')
    return svg(900,112,''.join(parts))

def stats(theme, repos, user):
    p=PALETTE[theme]
    vals=[('PUBLIC REPOSITORIES',user.get('public_repos','—') if user else '—'),('ACTIVE PROJECTS',len(repos) if repos is not None else '—'),('PROJECT STARS',sum(r.get('stargazers_count',0) for r in repos) if repos is not None else '—')]
    parts=[]
    for i,(name,value) in enumerate(vals):
        x=1+i*305
        parts.append(f'<rect x="{x}" y="1" width="288" height="115" rx="18" fill="{p["card"]}" stroke="{p["line"]}"/><text x="{x+18}" y="29" font-size="11" letter-spacing="1" fill="{p["muted"]}">{name}</text><text x="{x+18}" y="81" font-size="37" font-weight="500" fill="{p["ink"]}">{value}</text>')
    return svg(900,118,''.join(parts))

def refresh(bootstrap=False):
    ist = timezone(timedelta(hours=5, minutes=30), name='IST')
    repos, user, now = (None,None,None) if bootstrap else (repositories(),api(f'/users/{OWNER}'),datetime.now(timezone.utc).astimezone(ist))
    readme=ROOT/'README.md'; original=readme.read_text(encoding='utf-8')
    if original.count(START)!=1 or original.count(END)!=1 or original.index(START)>original.index(END):
        raise ValueError('Missing or invalid project section markers; leaving files intact.')
    output=original.split(START)[0]+START+'\n\n'+project_table(repos)+'\n\n'+END+original.split(END)[1]
    stack_start, stack_end = '<!-- STACK:START -->', '<!-- STACK:END -->'
    if original.count(stack_start) == 1 and original.count(stack_end) == 1 and original.index(stack_start) < original.index(stack_end):
        output=output.replace(original.split(stack_start)[1].split(stack_end)[0], '\n\n'+stack_table(repos)+'\n\n', 1)
    ASSETS.mkdir(exist_ok=True)
    for theme in PALETTE:
        for key,content in {'header':header(theme,now),'expertise':expertise(theme),'stats':stats(theme,repos,user),**{'dock-'+k:dock(theme,k) for k in ICONS}}.items():
            (ASSETS/f'{key}-{theme}.svg').write_text(content,encoding='utf-8')
    readme.write_text(output,encoding='utf-8')
    print('Profile assets generated.' if bootstrap else f'Updated {len(repos)} projects.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--bootstrap',action='store_true'); refresh(parser.parse_args().bootstrap)
