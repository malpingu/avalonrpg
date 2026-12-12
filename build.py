#!/usr/bin/env python3
"""Gera o site de Avalon a partir do texto original do Scribe (pasta fonte/).
Uso: python3 build.py
"""
import re, os, html, json, glob
import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIBE_HUB = 'https://scribe.pf2.tools/v/XttTLDMF-avalon'
EXT = {
  'Origens': 'https://scribe.pf2.tools/v/XttTLDMF-avalon#origens',
  'Sistemas': 'https://scribe.pf2.tools/v/XttTLDMF-avalon#sistemas-b-sicos',
  'O mundo': 'https://scribe.pf2.tools/v/XttTLDMF-avalon#o-mundo',
}
RACAS = [  # slug, nome exibido
 ('analogo','Análogo'),('humano','Humano'),('demi-humano','Demi-Humano'),('elfo','Elfo'),('fada','Fada'),
 ('gigante','Gigante'),('anao','Anão'),('construtos','Construtos'),('cog-heads','Cog Heads'),('makaianos','Makaianos'),
 ('metamorfo','Metamorfo'),('goblin','Goblin'),('morto-vivo','Morto-Vivo'),('hexe','Hexe'),('kobold','Kobold'),
 ('anjo','Anjo'),('insetoide','Insetoide'),('lobisomem','Lobisomem'),('rakshasa','Rakshasa'),('demonios','Demônios'),
 ('doggos','Doggos'),('slime','Slime'),('felicatus','Felicatus')]

# ---------- ícones ----------
ICONS = ['heart','droplet','bolt','sword','shield','book','map-2','wand','circle-plus','circle-minus','circle-dot','sun','moon',
         'ruler-2','users','compass','check','helmet','bow','swords','arrow-left','arrow-right','hourglass','target','photo','external-link','clock','dice']
def build_sprite():
    d='/tmp/icons/node_modules/@tabler/icons/icons/outline/'
    s='<svg xmlns="http://www.w3.org/2000/svg">'
    for n in ICONS:
        t=open(d+n+'.svg').read(); inner=re.search(r'<svg[^>]*>(.*)</svg>',t,re.S).group(1)
        s+=f'<symbol id="i-{n}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{inner}</symbol>'
    half='<path d="M100 150C112 144 124 140 138 128"/><path d="M100 126C112 118 122 108 134 94"/><path d="M100 104C110 96 116 84 116 68"/><path d="M100 84C106 76 108 64 104 52"/><path d="M100 168C108 172 120 174 134 172"/><path d="M100 160C106 166 114 172 122 182"/><g fill="currentColor" stroke="none"><circle cx="138" cy="128" r="4.5"/><circle cx="134" cy="94" r="4.5"/><circle cx="116" cy="68" r="4.5"/><circle cx="104" cy="52" r="3.5"/><circle cx="134" cy="172" r="3.5"/></g>'
    s+=('<symbol id="crest" viewBox="0 0 200 200"><g fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round">'
        '<circle cx="100" cy="100" r="95" stroke-width="2.6"/><circle cx="100" cy="100" r="87" stroke-width="1"/><path d="M100 172V40"/>'
        '<path d="M100 40l-5-8 5-10 5 10z" fill="currentColor"/>'+half+'<g transform="translate(200 0) scale(-1 1)">'+half+'</g></g></symbol></svg>')
    open(os.path.join(ROOT,'assets','sprite.svg'),'w').write(s)

