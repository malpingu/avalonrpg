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

LOCAL={}   # id do Scribe -> caminho local
SECOES=[ # chave, pasta, nome, ícone, descrição, páginas (slug, nome, id do Scribe)
 ('origens','origens','Origens','wand','Artefatos, tecnologia, sobrenatural ou mundano: de onde vem o seu poder.',
  [('artefatos','Artefatos','tJxV5H4S'),('tecnologia','Tecnologia','DTRpcc56'),('sobrenatural','Sobrenatural','dTlfqT3m'),('mundano','Mundano','ZDFCQF09')]),
 ('sistemas','sistemas','Sistemas','swords','Combate, armas, modificadores, condições, missões e afinidade.',
  [('combate','Combate básico','7MBsYzq2'),('armas','Armas','Fl10zm03'),('modificadores','Modificadores','V8YCm5WJ'),('condicoes','Condições','LRxMvPTq'),('missoes','Missões, narrações e confusões','V3w5BbVO'),('afinidade','Afinidade e interações sociais','BBMXwSD1')]),
 ('mundo','mundo','O mundo','map-2','Regiões de Avalon e o sistema de party.',
  [('regioes','Regiões','T2B7QvBH'),('party','Party','Q4Lwlv97')]),
]
RACA_IDS=dict(analogo='QRzOWl0z',humano='Ojct87TT',**{'demi-humano':'7Xh5Zhjt'},elfo='cSsHtJfB',fada='5tj7hMzp',gigante='QHORWV2d',anao='H7S78FzH',construtos='DR9ZcPsP',**{'cog-heads':'vqbh5QLM'},makaianos='43jm1oXC',metamorfo='fx4cMotD',goblin='MTjCyj85',**{'morto-vivo':'Rl7x5BjO'},hexe='ZyfoHjxR',kobold='l2yP2xsT',anjo='oqXj2dYp',insetoide='Q5FySVLL',lobisomem='w3ctcHSV',rakshasa='bYwSLmob',demonios='bVcc5lw5',doggos='1xbtY4Tv',slime='61Z46zzm',felicatus='wyLF4mzB')
for _k,_v in RACA_IDS.items(): LOCAL[_v]='racas/'+_k+'.html'
for _s in SECOES:
    for _sl,_n,_i in _s[5]: LOCAL[_i]=_s[1]+'/'+_sl+'.html'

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
    text=re.sub(r'<!--.*?-->','',text,flags=re.S)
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
        l=re.sub(r'\s*\(\(\+*[^()]*\)\)\s*$','',l)
        l=re.sub(r'(!?\[[^\]]*\])\s+\((https?://)',r'\1(\2',l)
        m=re.match(r'^#+\s*\*\s+(.*)$',l)        # "# * item" usado como marcador de lista
        if m: l='* '+m.group(1)
        else: l=re.sub(r'^(#{1,6})(?=[^#\s])',r'\1 ',l)
        res.append(l)
    return res
def inline_tokens(s):
    s=re.sub(r'\[(A{1,3})\]',lambda m:'<span class="act" title="ação">'+'◆'*len(m.group(1))+'</span>',s)
    s=s.replace('[R]','<span class="act" title="reação">↺</span>').replace('[F]','<span class="act" title="ação livre">◇</span>')
    s=re.sub(r'(?<!!)\[([^\]\n]{2,40})\](?!\()',r'<span class="kw">[\1]</span>',s)
    s=s.replace(':r:','<span class="act" title="reação">↺</span>').replace(':f:','<span class="act" title="ação livre">◇</span>')
    s=re.sub(r':(a{1,3}):',lambda m:'<span class="act">'+'◆'*len(m.group(1))+'</span>',s)
    return s
