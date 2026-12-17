#!/usr/bin/env python3
"""Kev-style titles/tags/description first line (FanartsDesignsMX, dic 2026).
usage: python3 kevgen.py in.json out.json
in: [{listing_id,title,tags,description,sir:0/1,pocket:0/1}]  -> out adds new_title,new_tags,new_description,warn"""
import re,json,html,sys
GEN_POCKET=['TCG Pocket Style','Custom Pokemon Card','Holographic Card','Proxy Card','Fan Art Pokemon','Custom TCG Card','Pokemon Card Gift','Gifts For Gamers','Collectible Card','Rainbow Holofoil','Gamer Desk Decor','Anime Proxy Card']
GEN_CUSTOM=['Full Art Proxy']+GEN_POCKET[1:]
STOP={'card','cards','proxy','proxies','pokemon','fan','art','holo','custom','handmade','full','tcg','fanart','pokémon','the'}
def wc(t): return len(t.replace(' | ',' ').split())
def fix_ex(s): return re.sub(r'\b(ex|gx|vmax|vstar)\b',lambda m:m.group(1).upper(),s,flags=re.I)
def parse(title):
    t=html.unescape(title)
    m=re.search(r'incl\.\s+([A-Z][\w\'\-]+(?:\s+[A-Z][\w\'\-]+)?)',t)
    head=re.split(r'\s+Pokemon Proxy',t)[0]
    shiny=bool(re.search(r'\bShiny\b',t))
    bundle='Bundle' in t
    head=re.sub(r'\s*&?\s*\bShiny\b','',head).strip(' &,')
    head=re.sub(r'\s*&\s*(EX|GX|VMAX|VSTAR)\b',r' \1',head)
    if m:
        extra=re.sub(r'\s+(Duo|Form|EX|GX|VMAX|VSTAR)$','',m.group(1)).strip()
        if extra and extra not in ('Shiny','Tera','Form') and extra.lower() not in head.lower(): head=f"{head} & {extra}"
    mt=re.search(r'incl\.\s+(?:Shiny\s*&\s*)?(Tera(?:\s+(?:EX|GX|VMAX|VSTAR))?)',t)
    if mt and not re.search(r'\bTera\b',head): head=f"{head} & {mt.group(1)}"
    return head,shiny,bundle
def make_title(t0,sir,pocket):
    head,shiny,bundle=parse(t0)
    exp='Silver Ocean' if 'Silver Ocean' in t0 else None
    kind='Card Bundle' if bundle else 'Card'
    mid='TCG Pocket' if pocket else 'Custom'
    sufs=([exp+(' Shiny' if shiny else ''),exp] if exp else (['Shiny'] if shiny else ['Handmade']))
    rars=['Special Illustration Rare','SIR'] if sir else ['Illustration Rare']
    for heads in ([head]+(['Fan Art'] and [])):
        pass
    for rar in rars:
        for s in sufs+[None]:
            t=f"Fan Art {head} {rar} {kind} {mid} Pokemon Proxy"+(f" | {s}" if s else '')
            if wc(t)<=15 and len(t)<=140: return t,''
    for rar in rars[::-1][:1]:
        t=f"{head} {rar} {kind} {mid} Pokemon Proxy"
        if wc(t)<=15: return t,'sin Fan Art'
    return t,'LARGO'
def name_tags(t0,tags):
    head,shiny,_=parse(t0); hl=html.unescape(head).lower()
    cands=[]
    for tg in tags:
        tgl=html.unescape(tg).lower()
        core=' '.join(w for w in re.findall(r"[\w'\-]+",tgl) if w not in STOP and w!='shiny')
        if not core or core not in hl: continue
        if 'shiny' in tgl and not shiny: continue
        cands.append(fix_ex(html.unescape(tg)))
    out=[]
    for c in cands:
        core=' '.join(w for w in re.findall(r"[\w'\-\.]+",c) if w.lower() not in STOP)
        cm={w.lower():w for w in re.findall(r"[\w'\-\.]+",head)}
        core=fix_ex(' '.join(cm.get(w.lower(),w.title()) for w in core.split()).replace("'S","'s"))
        if core and core.lower() not in [o.lower() for o in out] and len(core)<=20: out.append(core)
    return out
def make_tags(t0,tags,pocket):
    gen=list(GEN_POCKET if pocket else GEN_CUSTOM)
    names=name_tags(t0,tags)
    if 'Silver Ocean' in t0: names=['legend silver ocean']+names
    names=names[:4]
    if not names: return None
    keep=gen[:13-len(names)]
    out=names+keep
    assert len(out)<=13 and all(len(x)<=20 for x in out),out
    return out
def make_desc(d,t0,sir,pocket):
    rar='Special Illustration Rare' if sir else 'Illustration Rare'
    lines=d.split('\n'); first=lines[0]
    m=re.match(r'^(🎴 Handmade )(.+?)( proxy card)(s?)(\s*(?:in TCG Pocket style)?)(:| based| –|,)',first)
    if m and rar not in first:
        style=' in TCG Pocket style' if (pocket and 'TCG Pocket' not in first) else ''
        first=m.group(1)+fix_ex(m.group(2))+' '+rar+m.group(3)+m.group(4)+style+first[m.end(5):]
        lines[0]=first; return '\n'.join(lines),''
    if rar in first: return d,'desc ya tenía rareza'
    return d,'DESC sin patrón'
def run(items):
    out=[]
    for x in items:
        t0=html.unescape(x['title']); w=[]
        nt,a=make_title(t0,x['sir'],x['pocket']); a and w.append(a)
        tg=make_tags(t0,x['tags'],x['pocket']) or (w.append('TAGS sin nombre') or None)
        nd,b=make_desc(html.unescape(x['description']),t0,x['sir'],x['pocket']); b and w.append(b)
        out.append(dict(listing_id=x['listing_id'],old_title=t0,new_title=nt,new_tags=tg,new_description=nd,sir=x['sir'],pocket=x['pocket'],warn=w))
    return out
if __name__=='__main__':
    items=json.load(open(sys.argv[1])); json.dump(run(items),open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