# ---------- parser do Scribe ----------
BLOCKS={'title','watermark','head','info','item','rules','note','math','left','right','css','fonts','sticky'}
def parse(text):
    """Devolve lista de ('bloco', nome, linhas) e ('texto', None, linhas) na ordem do documento."""
    out=[]; cur=None; loose=[]
    def flush_loose():
        nonlocal loose
        if any(l.strip() for l in loose): out.append(('texto',None,loose))
        loose=[]
    for l in text.split('\n'):
        if cur is None:
            if l.strip()=='%': break           # área oculta do Scribe
            m=re.match(r'^\s*([A-Za-z]+)\s*\(\s*(.*)$',l)
            if m and m.group(1).lower() in BLOCKS:
                flush_loose()
                rest=m.group(2)
                if rest.rstrip().endswith(')'):
                    out.append(('bloco',m.group(1).lower(),[rest.rstrip()[:-1]])); continue
                cur=(m.group(1).lower(),[rest] if rest.strip() else []); continue
            if l.strip() in ('=','|','/','-'): continue
            loose.append(l)
        else:
            if l.strip()==')':
                out.append(('bloco',cur[0],cur[1])); cur=None
            else: cur[1].append(l)
    flush_loose()
    return out

# ---------- markdown ----------
def prep(lines):
    res=[]
    for l in lines:
        if l.strip() in ('|','-','/','='): continue
        m=re.match(r'^#+\s*\*\s+(.*)$',l)        # "# * item" usado como marcador de lista
        if m: l='* '+m.group(1)
        else: l=re.sub(r'^(#{1,6})(?=[^#\s])',r'\1 ',l)
        res.append(l)
    return res
def inline_tokens(s):
    s=re.sub(r'\[(A{1,3})\]',lambda m:'<span class="act" title="ação">'+'◆'*len(m.group(1))+'</span>',s)
    s=s.replace('[R]','<span class="act" title="reação">↺</span>').replace('[F]','<span class="act" title="ação livre">◇</span>')
    s=re.sub(r'(?<!!)\[([^\]\n]{2,40})\](?!\()',r'<span class="kw">[\1]</span>',s)
    s=re.sub(r':(a{1,3}):',lambda m:'<span class="act">'+'◆'*len(m.group(1))+'</span>',s)
    return s
def md(lines):
    t=inline_tokens('\n'.join(prep(lines)))
    h=markdown.markdown(t,extensions=['tables','sane_lists'])
    h=re.sub(r'<h([12])>',r'<h3>',h); h=re.sub(r'</h([12])>','</h3>',h)
    h=re.sub(r'<h([3-6])>',lambda m:'<h4>' if m.group(1)!='3' else '<h3>',h); h=re.sub(r'</h([3-6])>',lambda m:'</h4>' if m.group(1)!='3' else '</h3>',h)
    h=h.replace('<img ','<img referrerpolicy="no-referrer" loading="lazy" ')
    return h
def esc(s): return html.escape(s,quote=True)
def titulo(s):
    s=s.strip()
    return ' '.join(w.capitalize() if (w.isupper() and len(w)>1 and not re.search(r'\d',w)) else w for w in s.split(' '))
def heading_split(lines):
    heads=[];rest=[]
    for l in lines:
        m=re.match(r'^#{1,6}\s*(.*\S)\s*$',l)
        if m and not rest: heads.append(m.group(1))
        elif m and l.startswith('#') and not l.startswith('####'): heads.append(m.group(1))
        else: rest.append(l)
    return heads,rest
IMG=re.compile(r'!\[[^\]]*\]\(([^)\s]+)[^)]*\)')
def tone(txt):
    t=txt.lower().strip()
    if t[:1]=='+': return 'g'
    if t[:1] in '-−–': return 'b'
    return 'n'
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower().encode('ascii','ignore').decode()).strip('-') or 'sec'
def svg(n,c='ic'): return f'<svg class="{c}"><use href="@@BASE@@assets/sprite.svg#i-{n}"/></svg>'