def md(lines):
    t=inline_tokens('\n'.join(prep(lines)))
    h=markdown.markdown(t,extensions=['tables','sane_lists'])
    h=re.sub(r'<h([12])>',r'<h3>',h); h=re.sub(r'</h([12])>','</h3>',h)
    h=re.sub(r'<h([3-6])>',lambda m:'<h4>' if m.group(1)!='3' else '<h3>',h); h=re.sub(r'</h([3-6])>',lambda m:'</h4>' if m.group(1)!='3' else '</h3>',h)
    h=re.sub(r'<img[^>]*src="URL_AQUI"[^>]*>','',h)
    h=re.sub(r'<p>\s*</p>','',h)
    h=re.sub(r'(<img[^>]*>)\s+(?=[^<\s])',r'\1</p><p>',h)
    h=h.replace('<img ','<img referrerpolicy="no-referrer" loading="lazy" ')
    h=re.sub(r'href="https?://scribe\.pf2\.tools/v/([A-Za-z0-9]+)[^"]*"',lambda m:('href="@@BASE@@'+LOCAL[m.group(1)]+'"') if m.group(1) in LOCAL else m.group(0),h)
    return h
def esc(s): return html.escape(s,quote=True)
EMO=re.compile('[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F\u200d\u2B50]')
def titulo(s):
    s=EMO.sub('',s).strip()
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
    imgs=[u for u in IMG.findall('\n'.join(body)) if u!='URL_AQUI']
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