# ---------- renderização de blocos ----------
def render_head(lines, first, idx):
    lines=prep(lines)
    heads=[];body=[];started=False
    for l in lines:
        m=re.match(r'^#{1,6}\s*(.*\S)\s*$',l)
        if m and not started: heads.append(m.group(1)); continue
        if l.strip(): started=True
        body.append(l)
    imgs=IMG.findall('\n'.join(body))
    text=[l for l in body if not IMG.search(l)]
    name=heads[0] if heads else 'Sem título'
    nm,hp=(name.split(' - ',1)+[''])[:2] if ' - ' in name else (name,'')
    chips=''
    if hp: chips+=f'<span class="chip n">{svg("heart")}{esc(hp.strip())}</span>'
    for h in heads[1:]:
        t=tone(h); ic={'g':'circle-plus','b':'circle-minus','n':'circle-dot'}[t]
        chips+=f'<span class="chip {t}">{svg(ic)}{esc(h.strip())}</span>'
    lead=md(text) if any(x.strip() for x in text) else ''
    portrait=''
    if imgs:
        portrait=f'<div class="portrait"><img referrerpolicy="no-referrer" alt="Arte: {esc(titulo(nm))}" src="{esc(imgs[0])}" onerror="this.style.display=\'none\'"><span class="plate">{esc(titulo(nm).split(":")[0])}</span></div>'
    extra=''
    if len(imgs)>1: extra='<div class="gallery">'+''.join(f'<img referrerpolicy="no-referrer" loading="lazy" alt="" src="{esc(u)}" onerror="this.style.display=\'none\'">' for u in imgs[1:])+'</div>'
    tag='h1' if first else 'h2'
    sid=slug(nm)+(f'-{idx}' if not first else '')
    cls='hero' if first else 'hero variant'
    return (f'<section class="{cls}" id="{sid}"><div class="ht"><{tag} class="hname">{esc(titulo(nm))}</{tag}><div class="chips">{chips}</div><div class="lead">{lead}</div></div>{portrait}</section>{extra}',
            {'nome':titulo(nm),'chips':[h for h in ([hp.strip()] if hp else [])+[h.strip() for h in heads[1:]]],'img':imgs[0] if imgs else '','id':sid})

def render_info(name,lines):
    heads=[];rest=list(lines)
    # primeira linha de cabeçalho (se houver) vira título do painel
    title=None
    for i,l in enumerate(rest):
        if not l.strip(): continue
        m=re.match(r'^#{1,6}\s*(?!\*)(.*\S)\s*$',l)
        if m: title=m.group(1); rest=rest[i+1:]
        break
    t=tone(title or '') if title and title.strip()[:1] in '+-−' else None
    low=(title or '').lower()
    tn='g' if 'positiv' in low else 'b' if 'negativ' in low else 'n' if 'neutr' in low else 'x'
    icon={'g':'circle-plus','b':'circle-minus','n':'circle-dot','x':'book'}[tn]
    if name=='rules': icon='dice'
    if name=='math': icon='target'
    h=f'<h2>{svg(icon)}{esc(titulo(title))}</h2>' if title else ''
    return f'<div class="panel col {tn}">{h}<div class="md">{md(rest)}</div></div>'

LABEL_ICON={'custo':'droplet','alcance':'ruler-2','requisitos':'shield','requisito':'shield','gatilho':'bolt','duração':'hourglass','duracao':'hourglass','área':'target','area':'target','alvo':'target','ação':'bolt','acao':'bolt','ações':'bolt'}
def render_item(lines):
    lines=list(lines); nome='';sub='';traits=[];body=[]
    for l in lines:
        if re.match(r'^#\s+',l) and not nome: nome=re.sub(r'^#\s+','',l).strip(); continue
        if re.match(r'^##\s*',l) and not sub: sub=re.sub(r'^##\s*','',l).strip(); continue
        if re.match(r'^;',l): traits=[t.strip() for t in l[1:].split(',') if t.strip()]; continue
        if l.strip()=='-': continue
        body.append(l)
    while body and not body[0].strip(): body.pop(0)
    rows=[];desc=[]
    for i,l in enumerate(body):
        m=re.match(r'^\*\*([^*]+)\*\*\s*(.*)$',l)
        if m and not desc and len(m.group(1))<24: rows.append((m.group(1).strip(),m.group(2).strip()))
        else: desc.append(l)
    cells=''.join(f'<div class="stat">{svg(LABEL_ICON.get(a.lower(),"circle-dot"))}<div><small>{esc(a)}</small>{md([b]).replace("<p>","").replace("</p>","")}</div></div>' for a,b in rows)
    tr=''.join(f'<span class="chip n">{esc(t.title() if t.isupper() else t)}</span>' for t in traits)
    return (f'<div class="panel skill"><div class="hd"><div class="m">{svg("bow")}</div><div><h3>{esc(titulo(nome))}</h3>'
            f'<span class="lv">{esc(titulo(sub))}</span></div></div><div class="traits">{tr}</div>'
            f'<div class="stats">{cells}</div><div class="md">{md(desc)}</div></div>')