LABEL_ICON={'limite':'hourglass','duração':'hourglass','custo':'droplet','alcance':'ruler-2','requisitos':'shield','requisito':'shield','gatilho':'bolt','duração':'hourglass','duracao':'hourglass','área':'target','area':'target','alvo':'target','ação':'bolt','acao':'bolt','ações':'bolt'}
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
    return (f'<div class="panel skill"><div class="hd"><div class="m">{svg("bow")}</div><div><h3>{inline_tokens(esc(titulo(nome)))}</h3>'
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
    items=[('Raças','helmet',base+'racas.html')]+[(n,ic,base+k+'/index.html') for k,_,n,ic,_,_ in SECOES]
    a=''.join(f'<a class="nv{" on" if n==on else ""}" href="{h}"><span class="m">{svg(i)}</span>{n}</a>' for n,i,h in items)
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

def unit(m,base=''):
    chips=' · '.join(m['chips'][:2]) if m['chips'] else ''
    art=(f'<img referrerpolicy="no-referrer" loading="lazy" alt="" src="{esc(m["img"])}" onerror="this.remove()">' if m['img'] else '')
    return f'<a class="unit" href="{base}{m["href"]}"><div class="art"><span class="ltr">{esc(m["exib"][0])}</span>{art}</div><div class="nm"><b>{esc(m["exib"])}</b><small>{esc(chips) or "&nbsp;"}</small></div></a>'

def build_group(pasta,paginas,fonte_dir,crumb_nome,crumb_href,on,desc_fmt):
    metas=[]
    os.makedirs(os.path.join(ROOT,pasta),exist_ok=True)
    for i,(sl,nm) in enumerate(paginas):
        texto=open(os.path.join(ROOT,'fonte',fonte_dir,sl+'.scribe.txt'),encoding='utf-8').read()
        prev=paginas[i-1] if i>0 else None; nxt=paginas[i+1] if i<len(paginas)-1 else None
        body,meta=render_page(sl,nm,texto,prev,nxt)
        meta.update(slug=sl,exib=nm,href=f'{pasta}/{sl}.html'); metas.append(meta)
        out=page('../',f'{nm} · Avalon',f'<div class="crumbs"><a href="../{crumb_href}">{esc(crumb_nome)}</a> / {esc(nm)}</div>'+body,on,desc_fmt.format(nm))
        open(os.path.join(ROOT,pasta,sl+'.html'),'w',encoding='utf-8').write(out)
    return metas

BASE_PATH='/avalonrpg/'   # endereço do site no GitHub Pages (mude se trocar o nome do repositório)

def verificar_links():
    """Falha o build se algum link ou imagem local apontar para um arquivo que não existe."""
    erros=[]
    for pasta,_,arqs in os.walk(ROOT):
        if '.git' in pasta or os.sep+'fonte' in pasta: continue
        for a in arqs:
            if not a.endswith('.html') or a=='404.html': continue
            f=os.path.join(pasta,a); h=open(f,encoding='utf-8').read()
            for m in re.finditer(r'(?:href|src)="([^"#]+)"',h):
                u=m.group(1)
                if u.startswith(('http','mailto','data:')): continue
                if '@@' in u or not os.path.exists(os.path.normpath(os.path.join(pasta,u))): erros.append((os.path.relpath(f,ROOT),u))
    if erros:
        for f,u in erros: print('LINK QUEBRADO:',f,'->',u)
        raise SystemExit(f'{len(erros)} link(s) quebrado(s). Nada foi publicado.')

def main():
    build_sprite(); open(os.path.join(ROOT,'assets','site.js'),'w').write(SITEJS)
    metas=build_group('racas',[(a,b) for a,b in RACAS],'racas','Raças','racas.html','Raças','Raça {} do RPG Avalon')
    lista=f'<div class="ribbon first">Raças de Avalon</div><p class="lead2">{len(metas)} povos para escolher. Cada página traz bônus, penalidades e a habilidade racial.</p><div class="cards">'+''.join(unit(m) for m in metas)+'</div>'
    open(os.path.join(ROOT,'racas.html'),'w',encoding='utf-8').write(page('','Raças · Avalon',lista,'Raças','Todas as raças de Avalon'))
    totais={}
    for k,pasta,nome,ic,desc,pags in SECOES:
        ms=build_group(pasta,[(a,b) for a,b,_ in pags],k,nome,f'{pasta}/index.html',nome,'{} · Avalon')
        totais[k]=len(ms)
        corpo=f'<div class="ribbon first">{esc(nome)}</div><p class="lead2">{esc(desc)}</p><div class="cards wide">'+''.join(unit(m,'../') for m in ms)+'</div>'
        open(os.path.join(ROOT,pasta,'index.html'),'w',encoding='utf-8').write(page('../',f'{nome} · Avalon',corpo,nome,desc))
    tiles=[('helmet','Raças','Vinte e três povos, de humanos a slimes.',f'{len(metas)} raças','racas.html')]
    for k,pasta,nome,ic,desc,pags in SECOES:
        tiles.append((ic,nome,desc,f'{len(pags)} páginas',pasta+'/index.html'))
    tl=''.join(f'<a class="panel tile" href="{h}"><div class="m">{svg(i)}</div><h3>{t}</h3><p>{d}</p><b>{c}</b></a>' for i,t,d,c,h in tiles)
    home=(f'<div class="banner"><div><h1>AVALON</h1><p>Um mundo partido em volta de Yggdrasil. Aqui estão as regras, os povos e os lugares do nosso RPG.</p></div>'
          f'<svg class="big"><use href="assets/sprite.svg#crest"/></svg></div><div class="tiles">{tl}</div>'
          f'<div class="ribbon">Escolha sua raça</div><div class="cards">'+''.join(unit(m) for m in metas[:10])+'</div>'
          f'<p class="more"><a class="btn" href="racas.html">Ver as {len(metas)} raças</a></p>')
    open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write(page('','Avalon',home,None,'Livro de regras do RPG Avalon'))
    open(os.path.join(ROOT,'.nojekyll'),'w').write('')
    # página 404 amigável (o GitHub Pages usa o arquivo 404.html na raiz)
    c404=('<div class="banner"><div><h1>404</h1><p>Esta página não existe ou mudou de lugar. Volte ao início ou escolha uma seção no menu.</p>'
          f'<p class="more" style="text-align:left"><a class="btn" href="{BASE_PATH}index.html">Ir para o início</a></p></div></div>')
    open(os.path.join(ROOT,'404.html'),'w',encoding='utf-8').write(page(BASE_PATH,'Página não encontrada · Avalon',c404,None,''))
    verificar_links()
    print('ok',len(metas),'raças',totais)
main()