def render_page(slug_, nome, texto, prev, nxt):
    blocos=parse(texto)
    parts=[];toc=[];cards=None;heads_n=0;infos=[]
    def flush_infos():
        nonlocal infos
        if infos:
            n=len(infos); parts.append(f'<div class="cols c{min(n,3)}">'+''.join(infos)+'</div>'); infos=[]
    for kind,name,lines in blocos:
        if kind=='bloco':
            if name in ('title','watermark','css','fonts','sticky'): continue
            if name=='head':
                flush_infos(); h,meta=render_head(lines,heads_n==0,heads_n); heads_n+=1
                if heads_n==1: cards=meta
                else: toc.append(meta)
                parts.append(h)
            elif name=='item': flush_infos(); parts.append(render_item(lines))
            else: infos.append(render_info(name,lines))
        else:
            flush_infos()
            h=md(lines)
            if h.strip(): parts.append(f'<section class="panel prose md">{h}</section>')
    flush_infos()
    if cards is None: cards={'nome':nome,'chips':[],'img':'','id':''}
    tocs=''
    if toc: tocs='<nav class="toc" aria-label="Variações"><span>Nesta página</span>'+''.join(f'<a href="#{t["id"]}">{esc(t["nome"])}</a>' for t in toc)+'</nav>'
    # primeiro bloco hero primeiro, depois toc
    first=parts[0] if parts else ''
    rest=''.join(parts[1:])
    pager='<div class="pager">'
    pager+=(f'<a class="panel" href="{prev[0]}.html">{svg("arrow-left")}<span><small>Anterior</small>{esc(prev[1])}</span></a>' if prev else '<span></span>')
    pager+=(f'<a class="panel nx" href="{nxt[0]}.html"><span><small>Próxima</small>{esc(nxt[1])}</span>{svg("arrow-right")}</a>' if nxt else '<span></span>')
    pager+='</div>'
    return first+tocs+rest+pager, cards

# ---------- página ----------
def nav(base,on):
    items=[('Raças','helmet',base+'racas.html'),('Origens','wand',EXT['Origens']),('Sistemas','swords',EXT['Sistemas']),('O mundo','map-2',EXT['O mundo'])]
    a=''
    for n,i,h in items:
        ext=h.startswith('http')
        a+=f'<a class="nv{" on" if n==on else ""}" href="{h}"{" target=\"_blank\" rel=\"noopener\"" if ext else ""} title="{"Abre no Scribe" if ext else n}"><span class="m">{svg(i)}</span>{n}</a>'
    return f'<aside class="rail"><a href="{base}index.html" aria-label="Início"><svg class="crest"><use href="{base}assets/sprite.svg#crest"/></svg></a>{a}</aside>'
def page(base,title,body,on=None,desc=''):
    h=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus&family=Figtree:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap">
<link rel="stylesheet" href="{base}assets/theme.css">
<script>try{{var t=localStorage.getItem('tema')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.dataset.theme=t}}catch(e){{}}</script></head>
<body>{nav(base,on)}<button class="theme" id="tema" type="button" aria-label="Alternar tema"><svg class="ic"><use href="{base}assets/sprite.svg#i-moon"/></svg><span>Tema escuro</span></button>
<main>{body}</main><script src="{base}assets/site.js"></script></body></html>'''
    return h.replace('@@BASE@@',base)

SITEJS='''(function(){var b=document.getElementById('tema');if(!b)return;var u=b.querySelector('use');var base=u.getAttribute('href').split('#')[0];
function ax(){var d=document.documentElement.dataset.theme==='dark';u.setAttribute('href',base+'#i-'+(d?'sun':'moon'));b.querySelector('span').textContent=d?'Tema claro':'Tema escuro'}
ax();b.addEventListener('click',function(){var d=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=d;try{localStorage.setItem('tema',d)}catch(e){}ax()});})();
'''

def main():
    build_sprite(); open(os.path.join(ROOT,'assets','site.js'),'w').write(SITEJS)
    metas=[]
    for i,(sl,nm) in enumerate(RACAS):
        texto=open(os.path.join(ROOT,'fonte','racas',sl+'.scribe.txt'),encoding='utf-8').read()
        prev=(RACAS[i-1][0],RACAS[i-1][1]) if i>0 else None
        nxt=(RACAS[i+1][0],RACAS[i+1][1]) if i<len(RACAS)-1 else None
        body,meta=render_page(sl,nm,texto,prev,nxt)
        meta['slug']=sl; meta['exib']=nm; metas.append(meta)
        out=page('../',f'{nm} · Avalon',f'<div class="crumbs"><a href="../racas.html">Raças</a> / {esc(nm)}</div>'+body,'Raças',f'Raça {nm} do RPG Avalon')
        open(os.path.join(ROOT,'racas',sl+'.html'),'w',encoding='utf-8').write(out)
    def unit(m,base=''):
        chips=' · '.join(m['chips'][:2]) if m['chips'] else ''
        art=(f'<img referrerpolicy="no-referrer" loading="lazy" alt="" src="{esc(m["img"])}" onerror="this.remove()">' if m['img'] else '')
        return f'<a class="unit" href="{base}racas/{m["slug"]}.html"><div class="art"><span class="ltr">{esc(m["exib"][0])}</span>{art}</div><div class="nm"><b>{esc(m["exib"])}</b><small>{esc(chips) or "&nbsp;"}</small></div></a>'
    # lista de raças
    lista=f'<div class="ribbon first">Raças de Avalon</div><p class="lead2">{len(metas)} povos para escolher. Cada página traz bônus, penalidades e a habilidade racial.</p><div class="cards">'+''.join(unit(m) for m in metas)+'</div>'
    open(os.path.join(ROOT,'racas.html'),'w',encoding='utf-8').write(page('','Raças · Avalon',lista,'Raças','Todas as raças de Avalon'))
    # home
    tiles=[('helmet','Raças','Vinte e três povos, de humanos a slimes.',f'{len(metas)} raças','racas.html'),
           ('wand','Origens','Artefatos, tecnologia, sobrenatural ou mundano.','4 origens',EXT['Origens']),
           ('swords','Sistemas','Combate, armas, perícias e condições.','6 guias',EXT['Sistemas']),
           ('map-2','O mundo','Regiões de Avalon e sistema de party.','2 guias',EXT['O mundo'])]
    tl=''.join(f'<a class="panel tile" href="{h}"{" target=\"_blank\" rel=\"noopener\"" if h.startswith("http") else ""}><div class="m">{svg(i)}</div><h3>{t}</h3><p>{d}</p><b>{c}{" · no Scribe" if h.startswith("http") else ""}</b></a>' for i,t,d,c,h in tiles)
    home=(f'<div class="banner"><div><h1>AVALON</h1><p>Um mundo partido em volta de Yggdrasil. Aqui estão as regras, os povos e os lugares do nosso RPG.</p></div>'
          f'<svg class="big"><use href="assets/sprite.svg#crest"/></svg></div><div class="tiles">{tl}</div>'
          f'<div class="ribbon">Escolha sua raça</div><div class="cards">'+''.join(unit(m) for m in metas[:10])+'</div>'
          f'<p class="more"><a class="btn" href="racas.html">Ver as {len(metas)} raças</a></p>')
    open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write(page('','Avalon',home,None,'Livro de regras do RPG Avalon').replace('@@BASE@@',''))
    open(os.path.join(ROOT,'.nojekyll'),'w').write('')
    print('ok',len(metas),'raças')
main()
