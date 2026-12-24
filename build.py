#!/usr/bin/env python3
"""Gera o site de Avalon a partir do texto original do Scribe (pasta fonte/).
Uso: python3 build.py
"""
import re, os, html, json, glob, collections, datetime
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
 ('doggos','Doggos'),('slime','Slime'),('felicatus','Felicatus'),('duende-polar','Duende Polar')]

LOCAL={}   # id do Scribe -> caminho local
SECOES=[ # chave, pasta, nome, ícone, descrição, páginas (slug, nome, id do Scribe)
 ('origens','origens','Origens','wand','Artefatos, tecnologia, sobrenatural ou mundano: de onde vem o seu poder.',
  [('artefatos','Artefatos','tJxV5H4S'),('tecnologia','Tecnologia','DTRpcc56'),('sobrenatural','Sobrenatural','dTlfqT3m'),('mundano','Mundano','ZDFCQF09')]),
 ('sistemas','sistemas','Sistemas','swords','O básico, XP, atributos, combate, dano e elementos, armas, forja, loot, modificadores, condições, missões, invocações, pets, necromancia, multis, Guilda, sistema de fé, afinidade e party.',
  [('basico','O básico do básico','novo-basico'),('xp','XP e níveis','novo-xp'),('atributos','Atributos','novo-atributos'),('combate','Combate básico','7MBsYzq2'),('dano','Dano e elementos','novo-dano'),('armas','Armas','Fl10zm03'),('forja','Forja, materiais e sinergia','novo-forja'),('loot','Loot','novo-loot'),('modificadores','Modificadores','V8YCm5WJ'),('condicoes','Condições','LRxMvPTq'),('missoes','Missões, narrações e confusões','V3w5BbVO'),('invocacoes','Invocações, capturas e parafernalhas','novo-invocacoes'),('pets','Pets','novo-pets'),('necromancia','Necromancia','novo-necromancia'),('multis','Multis, raças e classes de prestígio','novo-multis'),('guilda','Guilda, Qphone e Loja','novo-guilda'),('preces','Sistema de Fé','novo-preces'),('afinidade','Afinidade e interações sociais','BBMXwSD1'),('party','Party','Q4Lwlv97')]),
 ('prestigio','prestigio','Prestígio','crown','Classes, classes de prestígio e raças de prestígio, com requisitos de nível, origem e atributos.',
  [('bikini-plate','Bikini Plate','novo-bikini-plate'),('lamina-arcana','Lâmina Arcana','novo-lamina-arcana'),('chimera','Chimera','novo-chimera'),('ego-aa','EGO! — AA (Aspecto Antro)','novo-ego-aa'),('eco','Usuário de Eco','novo-eco'),('exorcista','Exorcista','novo-exorcista'),('crianca-maldita','Criança Maldita','novo-crianca-maldita'),('eco-take-izuki','Take Izuki','novo-eco-take-izuki'),('eco-queens','Queens, A Chefe','novo-eco-queens')]),
 ('mundo','mundo','O mundo','map-2','As regiões do Nexus, uma página para cada região.',
  [('avalon','Avalon','regiao-avalon'),('antory','Antory','regiao-antory'),('the-great-divide','The Great Divide','regiao-tgd'),('terrarium','Terrarium','regiao-terrarium')]),
]
RACA_IDS=dict(analogo='QRzOWl0z',humano='Ojct87TT',**{'demi-humano':'7Xh5Zhjt'},elfo='cSsHtJfB',fada='5tj7hMzp',gigante='QHORWV2d',anao='H7S78FzH',construtos='DR9ZcPsP',**{'cog-heads':'vqbh5QLM'},makaianos='43jm1oXC',metamorfo='fx4cMotD',goblin='MTjCyj85',**{'morto-vivo':'Rl7x5BjO'},hexe='ZyfoHjxR',kobold='l2yP2xsT',anjo='oqXj2dYp',insetoide='Q5FySVLL',lobisomem='w3ctcHSV',rakshasa='bYwSLmob',demonios='bVcc5lw5',doggos='1xbtY4Tv',slime='61Z46zzm',felicatus='wyLF4mzB')
for _k,_v in RACA_IDS.items(): LOCAL[_v]='racas/'+_k+'.html'
LOCAL['T2B7QvBH']='mundo/index.html'
for _s in SECOES:
    for _sl,_n,_i in _s[5]: LOCAL[_i]=_s[1]+'/'+_sl+'.html'

# ---------- ícones ----------
ICONS = ['home','calculator','heart','droplet','bolt','sword','shield','book','map-2','wand','circle-plus','circle-minus','circle-dot','sun','moon',
         'ruler-2','users','compass','check','helmet','bow','swords','arrow-left','arrow-right','hourglass','target','photo','external-link','clock','dice','crown','search','x','palette','printer','bell','download','brain','speakerphone','sparkles','clover','flame','dna-2','eye','snowflake','skull','axe','hammer','bomb','crosshair','paw','shield-half','wind','feather']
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
        l=re.sub(r'(?<![*\\])(?<=\w)\*(?=\w)(?!\*)',r'\\*',l)   # * de multiplicação (MAG*4) não é itálico
        m=re.match(r'^#+\s*\*\s+(.*)$',l)        # "# * item" usado como marcador de lista
        if m: l='* '+m.group(1)
        else: l=re.sub(r'^(#{1,6})(?=[^#\s])',r'\1 ',l)
        res.append(l)
    LI=r'^\s*(?:[*+-]|\d+\.)\s+\S'
    out=[]
    for l in res:
        if re.match(LI,l) and out and out[-1].strip() and not re.match(LI,out[-1]) and not out[-1].startswith('    '): out.append('')
        out.append(l)
    return out
GLOSS={}   # chave -> {nome, cat, defin, plain, id, fonte}
def chave(t): return re.sub(r'\s+',' ',re.sub(r'[*_]','',t).strip()).upper()
def plano(t,n=260):
    t=re.sub(r'[*`_]','',t); t=re.sub(r'\s+',' ',t).strip()
    return t if len(t)<=n else t[:n].rsplit(' ',1)[0]+'…'
def carregar_glossario():
    GLOSS.clear()
    pat=re.compile(r'^\s*(?:[*-]\s+)?\**\[([^\]\n]{2,40})\]\**\s*(?:\([^)]*\)\s*)?\**\s*[—–]\s*(.+)$')
    def add(nome,defin,cat,fonte,forcar=False):
        k=chave(nome)
        if k in GLOSS and not forcar: return
        GLOSS[k]=dict(nome=titulo(nome) if nome.isupper() else nome.strip(),cat=cat,defin=defin.strip(),plain=plano(defin),id=slug(nome),fonte=fonte)
    prio=['sistemas/condicoes','sistemas/combate']
    arqs=[os.path.join(ROOT,'fonte',p+'.scribe.txt') for p in prio]
    arqs+=[f for f in sorted(glob.glob(os.path.join(ROOT,'fonte','*','*.scribe.txt'))) if '/_' not in f and f not in arqs]
    for f in arqs:
        rel=os.path.relpath(f,os.path.join(ROOT,'fonte')).replace('.scribe.txt','')
        cat=None
        for l in open(f,encoding='utf-8').read().split('\n'):
            m=re.match(r'^#\s*(Condições\s+\w+)\s*$',l)
            if m: cat=m.group(1); continue
            m=pat.match(l)
            if not m: continue
            nome,defin=m.group(1),m.group(2)
            if rel=='sistemas/condicoes': c=cat or 'Condições'
            elif rel=='sistemas/dano': c='Elementos complexos'
            elif rel=='sistemas/combate': c='Distâncias e alcance'
            else: c='Específicos de raça'
            add(nome,defin,c,rel)
    ex=os.path.join(ROOT,'fonte','glossario.extra.txt'); cat='Outros'
    if os.path.exists(ex):
        for l in open(ex,encoding='utf-8').read().split('\n'):
            if l.strip().startswith('//') or not l.strip(): continue
            m=re.match(r'^##\s*(.+)$',l)
            if m: cat=m.group(1).strip(); continue
            m=re.match(r'^\s*\[([^\]]+)\]\s*[—–-]\s*(\S.*)$',l)
            if m: add(m.group(1),m.group(2),cat,'extra',True)

def kw_tag(m):
    t=m.group(1); g=GLOSS.get(chave(t))
    if not g: return f'<span class="kw">[{t}]</span>'
    return (f'<a class="kw gl" href="@@BASE@@glossario.html#{g["id"]}" data-t="{html.escape(g["nome"],quote=True)}" '
            f'data-d="{html.escape(g["plain"],quote=True)}">[{t}]</a>')

def inline_tokens(s):
    s=re.sub(r'\[(a{1,3})\]',lambda m:'<span class="act" title="ação">'+'◆'*len(m.group(1))+'</span>',s,flags=re.I)
    s=re.sub(r'\[r\]','<span class="act" title="reação">↺</span>',s,flags=re.I)
    s=re.sub(r'\[f\]','<span class="act" title="ação livre">◇</span>',s,flags=re.I)
    s=re.sub(r'(?<!!)\[([^\]\n]{2,40})\](?!\()',kw_tag,s)
    s=s.replace(':r:','<span class="act" title="reação">↺</span>').replace(':f:','<span class="act" title="ação livre">◇</span>')
    s=re.sub(r':(a{1,3}):',lambda m:'<span class="act">'+'◆'*len(m.group(1))+'</span>',s,flags=re.I)
    return s
def md(lines):
    t='\n'.join(prep(lines))
    t=''.join(p if p.startswith('`') else inline_tokens(p) for p in re.split(r'(`[^`\n]*`)',t))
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
    PEQ={'e','de','do','da','dos','das','no','na','nos','nas','em','a','o','as','os','ou','para','por','com'}
    SIGLAS={'RPG','HP','CA','NPC','PF2E','HUD','DT','XP','LVL'}
    def f(w,i):
        if i>0 and w in ('E','A','O'): return w.lower()
        if w.isupper() and len(w)>1 and not re.search(r'\d',w):
            if w in SIGLAS: return w
            if i>0 and w.lower() in PEQ: return w.lower()
            return w.capitalize()
        return w
    return ' '.join(f(w,i) for i,w in enumerate(s.split(' ')))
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
import unicodedata,json,html as _h
def slug(s): return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip('-') or 'sec'
def svg(n,c='ic'): return f'<svg class="{c}"><use href="@@BASE@@assets/sprite.svg#i-{n}"/></svg>'

# ---------- renderização de blocos ----------
def render_head(lines, first, idx):
    lines=prep(lines)
    heads=[];body=[];started=False
    for l in lines:
        m=re.match(r'^#{1,6}\s*(.*\S)\s*$',l)
        if m and not started: heads.append(m.group(1)); continue
        if l.strip() and not IMG.search(l): started=True
        body.append(l)
    imgs=[u for u in IMG.findall('\n'.join(body)) if u!='URL_AQUI']
    _alts=re.findall(r'!\[([^\]]*)\]\(([^)\s]+)','\n'.join(body))
    foco=''
    for _a,_u in _alts:
        if _u==(imgs[0] if imgs else None):
            _m=re.search(r'@(\d+)%(?:\s+(\d+)%)?',_a)
            if _m: foco=f'{_m.group(1)}% {_m.group(2) or 0}%'
            break
    legs={m.group(1):m.group(2) for m in re.finditer(r'!\[[^\]]*\]\(([^)\s]+)\s+"([^"]+)"\s*\)','\n'.join(body))}
    text=[l for l in body if not IMG.search(l)]
    name=heads[0] if heads else 'Sem título'
    nm,hp=(name.split(' - ',1)+[''])[:2] if ' - ' in name else (name,'')
    chips='';tipo=None;nivel=None;portador=''
    mp=re.match(r'^\s*(CLASSE|RA[ÇC]A)\s+DE\s+PREST[ÍI]GIO\s*:\s*(.+)$',nm,re.I)
    me=re.match(r'^\s*Eco\s+do\s+Calabou[çc]o\s*:\s*(.+)$',nm,re.I)
    mc=re.match(r'^\s*CLASSE\s*:\s*(.+)$',nm,re.I)
    if mc and not mp:
        tipo='comum'; nm=mc.group(1).strip()
        chips+=f'<span class="chip a">{svg("crown")}Classe</span>'
    if me and not mp:
        tipo='eco'; nm=me.group(1).strip()
        chips+=f'<span class="chip a">{svg("crown")}Eco do Calabouço</span>'
        novo=[]
        for l in text:
            mr=re.search(r'Relev[âa]ncia\s+Hist[óo]rica\s*:?\**\s*(\d+)',l,re.I)
            if mr and not nivel: nivel=mr.group(1); continue
            mpo=re.match(r'^\s*\**Portador(?:es)?\s*:?\**\s*(.+?)\s*$',l,re.I)
            if mpo and not portador: portador=mpo.group(1); continue
            novo.append(l)
        text=novo
        if nivel: chips+=f'<span class="chip g">{svg("hourglass")}Relevância histórica {nivel}</span>'
        if portador: chips+=f'<span class="chip n">{svg("users")}Portador: {esc(portador)}</span>'
    if mp:
        tipo='classe' if mp.group(1).upper().startswith('CLASSE') else 'raca'; nm=mp.group(2).strip()
        chips+=f'<span class="chip a">{svg("crown")}{"Classe" if tipo=="classe" else "Raça"} de prestígio</span>'
        novo=[]
        for l in text:
            ml=re.search(r'LVL\s+INICIAL\s+M[ÍI]N[ÍI]MO\s*(\d+)',l,re.I)
            if ml and not nivel: nivel=ml.group(1); continue
            ma=re.match(r'^\s*_([^_*][^_]*)\s*$',l)
            novo.append(('\n— *'+ma.group(1).strip()+'*') if ma else l)
        text=novo
        if nivel: chips+=f'<span class="chip g">{svg("hourglass")}Nível mínimo {nivel}</span>'
    if hp: chips+=f'<span class="chip n">{svg("heart")}{esc(hp.strip())}</span>'
    for h in heads[1:]:
        t=tone(h); ic={'g':'circle-plus','b':'circle-minus','n':'circle-dot'}[t]
        chips+=f'<span class="chip {t}">{svg(ic)}{esc(h.strip())}</span>'
    lead=md(text) if any(x.strip() for x in text) else ''
    T=(lambda s:s) if tipo in ('eco','comum') else titulo
    portrait=''
    if imgs:
        portrait=f'<div class="portrait"><img referrerpolicy="no-referrer" alt="Arte: {esc(T(nm))}" src="{esc(imgs[0])}"{(' style="object-position:'+foco+'"') if foco else ''} onerror="this.style.display=\'none\'"></div>'
    extra=''
    if len(imgs)>1: extra='<div class="gallery">'+''.join((f'<figure class="gfig"><img referrerpolicy="no-referrer" loading="lazy" alt="{esc(legs[u])}" src="{esc(u)}" onerror="this.style.display=\'none\'"><figcaption>{esc(legs[u])}</figcaption></figure>' if u in legs else f'<img referrerpolicy="no-referrer" loading="lazy" alt="" src="{esc(u)}" onerror="this.style.display=\'none\'">') for u in imgs[1:])+'</div>'
    T=(lambda s:s) if tipo in ('eco','comum') else titulo
    tag='h1' if first else 'h2'
    sid=slug(nm)+(f'-{idx}' if not first else '')
    cls='hero' if first else 'hero variant'
    return (f'<section class="{cls}" id="{sid}"><div class="ht"><{tag} class="hname">{esc(T(nm))}</{tag}><div class="chips">{chips}</div><div class="lead">{lead}</div></div>{portrait}</section>{extra}',
            {'nome':T(nm),'chips':(([f'Relevância histórica {nivel}']+([f'Portador: {portador}'] if portador else [])) if (nivel and tipo=='eco') else [f'Nível mínimo {nivel}'] if nivel else [h for h in ([hp.strip()] if hp else [])+[h.strip() for h in heads[1:]]]),'img':imgs[0] if imgs else '','foco':foco,'id':sid,'tipo':tipo,'nivel':nivel,'portador':portador})

def render_info(name,lines):
    heads=[];rest=list(lines)
    # primeira linha de cabeçalho (se houver) vira título do painel
    title=None
    for i,l in enumerate(rest):
        if not l.strip(): continue
        m=re.match(r'^#{1,6}\s*(?!\*)(.*\S)\s*$',l)
        if m: title=re.sub(r'\s*\(\(\+*[^()]*\)\)\s*$','',m.group(1)); rest=rest[i+1:]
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

import unicodedata as _ud
def _sem(s): return _ud.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
ICO_NOME=[('saw-blade','axe'),('sintetizador','speakerphone'),('escudo energetico','shield'),('orbitorreta','crosshair'),('buster','bolt'),('comando','speakerphone'),('chefe','crown'),('eu faco','clover'),('certeza','dice'),('ilogic','sparkles'),
  ('arco','bow'),('besta','bow'),('lanca-granada','bomb'),('granada','bomb'),('rpg','bomb'),('pistola','crosshair'),('revolver','crosshair'),
  ('rifle','crosshair'),('espingarda','crosshair'),('uzi','crosshair'),('martelo','hammer'),('forja','hammer'),('machado','axe'),
  ('adaga','sword'),('espada','sword'),('katana','sword'),('lanca','sword'),('area de defesa','shield-half'),('escudo','shield'),
  ('chifre','paw'),('cauda','paw'),('mordida','paw'),('garra','paw'),('tentaculo','paw'),('veneno','skull'),('tinta','droplet'),
  ('cura','heart'),('regenera','heart'),('santific','sun'),('chimerismo','dna-2'),('antro','eye'),
  ('ataque','sword'),('defender','shield'),('analis','eye'),('disparo','crosshair'),('protecao','shield'),('muralha','shield'),('mortalha','sword'),('efigie','users'),
  ('execucao','skull'),('conjuracao','wand'),('magia','wand'),('elfenpfeil','bow'),('hex-mania','wand'),('hex mania','wand'),('mana bomb','bomb'),('festival de balas','crosshair'),
  ('sobrecarga','bolt'),('dispersao','crosshair'),('telecinese','wind'),('qinggong','wind'),('rebobinar','hourglass'),('ecos do passado','compass'),('hora extra','hourglass'),
  ('maos leves','feather'),('olhar maligno','eye'),('musculos','shield'),('devil trigger','flame'),('monster','paw'),
  ('cachorro','paw'),('ao resgate','paw'),('charme','heart'),('bacharelado','book'),('tese de','book')]
ICO_TRACO=[('vocal','speakerphone'),('tempo','hourglass'),('destino','dice'),('mental','brain'),('eletric','bolt'),('fogo','flame'),
  ('gelo','snowflake'),('biolog','dna-2'),('divino','sun'),('profano','flame'),('marcial','sword'),('arcano','wand'),
  ('cura','heart'),('defesa','shield'),('veneno','skull'),('vento','wind'),('sobrenatural','sparkles'),('ilogico','sparkles')]
def icone_hab(nome,traits):
    n=_sem(re.sub(r':[a-z]+:','',nome)).strip()
    for k,i in ICO_NOME:
        if k in n: return i
    ts=[_sem(t) for t in traits]
    for k,i in ICO_TRACO:
        if any(k in t for t in ts): return i
    return 'sparkles'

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
    def _chip(t):
        g=GLOSS.get(chave(t)); lab=esc(t.title() if t.isupper() else t)
        if not g: return f'<span class="chip n">{lab}</span>'
        return (f'<a class="chip n gl" href="@@BASE@@glossario.html#{g["id"]}" data-t="{html.escape(g["nome"],quote=True)}" data-d="{html.escape(g["plain"],quote=True)}">{lab}</a>')
    tr=''.join(_chip(t) for t in traits)
    return (f'<div class="panel skill" id="hab-{slug(re.sub(r":[a-z]+:","",nome).strip())}"><div class="hd"><div class="m">{svg(icone_hab(nome,traits))}</div><div><h3>{inline_tokens(esc(titulo(nome)))}</h3>'
            f'<span class="lv">{esc(titulo(sub))}</span></div></div><div class="traits">{tr}</div>'
            f'<div class="stats">{cells}</div><div class="md">{md(desc)}</div></div>')

def _portadores(ec):
    lin=''.join(f'<tr><td><a href="{esc(e["slug"])}.html">{esc(e["nome"])}</a></td><td>{esc(e["portador"]) if e.get("portador") else "<i>Sem portador</i>"}</td></tr>' for e in ec)
    return ('<div class="ribbon" id="portadores">Portadores</div>'
            '<div class="panel col x"><table class="ptab"><thead><tr><th>Eco</th><th>Portador atual</th></tr></thead><tbody>'+lin+'</tbody></table></div>')

def _tam(h): return len(re.sub(r'<[^>]+>','',h))
def item_previa(lines,nome):
    sub='';traits=[];body=[];feito=False
    for l in lines:
        if re.match(r'^#\s+',l) and not feito: feito=True; continue
        if re.match(r'^##\s*',l) and not sub: sub=re.sub(r'^##\s*','',l).strip(); continue
        if re.match(r'^;',l): traits=[t.strip() for t in l[1:].split(',') if t.strip()]; continue
        if l.strip()=='-': continue
        body.append(l)
    rows=[];desc=[]
    for l in body:
        m=re.match(r'^\*\*([^*]+)\*\*\s*(.*)$',l)
        if m and not desc and len(m.group(1))<24: rows.append((m.group(1).strip(),m.group(2).strip()))
        elif l.strip(): desc.append(l)
    def lim(t): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',t)).replace('&amp;','&').strip()
    tx=lim(md(desc))
    if len(tx)>230: tx=tx[:230].rsplit(' ',1)[0]+'…'
    h=f'<b class="hn">{esc(titulo(nome))}</b>'
    if sub: h+=f'<i class="hs">{esc(titulo(sub))}</i>'
    for a,b in rows[:3]: h+=f'<span class="hr"><b>{esc(a)}</b> {esc(lim(md([b])))}</span>'
    if tx: h+=f'<p>{esc(tx)}</p>'
    return h

def render_page(slug_, nome, texto, prev, nxt):
    blocos=parse(texto)
    parts=[];toc=[];cards=None;heads_n=0;infos=[];habs=[]
    def flush_infos():
        nonlocal infos
        if infos:
            n=len(infos); cls=f'c{min(n,3)}'
            if n>=2:
                t=sorted(_tam(x) for x in infos)
                if n<=3 and t[0]>=0.55*t[-1]: cls+=f' eq n{n}'
                elif n>=3 and _tam(infos[0])>=1.1*sum(_tam(x) for x in infos[1:]): cls='c3 dom'
            parts.append(f'<div class="cols {cls}"'+(f' style="--r:{n-1};--s:{n}"' if 'dom' in cls else '')+'>'+''.join(infos)+'</div>'); infos=[]
    i=0
    while i<len(blocos):
        kind,name,lines=blocos[i]; i+=1
        if kind=='bloco':
            if name in ('title','watermark','css','fonts','sticky'): continue
            if name=='head':
                flush_infos(); h,meta=render_head(lines,heads_n==0,heads_n); heads_n+=1
                if heads_n==1: cards=meta
                else: toc.append(meta)
                parts.append(h)
            elif name=='item':
                flush_infos(); parts.append(render_item(lines))
                nm_=next((re.sub(r'^#\s+','',l).strip() for l in lines if re.match(r'^#\s+',l)),'')
                nm_=re.sub(r':[a-z]+:','',nm_).strip()
                if nm_: habs.append((titulo(nm_),'hab-'+slug(nm_),item_previa(lines,nm_)))
            else:
                ne=[l for l in lines if l.strip()]
                # bloco que só tem um título: o texto que vem logo depois entra no mesmo painel
                if len(ne)==1 and re.match(r'^#{1,6}\s',ne[0]) and i<len(blocos) and blocos[i][0]!='bloco':
                    lines=list(lines)+['']+list(blocos[i][2]); i+=1
                    flush_infos(); parts.append('<div class="cols c1">'+render_info(name,lines)+'</div>')
                else: infos.append(render_info(name,lines))
        else:
            flush_infos()
            h=md(lines)
            if h.strip():
                imgp=re.findall(r'<p><img [^>]*></p>',h)
                if len(imgp)==1 and len(re.findall(r'<img ',h))==1: h=h.replace(imgp[0],imgp[0].replace('<p>','<p class="solo">',1),1)
                parts.append(f'<section class="panel prose md">{h}</section>')
    flush_infos()
    if cards is None: cards={'nome':nome,'chips':[],'img':'','id':''}
    cards['habs']=habs
    tocs=''
    if toc: tocs='<nav class="toc" aria-label="Variações"><span>Nesta página</span>'+''.join(f'<a href="#{t["id"]}">{esc(t["nome"])}</a>' for t in toc)+'</nav>'
    first=parts[0] if parts else ''
    rest=''.join(parts[1:])
    # páginas longas sem índice próprio: índice pelos títulos de seção
    if not toc:
        achados=[];usados=set()
        def dar_id(m):
            tx=re.sub(r'<[^>]+>','',m.group(3)).strip()
            if not tx or tx.lower()=='índice': return m.group(0)
            sid=slug(tx); k=2; base_=sid
            while sid in usados: sid=f'{base_}-{k}'; k+=1
            usados.add(sid); achados.append((sid,tx))
            return f'<h{m.group(1)}{m.group(2)} id="{sid}">{m.group(3)}</h{m.group(1)}>'
        rest2=re.sub(r'<h([23])((?:(?!id=)[^>])*)>(.*?)</h\1>',dar_id,rest,flags=re.S)
        if len(achados)>=6 and slug_ not in {a for a,_ in RACAS}:
            rest=rest2
            tocs=(f'<details class="toc long"><summary>Nesta página <em>{len(achados)} seções</em></summary><nav aria-label="Nesta página">'+''.join(f'<a href="#{a}">{esc(b)}</a>' for a,b in achados)+'</nav></details>')
    pager='<div class="pager">'
    pager+=(f'<a class="panel" href="{prev[0]}.html">{svg("arrow-left")}<span><small>Anterior</small>{esc(prev[1])}</span></a>' if prev else '<span></span>')
    pager+=(f'<a class="panel nx" href="{nxt[0]}.html"><span><small>Próxima</small>{esc(nxt[1])}</span>{svg("arrow-right")}</a>' if nxt else '<span></span>')
    pager+='</div>'
    return first+tocs+rest+pager, cards

# ---------- página ----------
def nav(base,on):
    items=[('Criar ficha','check',base+'ficha/index.html'),('Raças','helmet',base+'racas.html')]+sorted([(n,ic,base+k+'/index.html') for k,_,n,ic,_,_ in SECOES if k!='prestigio'],key=lambda x:(x[0]=='Sistemas'))+[('Glossário','book',base+'glossario.html')]+[(n,ic,base+k+'/index.html') for k,_,n,ic,_,_ in SECOES if k=='prestigio']+[('Calculadora','calculator',base+'calculadora.html'),('Novidades','bell',base+'novidades.html')]
    a=''.join(f'<a class="nv{" on" if n==on else ""}" href="{h}"><span class="m" data-i="{i}">{svg(i)}</span>{n}</a>' for n,i,h in items)
    home=f'<a class="nv nvh" href="{base}index.html"><span class="m" data-i="home">{svg("home")}</span>Início</a>'
    return f'<aside class="rail"><a href="{base}index.html" aria-label="Início"><img class="crest" src="{base}assets/avalon-icone.webp" alt="Avalon"></a>{home}{a}</aside>'

# Cenários de fundo: a = céu (dia/noite), b = céu poente/crepúsculo, c = cyberpunk
BG_TECH={'analogo','construtos','cog-heads'}
# a=dia/noite azul, b=rosa/roxo, e=laranja/carmesim, f=menta/turquesa, c=cyberpunk
BG_RACA={'humano':'a','demi-humano':'a','elfo':'a','anjo':'a','gigante':'a','anao':'a','doggos':'a','felicatus':'a',
 'fada':'f','duende-polar':'f','insetoide':'f','slime':'f','metamorfo':'f',
 'demonios':'b','hexe':'b','morto-vivo':'b','makaianos':'b',
 'rakshasa':'e','lobisomem':'e','kobold':'e','goblin':'e'}
BG_PAG={('origens','artefatos'):'e',('origens','tecnologia'):'c',('origens','sobrenatural'):'b',('origens','mundano'):'a',
 ('sistemas','combate'):'e',('sistemas','atributos'):'a',('sistemas','basico'):'f',('sistemas','necromancia'):'e',('sistemas','multis'):'b',('sistemas','guilda'):'a',('sistemas','forja'):'e',('sistemas','loot'):'a',('sistemas','invocacoes'):'b',('sistemas','pets'):'a',('sistemas','xp'):'e',('sistemas','preces'):'f',('sistemas','dano'):'b',('sistemas','armas'):'a',('sistemas','modificadores'):'f',('sistemas','condicoes'):'b',('sistemas','missoes'):'a',('sistemas','afinidade'):'f',
 ('mundo','avalon'):'a',('mundo','antory'):'f',('mundo','the-great-divide'):'e',('mundo','terrarium'):'c',('sistemas','party'):'b'}
BG_PASTA={'racas':'a','origens':'b','sistemas':'f','prestigio':'c','mundo':'e','ficha':'b'}
def cena(pasta,sl=None):
    if pasta=='racas' and sl in BG_TECH: return 'c'
    if pasta=='racas' and sl: return BG_RACA.get(sl,'a')
    if sl and (pasta,sl) in BG_PAG: return BG_PAG[(pasta,sl)]
    return BG_PASTA.get(pasta,'a')
VERSAO=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).strftime('%Y%m%d.%H%M')
def page(base,title,body,on=None,desc='',bg='a'):
    h=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow"><link rel="manifest" href="{base}manifest.webmanifest"><meta name="theme-color" content="#0f1a1f"><link rel="icon" href="{base}assets/icons/icon-192.png"><link rel="apple-touch-icon" href="{base}assets/icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Avalon">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:site_name" content="Avalon RPG"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="https://malpingu.github.io/avalonrpg/assets/icons/icon-512.png"><meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Kalam:wght@700&family=Patrick+Hand&family=Lora:wght@400;500;600&family=Inter:wght@450;500;600&family=Montserrat:wght@600;700&family=Marcellus&family=Figtree:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap">
<link rel="stylesheet" href="{base}assets/theme.css">
<script>(function(){{var D=document.documentElement;function rn(){{try{{var n=window.name||'';return n.indexOf('AV:')===0?JSON.parse(n.slice(3)):{{}}}}catch(e){{return {{}}}}}}window.avGet=function(k){{var v=null;try{{v=localStorage.getItem(k)}}catch(e){{}}return v||rn()[k]||null}};window.avSet=function(k,v){{try{{localStorage.setItem(k,v)}}catch(e){{}}var o=rn();o[k]=v;try{{window.name='AV:'+JSON.stringify(o)}}catch(e){{}}}};var P=function(k){{var m=location.search.match(new RegExp('[?&]'+k+'=([a-z]+)'));return m?m[1]:null}};var m=P('tema')||avGet('tema');m=(m==='light'||m==='dark')?m:'auto';var t=m==='auto'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):m,u=P('ui')||avGet('ui')||'retro';if(['retro','grimorio','platinum','astro','glass','draw','leaf'].indexOf(u)<0)u='retro';D.dataset.theme=t;D.dataset.mode=m;D.dataset.ui=u;avSet('tema',m);avSet('ui',u)}})()</script></head>
<body data-bg="{bg}">{nav(base,on)}<div class="toolbar"><a class="tbhome" href="{base}index.html" aria-label="Início"><img src="{base}assets/avalon-icone.webp" alt="Avalon"></a><button class="theme busca-btn" id="abrir-busca" type="button" aria-label="Buscar no site"><svg class="ic"><use href="{base}assets/sprite.svg#i-search"/></svg><span>Buscar</span><kbd>Ctrl K</kbd></button><button class="theme" id="tema" type="button" aria-label="Alternar tema"><svg class="ic"><use href="{base}assets/sprite.svg#i-moon"/></svg><span>Tema escuro</span></button><button class="theme" id="estilo" type="button" aria-label="Alternar estilo visual"><svg class="ic"><use href="{base}assets/sprite.svg#i-swords"/></svg><span>Estilo</span></button><button class="theme" id="tamanho" type="button" aria-label="Tamanho da letra: normal"><svg class="ic" viewBox="0 0 24 24" style="stroke:none"><text x="12" y="17.5" font-size="15" font-weight="700" text-anchor="middle" fill="currentColor" font-family="sans-serif">Aa</text></svg><span>Letra</span></button><button class="theme" id="imprimir" type="button" aria-label="Imprimir esta página"><svg class="ic"><use href="{base}assets/sprite.svg#i-printer"/></svg><span>Imprimir</span></button><button class="theme" id="instalar" type="button" hidden aria-label="Instalar o app"><svg class="ic"><use href="{base}assets/sprite.svg#i-download"/></svg><span>Instalar app</span></button></div>
<main>{body}</main><script>window.AV_BASE="{base}";window.AV_VERSAO="{VERSAO}"</script><script src="{base}assets/busca-index.js"></script><script src="{base}assets/site.js"></script></body></html>'''
    h=h.replace('@@BASE@@',base)
    h=h.replace('href="'+base+'assets/sprite.svg#','href="#')
    spr=open(os.path.join(ROOT,'assets','sprite.svg'),encoding='utf-8').read().replace('<svg xmlns="http://www.w3.org/2000/svg">','<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">',1)
    return re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+spr,h,count=1)

SITEJS='''(function(){
var e=document.getElementById('estilo');
if(e){var ES=['retro','grimorio','platinum','astro','glass','draw','leaf'],EN={retro:'Retro',grimorio:'Grimório',platinum:'Platinum',astro:'Astro',glass:'Glass',draw:'Desenho',leaf:'Folha'};function ex(){e.querySelector('span').textContent='Estilo: '+(EN[document.documentElement.dataset.ui]||'Retro')}
ex();e.addEventListener('click',function(){var i=ES.indexOf(document.documentElement.dataset.ui);var d=ES[(i+1)%ES.length];document.documentElement.dataset.ui=d;avSet('ui',d);ex()});}
/* fundos dinâmicos */
var BGS={a:{light:['d',4],dark:['n',4]},b:{light:['p',5],dark:['v',4]},e:{light:['o',5],dark:['r',4]},f:{light:['m',4],dark:['t',4]},c:{light:['cd',5],dark:['cn',5]}};
var bgBase=(window.AV_BASE||'');var bgCur=null;
function bgBuild(inst){var k=document.body.dataset.bg||'a';var th=document.documentElement.dataset.theme==='dark'?'dark':'light';var sc=BGS[k][th];var key=k+th;if(bgCur&&bgCur.key===key)return;
var w=document.createElement('div');w.id='bgfx';w.setAttribute('aria-hidden','true');w.dataset.scene=key;
for(var i=1;i<=sc[1];i++){var l=document.createElement('div');l.className='bgl';l.dataset.i=i;l.style.backgroundImage='url('+bgBase+'assets/bg/'+sc[0]+'-'+i+'.png)';l.style.setProperty('--k',(i*0.9).toFixed(2));l.style.setProperty('--a',(5+i*5)+'px');l.style.setProperty('--d',(14+i*7)+'s');w.appendChild(l)}
if(inst)w.style.transition='none';w.style.opacity=inst?1:0;document.body.insertBefore(w,document.body.firstChild);
if(!inst)requestAnimationFrame(function(){requestAnimationFrame(function(){w.style.opacity=1})});
var old=bgCur&&bgCur.el;bgCur={key:key,el:w};if(old){if(inst)old.remove();else{old.style.opacity=0;setTimeout(function(){old.remove()},700)}}}
bgBuild();
(function(){var t=document.getElementById('tema');if(t)t.addEventListener('click',function(){setTimeout(bgBuild,0)});
var rm=matchMedia('(prefers-reduced-motion: reduce)').matches||matchMedia('(max-width:900px),(pointer:coarse)').matches;if(rm)return;var tk=false;
addEventListener('scroll',function(){if(tk)return;tk=true;requestAnimationFrame(function(){document.documentElement.style.setProperty('--sy',Math.min(scrollY,700));tk=false})},{passive:true})})();


var b=document.getElementById('tema');
if(b){var u=b.querySelector('use');var base=u.getAttribute('href').split('#')[0];
function sys(){return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}
function ax(){var D=document.documentElement,m=D.dataset.mode||'auto';u.setAttribute('href',base+'#i-'+(m==='auto'?'palette':m==='dark'?'moon':'sun'));var t='Tema: '+(m==='auto'?'automático':m==='dark'?'escuro':'claro');b.querySelector('span').textContent=t;b.setAttribute('aria-label',t);b.setAttribute('title',t+(m==='auto'?' ('+(sys()==='dark'?'escuro':'claro')+' no seu sistema)':'')+'. Clique para trocar')}
function aplica(m){var D=document.documentElement;D.dataset.mode=m;D.dataset.theme=m==='auto'?sys():m;avSet('tema',m);ax()}
ax();b.addEventListener('click',function(){var m=document.documentElement.dataset.mode||'auto';aplica(m==='auto'?'light':m==='light'?'dark':'auto')});
try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',function(){if((document.documentElement.dataset.mode||'auto')==='auto'){document.documentElement.dataset.theme=sys();ax()}})}catch(e){}}

/* explicação ao passar o mouse / focar / tocar nos termos do glossário */
var tip=document.createElement('div');tip.className='tip';tip.id='tip';tip.setAttribute('role','tooltip');tip.hidden=true;document.body.appendChild(tip);
var atual=null,timer=null,toque=false;
var abertoAntes=false;
document.addEventListener('pointerdown',function(e){toque=(e.pointerType==='touch'||e.pointerType==='pen');var el=e.target.closest&&e.target.closest('.gl');abertoAntes=!!(el&&!tip.hidden&&atual===el)},true);
function mostrar(el){clearTimeout(timer);atual=el;
 tip.textContent='';var h=document.createElement('b');h.textContent=el.dataset.t;var p=document.createElement('span');p.textContent=el.dataset.d;
 var a=document.createElement('a');a.href=el.getAttribute('href');a.textContent='Ver no glossário';tip.appendChild(h);tip.appendChild(p);tip.appendChild(a);
 tip.hidden=false;el.setAttribute('aria-describedby','tip');
 var r=el.getBoundingClientRect(),w=tip.offsetWidth,hh=tip.offsetHeight;
 var x=Math.max(8,Math.min(window.innerWidth-w-8,r.left+r.width/2-w/2));
 var y=r.bottom+8; if(y+hh>window.innerHeight-8&&r.top-hh-8>8)y=r.top-hh-8;
 tip.style.left=(x+window.scrollX)+'px';tip.style.top=(y+window.scrollY)+'px';}
function esconder(){timer=setTimeout(function(){tip.hidden=true;if(atual)atual.removeAttribute('aria-describedby');atual=null},120)}
document.addEventListener('mouseover',function(e){var el=e.target.closest&&e.target.closest('.gl');if(el)mostrar(el);else if(e.target.closest&&e.target.closest('#tip'))clearTimeout(timer)});
document.addEventListener('mouseout',function(e){if(toque)return;if(e.target.closest&&(e.target.closest('.gl')||e.target.closest('#tip')))esconder()});
document.addEventListener('focusin',function(e){var el=e.target.closest&&e.target.closest('.gl');if(el)mostrar(el)});
document.addEventListener('focusout',function(e){if(toque)return;if(e.target.closest&&e.target.closest('.gl'))esconder()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){tip.hidden=true}});
document.addEventListener('click',function(e){var el=e.target.closest&&e.target.closest('.gl');
 if(el&&toque&&!abertoAntes){e.preventDefault();mostrar(el);return}
 if(!el&&!(e.target.closest&&e.target.closest('#tip'))){tip.hidden=true;atual=null}});

/* busca no glossário */
var q=document.getElementById('gbusca');
if(q){var cards=[].slice.call(document.querySelectorAll('.gcard')),secs=[].slice.call(document.querySelectorAll('.gsec')),vazio=document.querySelector('.gvazio');
 function norm(t){return t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')}
 q.addEventListener('input',function(){var t=norm(q.value.trim()),n=0;
  cards.forEach(function(c){var ok=!t||norm(c.dataset.q).indexOf(t)>-1;c.hidden=!ok;if(ok)n++});
  secs.forEach(function(s){s.hidden=!s.querySelector('.gcard:not([hidden])')});vazio.hidden=n>0});
 if(location.hash){var alvo=document.getElementById(location.hash.slice(1));if(alvo)alvo.classList.add('alvo')}}
})();
'''

SITEJS+=r'''
(function(){var r=document.querySelector('.rail');if(!r)return;
var s=document.createElement('div');s.className='rs';var nvs=r.querySelectorAll('.nv');if(!nvs.length)return;
r.insertBefore(s,nvs[0]);for(var i=0;i<nvs.length;i++)s.appendChild(nvs[i]);
function mk(c,d,l){var b=document.createElement('button');b.type='button';b.className='rarr '+c;b.setAttribute('aria-label',l);b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>';return b}
var L=mk('rl','M15 6l-6 6l6 6','Ver categorias anteriores'),R=mk('rr','M9 6l6 6l-6 6','Ver mais categorias');
r.insertBefore(L,s);r.appendChild(R);
function fit(){var w=s.clientWidth;if(!w)return;var n=Math.max(3,Math.floor(w/70));s.style.setProperty('--nvw',(w/n)+'px')}
fit();window.addEventListener('resize',function(){fit();up()});
function up(){var m=s.scrollWidth-s.clientWidth;L.style.visibility=(m<4||s.scrollLeft<4)?'hidden':'visible';R.style.visibility=(m<4||s.scrollLeft>m-4)?'hidden':'visible'}
L.addEventListener('click',function(){s.scrollBy({left:-s.clientWidth,behavior:'smooth'})});
R.addEventListener('click',function(){s.scrollBy({left:s.clientWidth,behavior:'smooth'})});
s.addEventListener('scroll',up,{passive:true});window.addEventListener('resize',up);
var on=s.querySelector('.nv.on');if(on&&s.scrollWidth>s.clientWidth){try{s.scrollLeft=on.offsetLeft-(s.clientWidth-on.offsetWidth)/2}catch(e){}}
setTimeout(up,60);up()})();


(function(){
var rj=document.querySelector('select.rj');if(rj)rj.addEventListener('change',function(){avGo(rj.value)});
var cm=document.getElementById('cmp');if(!cm||!window.AV_RACAS)return;
var R=window.AV_RACAS,sels=[].slice.call(cm.querySelectorAll('select'));
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function ch(l,t){var o=l.filter(function(c){return c[1]===t});return o.length?o.map(function(c){return '<span class="pl '+t+'">'+esc(c[0])+'</span>'}).join(''):'<span class="nada">Nenhum</span>'}
function desenha(){var esc_=sels.map(function(s){return R[s.value]}).filter(Boolean),out=document.getElementById('cmpout');
 if(esc_.length<2){out.innerHTML='<p class="fvazio">Escolha pelo menos duas raças para comparar.</p>';return}
 var rows=[['Vida base',function(r){return ch(r.chips,'n')}],['Bônus',function(r){return ch(r.chips,'g')}],['Penalidades',function(r){return ch(r.chips,'b')}],
  ['Habilidade racial',function(r){return r.habs.length?r.habs.map(function(h){return '<a class="hab" href="'+r.href+'#'+h[1]+'" data-hp="'+esc(h[2])+'">'+esc(h[0])+'</a>'}).join(', '):'<span class="nada">Nenhuma registrada</span>'}]];
 var h='<table class="cmpt"><thead><tr><td></td>'+esc_.map(function(r){return '<th scope="col"><a href="'+r.href+'">'+(r.img?'<img src="'+esc(r.img)+'" alt="" referrerpolicy="no-referrer" onerror="this.remove()">':'')+'<b>'+esc(r.nome)+'</b></a></th>'}).join('')+'</tr></thead><tbody>';
 rows.forEach(function(x){h+='<tr><th scope="row">'+x[0]+'</th>'+esc_.map(function(r){return '<td>'+x[1](r)+'</td>'}).join('')+'</tr>'});
 out.innerHTML=h+'</tbody></table>';
 try{history.replaceState(null,'','?r='+sels.map(function(s){return s.value}).filter(Boolean).join(','))}catch(e){}}
var q=(location.search.match(/[?&]r=([^&]*)/)||[])[1];if(q){q.split(',').forEach(function(v,i){if(sels[i]&&R[v])sels[i].value=v})}
sels.forEach(function(s){s.addEventListener('change',desenha)});desenha();
})();
'''

SITEJS+=r'''
(function(){
var t=document.createElement('div');t.id='htip';t.setAttribute('role','tooltip');t.hidden=true;document.body.appendChild(t);var el=null;
function pos(){var r=el.getBoundingClientRect(),w=t.offsetWidth,h=t.offsetHeight,x=r.left,y=r.bottom+8;
 if(x+w>innerWidth-12)x=innerWidth-w-12;if(x<8)x=8;if(y+h>innerHeight-8&&r.top-h-8>8)y=r.top-h-8;
 t.style.left=(x+scrollX)+'px';t.style.top=(y+scrollY)+'px'}
function abre(e){el=e;t.innerHTML=e.getAttribute('data-hp');t.hidden=false;e.setAttribute('aria-describedby','htip');pos()}
function fecha(){t.hidden=true;if(el)el.removeAttribute('aria-describedby');el=null}
document.addEventListener('mouseover',function(e){var a=e.target.closest&&e.target.closest('[data-hp]');if(a&&a!==el)abre(a)});
document.addEventListener('mouseout',function(e){var a=e.target.closest&&e.target.closest('[data-hp]');if(a&&!(e.relatedTarget&&a.contains(e.relatedTarget)))fecha()});
document.addEventListener('focusin',function(e){var a=e.target.closest&&e.target.closest('[data-hp]');if(a)abre(a)});
document.addEventListener('focusout',function(e){if(el&&e.target===el)fecha()});
document.addEventListener('keydown',function(e){if(e.key==='Escape')fecha()});
window.addEventListener('scroll',function(){if(el)fecha()},{passive:true});
})();
'''

ATRIB={'for':'for','con':'con','des':'des','dex':'des','mag':'mag','ego':'ego','sor':'sor','sorte':'sor'}
def filtro_dados(m):
    bons=set();pen=False
    for c in m['chips']:
        t=tone(c)
        if t=='b': pen=True
        if t=='g':
            for w in re.findall(r'[A-Za-zÀ-ú]+',c.lower()):
                if w in ATRIB: bons.add(ATRIB[w])
    return ' '.join(sorted(bons)),('1' if pen else '0')
def unit(m,base='',filtro=False):
    cs=m['chips'][:3] if m['chips'] else []
    pil=''.join(f'<i class="pl {tone(c)}">{esc(c)}</i>' for c in cs) or '&nbsp;'
    art=(f'<img referrerpolicy="no-referrer" loading="lazy" alt="" src="{esc(m["img"])}"{(' style="object-position:'+m['foco']+'"') if m.get('foco') else ''} onerror="this.remove()">' if m['img'] else '')
    hue=205+sum(map(ord,m['exib']))*7%95
    dados=''
    if filtro:
        b,p=filtro_dados(m)
        dados=f' data-n="{esc(slug(m["exib"]).replace("-"," "))}" data-b="{b}" data-p="{p}"'
    return f'<a class="unit" href="{base}{m["href"]}"{dados}><div class="art" style="--h:{hue}"><span class="ltr">{esc(m["exib"][0])}</span>{art}</div><div class="nm"><b>{esc(m["exib"])}</b><small>{pil}</small></div></a>'

def build_group(pasta,paginas,fonte_dir,crumb_nome,crumb_href,on,desc_fmt):
    metas=[]
    os.makedirs(os.path.join(ROOT,pasta),exist_ok=True)
    for i,(sl,nm) in enumerate(paginas):
        texto=open(os.path.join(ROOT,'fonte',fonte_dir,sl+'.scribe.txt'),encoding='utf-8').read()
        prev=paginas[i-1] if i>0 else None; nxt=paginas[i+1] if i<len(paginas)-1 else None
        body,meta=render_page(sl,nm,texto,prev,nxt)
        meta.update(slug=sl,exib=nm,href=f'{pasta}/{sl}.html'); metas.append(meta)
        crumb=f'<div class="crumbs"><a href="../{crumb_href}">{esc(crumb_nome)}</a> / {esc(nm)}</div>'
        if pasta=='racas':
            hb=meta.get('habs',[])
            if hb: extra=''.join(f'<a class="chip a" href="#{i}" data-hp="{esc(p)}">{svg("bow")}{esc(n)}</a>' for n,i,p in hb[:3])
            else: extra=f'<span class="chip x">{svg("circle-dot")}Sem habilidade racial</span>'
            body=body.replace('</div><div class="lead">',extra+'</div><div class="lead">',1) if '<div class="chips">' in body else body
            if not hb: body=body.replace('<div class="pager">','<p class="semhab">Esta raça não tem habilidade racial registrada. Bônus e penalidades estão no topo da página.</p><div class="pager">',1)
            opts=''.join(f'<option value="{a}.html"{" selected" if a==sl else ""}>{esc(b)}</option>' for a,b in paginas)
            ant=f'<a class="rn" href="{prev[0]}.html" aria-label="Raça anterior: {esc(prev[1])}">{svg("arrow-left")}</a>' if prev else ''
            prox=f'<a class="rn" href="{nxt[0]}.html" aria-label="Próxima raça: {esc(nxt[1])}">{svg("arrow-right")}</a>' if nxt else ''
            crumb=f'<div class="crumbrow">{crumb}<div class="rjump">{ant}<label><span>Trocar de raça</span><select class="rj" aria-label="Ir para outra raça">{opts}</select></label>{prox}<a class="rn cmpl" href="../comparar.html">Comparar</a></div></div>'
        out=page('../',f'{nm} · Avalon',crumb+body,on,desc_fmt.format(nm),bg=cena(pasta,sl))
        open(os.path.join(ROOT,pasta,sl+'.html'),'w',encoding='utf-8').write(out)
    return metas

BASE_PATH='/avalonrpg/'   # endereço do site no GitHub Pages (mude se trocar o nome do repositório)


def gerar_busca(paginas_html):
    """Monta assets/busca-index.js: páginas, títulos internos e termos do glossário (funciona abrindo os arquivos direto do computador)."""
    itens=[]
    def limpa(x): return re.sub(r'\s+',' ',_h.unescape(re.sub(r'<[^>]+>','',x))).strip()
    for rel,secao in paginas_html:
        t=open(os.path.join(ROOT,rel),encoding='utf-8').read()
        m=re.search(r'<main>(.*)</main>',t,re.S)
        if not m: continue
        corpo=m.group(1)
        h1=re.search(r'<h1[^>]*>(.*?)</h1>',corpo,re.S)
        titulo_p=limpa(h1.group(1)) if h1 else limpa(re.search(r'<title>(.*?)</title>',t,re.S).group(1)).replace(' · Avalon','')
        itens.append({'t':titulo_p,'s':secao,'u':rel})
        vistos={titulo_p.lower()}
        for h in ([] if rel=='glossario.html' else re.finditer(r'<h([23])([^>]*)>(.*?)</h\1>',corpo,re.S)):
            tx=limpa(h.group(3))
            if not tx or tx.lower() in vistos or tx.lower() in ('índice','positivos','negativos','neutros'): continue
            vistos.add(tx.lower())
            ida=re.search(r'id="([^"]+)"',h.group(2))
            itens.append({'t':tx,'s':f'{secao} › {titulo_p}','u':rel+('#'+ida.group(1) if ida else '')})
    sin={'godling':'deusinho','deusinho':'godling'}
    for it in list(itens):
        tl=it['t'].lower()
        if it['u'].startswith('sistemas/preces') and tl in sin: itens.append({'t':sin[tl].capitalize()+' ('+it['t']+')','s':it['s'],'u':it['u']})
        if it['u'].startswith('sistemas/preces') and tl=='categorias de deuses': itens.append({'t':'Godling (Deusinho)','s':it['s'],'u':it['u']}); itens.append({'t':'Deusinho (Godling)','s':it['s'],'u':it['u']})
    for k,g in GLOSS.items():
        itens.append({'t':'['+g['nome']+']','s':'Glossário · '+g['cat'],'u':'glossario.html#'+g['id'],'d':g['plain'][:140]})
    open(os.path.join(ROOT,'assets','busca-index.js'),'w',encoding='utf-8').write('window.AV_INDEX='+json.dumps(itens,ensure_ascii=False,separators=(',',':'))+';')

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

SITEJS+=r'''
/* Em file:// (abrir o html direto) alguns navegadores não compartilham memória entre arquivos: o estilo e o tema viajam no endereço. */
(function(){
var F=location.protocol==='file:';
function cur(){var D=document.documentElement;return {ui:D.dataset.ui,tema:D.dataset.mode||'auto'}}
function avUrl(h){
 if(!F||!h||/^(https?:|mailto:|data:|javascript:|tel:)/i.test(h)||h.charAt(0)==='#')return h;
 var i=h.indexOf('#'),hash=i<0?'':h.slice(i),b=i<0?h:h.slice(0,i);
 var j=b.indexOf('?'),path=j<0?b:b.slice(0,j),q=j<0?'':b.slice(j+1);
 var parts=q?q.split('&').filter(function(p){return p&&!/^(ui|tema)=/.test(p)}):[];
 var c=cur();parts.push('ui='+c.ui,'tema='+c.tema);
 return path+'?'+parts.join('&')+hash;
}
window.avGo=function(u){location.href=avUrl(u)};
if(!F)return;
function fix(a){var h=a.getAttribute('href');if(h==null)return;var n=avUrl(h);if(n!==h)a.setAttribute('href',n)}
function all(){var l=document.querySelectorAll('a[href]');for(var i=0;i<l.length;i++)fix(l[i])}
all();
['pointerdown','click','keydown','focusin','contextmenu'].forEach(function(t){document.addEventListener(t,function(e){var a=e.target.closest&&e.target.closest('a[href]');if(a)fix(a)},true)});
document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('#estilo,#tema'))setTimeout(all,0)},true);
})();
'''

ORDEM_CAT=['Condições Positivas','Condições Negativas','Condições Especiais','Distâncias e alcance']

SITEJS+=r'''
/* busca no site: Ctrl+K ou / */
(function(){
var idx=window.AV_INDEX||[],base=window.AV_BASE||'';
var btn=document.getElementById('abrir-busca');
function norm(t){return t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'')}
var ov=document.createElement('div');ov.className='bov';ov.hidden=true;
ov.innerHTML='<div class="bbox" role="dialog" aria-modal="true" aria-label="Buscar no site"><div class="bin"><svg class="ic"><use href="#i-search"/></svg><input id="bq" type="search" placeholder="Buscar raça, habilidade, regra ou termo" autocomplete="off" aria-controls="blista"><kbd>Esc</kbd></div><div class="bf" id="bf" role="group" aria-label="Filtrar por área"><button type="button" data-k="" aria-pressed="true">Tudo</button><button type="button" data-k="racas" aria-pressed="false">Raças</button><button type="button" data-k="origens" aria-pressed="false">Origens</button><button type="button" data-k="sistemas" aria-pressed="false">Sistemas</button><button type="button" data-k="mundo" aria-pressed="false">O mundo</button><button type="button" data-k="glossario" aria-pressed="false">Glossário</button><button type="button" data-p="1" aria-pressed="false" title="Mostrar só páginas inteiras, sem seções">Só páginas</button></div><ul id="blista" role="listbox"></ul><p class="bdica"></p></div>';
document.body.appendChild(ov);
var q=ov.querySelector('#bq'),ul=ov.querySelector('#blista'),dica=ov.querySelector('.bdica'),sel=0,res=[],ant=null;
function pontua(it,ts){var t=norm(it.t),s=norm(it.s||''),d=norm(it.d||''),p=0;
 for(var i=0;i<ts.length;i++){var w=ts[i],k=t.indexOf(w);
  if(k===0)p+=6;else if(k>-1)p+=(t.charAt(k-1)===' '||t.charAt(k-1)==='[')?5:3;
  else if(s.indexOf(w)>-1)p+=1.5;else if(d.indexOf(w)>-1)p+=1;else return 0}
 if(it.u.indexOf('#')<0)p+=1;
 return p}
function marca(){[].forEach.call(ul.children,function(li,i){var on=i===sel;li.classList.toggle('on',on);li.setAttribute('aria-selected',on)});var c=ul.children[sel];if(c){q.setAttribute('aria-activedescendant',c.id);c.scrollIntoView({block:'nearest'})}else q.removeAttribute('aria-activedescendant')}
var area='',soPag=false,bf=ov.querySelector('#bf');
function kind(u){return (u.indexOf('racas')===0||u.indexOf('comparar')===0)?'racas':u.indexOf('origens/')===0?'origens':u.indexOf('sistemas/')===0?'sistemas':u.indexOf('mundo/')===0?'mundo':u.indexOf('glossario')===0?'glossario':'outros'}
function render(){
 var v=q.value.trim(),ts=norm(v).split(/\s+/).filter(Boolean),nav=false;
 var pool=idx.filter(function(it){return(!area||kind(it.u)===area)&&(!soPag||it.u.indexOf('#')<0)});
 if(!ts.length){
  if(!area&&!soPag){res=[];ul.innerHTML='';dica.textContent='Digite parte do nome de uma raça, habilidade, regra ou termo, ou escolha um filtro para navegar pela lista.';return}
  nav=true;res=pool.slice().sort(function(a,b){return a.t.localeCompare(b.t,'pt')}).slice(0,80)}
 else res=pool.map(function(it){return [pontua(it,ts),it]}).filter(function(x){return x[0]>0}).sort(function(a,b){return b[0]-a[0]}).slice(0,12).map(function(x){return x[1]});
 sel=0;ul.innerHTML='';
 res.forEach(function(it,i){var li=document.createElement('li');li.id='b'+i;li.setAttribute('role','option');
  var a=document.createElement('a');a.href=base+it.u;var b=document.createElement('b');b.textContent=it.t;var sm=document.createElement('small');sm.textContent=it.s+(it.d?' — '+it.d:'');a.appendChild(b);a.appendChild(sm);li.appendChild(a);ul.appendChild(li)});
 dica.textContent=res.length?(nav?res.length+' resultado'+(res.length>1?'s':'')+' na lista.':''):'Nada encontrado para “'+v+'”'+(area||soPag?' com esse filtro':'')+'.';marca()}
bf.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
 if(b.dataset.p){soPag=!soPag;b.setAttribute('aria-pressed',soPag)}
 else{area=b.dataset.k;[].forEach.call(bf.querySelectorAll('button[data-k]'),function(x){x.setAttribute('aria-pressed',x===b)})}
 render();b.focus()});
function abrir(){ant=document.activeElement;ov.hidden=false;document.body.classList.add('bopen');q.value='';render();q.focus()}
function fechar(){ov.hidden=true;document.body.classList.remove('bopen');if(ant&&ant.focus)ant.focus()}
if(btn)btn.addEventListener('click',abrir);
ov.addEventListener('mousedown',function(e){if(e.target===ov)fechar()});
q.addEventListener('input',render);
document.addEventListener('keydown',function(e){
 if((e.ctrlKey||e.metaKey)&&e.key&&e.key.toLowerCase()==='k'){e.preventDefault();ov.hidden?abrir():fechar();return}
 if(e.key==='/'&&ov.hidden&&!/INPUT|TEXTAREA|SELECT/.test((document.activeElement||{}).tagName||'')){e.preventDefault();abrir();return}
 if(ov.hidden)return;
 if(e.key==='Escape'){fechar()}
 else if(e.key==='ArrowDown'){e.preventDefault();if(res.length){sel=(sel+1)%res.length;marca()}}
 else if(e.key==='ArrowUp'){e.preventDefault();if(res.length){sel=(sel-1+res.length)%res.length;marca()}}
 else if(e.key==='Enter'&&res[sel]){e.preventDefault();avGo(base+res[sel].u)}
 else if(e.key==='Tab'){e.preventDefault();var fs=[q].concat([].slice.call(bf.querySelectorAll('button'))),i=fs.indexOf(document.activeElement);i=e.shiftKey?(i<=0?fs.length-1:i-1):(i+1)%fs.length;fs[i].focus()}});
})();

/* filtro da lista de raças */
(function(){
var L=document.getElementById('rl');if(!L)return;
var cards=[].slice.call(L.querySelectorAll('.unit')),inp=document.getElementById('rf'),fb=document.getElementById('fb'),fz=document.getElementById('fz'),fn=document.getElementById('fn'),fv=document.getElementById('fv');
var bons={},semPen=false;
function norm(t){return t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'')}
function aplicar(){var t=norm(inp.value.trim()),n=0;
 cards.forEach(function(c){var ok=!t||c.dataset.n.indexOf(t)>-1;
  for(var k in bons){if(bons[k]&&(' '+c.dataset.b+' ').indexOf(' '+k+' ')<0)ok=false}
  if(semPen&&c.dataset.p!=='0')ok=false;
  c.hidden=!ok;if(ok)n++});
 var ativo=!!t||semPen||Object.keys(bons).some(function(k){return bons[k]});
 fz.hidden=!ativo;fv.hidden=n>0;fn.textContent=ativo?n+' de '+cards.length+' raças':''}
fb.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
 if(b.id==='fz'){inp.value='';bons={};semPen=false;[].forEach.call(fb.querySelectorAll('button[aria-pressed]'),function(x){x.setAttribute('aria-pressed','false')});aplicar();return}
 var on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);
 if(b.dataset.b)bons[b.dataset.b]=on;else if(b.dataset.p!==undefined)semPen=on;aplicar()});
inp.addEventListener('input',aplicar);
})();
'''

SITEJS+=r'''
'''



SITEJS+=r'''
/* abas nas páginas com seções ou variações (armas, raças com variantes) */
(function(){
var toc=document.querySelector('main nav.toc[aria-label="Variações"]');if(!toc)return;
var box=toc.parentNode,kids=[].slice.call(box.children),groups=[],cur=null;
kids.forEach(function(e){
 if(e===toc||e.classList.contains('pager'))return;
 if(e.matches('section.hero')){cur=[e];groups.push(cur)}else if(cur)cur.push(e);
});
if(groups.length<2)return;
var panes=groups.map(function(g,i){
 var d=document.createElement('div');d.className='vpane';g[0].parentNode.insertBefore(d,g[0]);
 g.forEach(function(e){d.appendChild(e)});d.dataset.k=g[0].id;return d});
var intro=!panes[0].querySelector('.skill');
box.insertBefore(toc,intro?panes[1]:panes[0]);
var links=[].slice.call(toc.querySelectorAll('a'));
var tabs=[];
if(!intro){
 var h=panes[0].querySelector('h1'),a=document.createElement('a');
 a.href='#'+panes[0].dataset.k;a.textContent=h?h.textContent.replace(/\s+/g,' ').trim():'Geral';
 toc.insertBefore(a,toc.querySelector('a'));tabs.push([a,panes[0]]);
}
links.forEach(function(a,i){var p=panes[i+1];if(p)tabs.push([a,p])});
var lab=toc.querySelector('span');if(lab)lab.textContent=intro?'Variações':'Categorias';
toc.classList.add('tabs');toc.setAttribute('role','tablist');
function show(p,foco){
 panes.forEach(function(x){var on=(x===p)||(intro&&x===panes[0]);x.classList.toggle('vhide',!on)});
 tabs.forEach(function(t){var on=t[1]===p;t[0].classList.toggle('on',on);t[0].setAttribute('aria-selected',on?'true':'false');t[0].setAttribute('role','tab')});
}
function porHash(){
 var id=decodeURIComponent((location.hash||'').slice(1)),el=id&&document.getElementById(id);
 if(el){var p=el.closest('.vpane');if(p){show(p===panes[0]&&intro?tabs[0][1]:p);var ir=function(){(el.classList.contains('hero')?toc:el).scrollIntoView()};setTimeout(ir,80);setTimeout(ir,400);return true}}
 return false;
}
tabs.forEach(function(t){t[0].addEventListener('click',function(ev){
 ev.preventDefault();show(t[1]);
 try{history.replaceState(null,'','#'+t[1].dataset.k)}catch(e){}
 var r=toc.getBoundingClientRect();if(r.top<0)toc.scrollIntoView({behavior:'smooth',block:'start'});
})});
if(!porHash())show(tabs[0][1]);
window.addEventListener('hashchange',porHash);
})();
'''

SITEJS+=r'''
/* app: service worker, aviso de versão nova, instalar e imprimir */
(function(){
var base=window.AV_BASE||'',atual=window.AV_VERSAO||'';
var imp=document.getElementById('imprimir');if(imp)imp.addEventListener('click',function(){window.print()});
if(!/^https?:$/.test(location.protocol))return;
if('serviceWorker' in navigator){window.addEventListener('load',function(){navigator.serviceWorker.register(base+'sw.js').catch(function(){})})}
var dp=null,bi=document.getElementById('instalar');
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;if(bi)bi.hidden=false});
if(bi)bi.addEventListener('click',function(){if(!dp)return;dp.prompt();dp.userChoice.then(function(){dp=null;bi.hidden=true})});
window.addEventListener('appinstalled',function(){if(bi)bi.hidden=true});
var av=null;
function aviso(v){
 try{if(sessionStorage.getItem('av-ignorar')===v)return}catch(e){}
 if(av)return;
 av=document.createElement('div');av.className='avviso';av.setAttribute('role','status');
 av.innerHTML='<p><b>Há uma versão nova do site.</b> Atualize para ver as mudanças.</p><div><button type="button" class="btn" id="av-ok">Atualizar agora</button><a class="btn sec" href="'+base+'novidades.html">Ver novidades</a><button type="button" class="btn sec" id="av-no">Depois</button></div>';
 document.body.appendChild(av);
 av.querySelector('#av-ok').addEventListener('click',function(){
  var fim=function(){location.reload()};
  var ps=[];
  if(window.caches)ps.push(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf('avalon-')===0&&k!=='avalon-ext'}).map(function(k){return caches.delete(k)}))}));
  if(navigator.serviceWorker)ps.push(navigator.serviceWorker.getRegistration().then(function(r){return r&&r.update()}));
  Promise.all(ps).then(fim,fim)});
 av.querySelector('#av-no').addEventListener('click',function(){try{sessionStorage.setItem('av-ignorar',v)}catch(e){}av.remove();av=null});
}
function checar(){if(!atual||document.hidden)return;
 fetch(base+'versao.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){if(j&&j.v&&j.v!==atual)aviso(j.v)}).catch(function(){})}
setTimeout(checar,2500);
document.addEventListener('visibilitychange',function(){if(!document.hidden)checar()});
window.addEventListener('online',checar);
setInterval(checar,20*60*1000);
})();
'''


NOVIDADES=[
 ('23/12/2026','Menu embaixo e copiar para o WhatsApp',[
  'No celular, o menu fica embaixo da tela, some ao rolar para baixo e pode ser recolhido. Tema, estilo, tamanho da letra e imprimir ficam no botão de ajustes.',
  'Novo botão para copiar habilidades, raças, origens e prestígios já formatados para o WhatsApp. Nas raças com variações, copia só a variação aberta.',
  'Tamanho da letra ajustável, botão de voltar ao topo, atalho para continuar de onde você parou e botões Anterior e Próxima também no Prestígio.',
  'Acessibilidade: títulos em ordem para leitores de tela, botões maiores para toque e prévia do link no WhatsApp.']),
 ('18/12/2026','Armas Tecnológicas',[
  'Nova aba Armas Tecnológicas, com cinco armas, a regra de dívida do Chapéu e o termo [Tecnológica] no glossário.']),
 ('16/12/2026','Calculadora de CA e HP',[
  'Nova página Calculadora: CA, HP máximo, Stamina e resistência física, com a conta passo a passo.',
  'Ao escolher a raça, vida base, escala de HP e ajustes de Força, Constituição e Destreza já vêm preenchidos.',
  'A CA mostra também o valor ao Defender, somando a perícia de Escudo ou Esquiva.']),
 ('16/12/2026','Aba Prestígio, abas em Armas e raças, ícones de habilidade',[
  'Nova aba Prestígio: regras gerais, classes, classes de prestígio, raças de prestígio e a lista de Ecos com o portador atual.',
  'Armas e raças com variações (Humano, Demônios, Fada, Morto-Vivo e Construtos) agora têm abas. A impressão continua trazendo tudo.',
  'Cada habilidade tem um ícone próprio.',
  'O estilo Retro é o padrão ao abrir o site, o menu cabe em telas de celular pequenas e as imagens ganharam legendas opcionais.']),
 ('16/12/2026','Estilos Glass, Desenho e Folha',[
  'Novo estilo Folha, nos modos claro e escuro.',
  'Novo estilo Desenho, nos modos claro e escuro.',
  'Novo estilo Glass, nos modos claro e escuro.']),
 ('15/12/2026','App, busca com filtros e impressão',[
  'O site pode ser instalado como app e abre sem internet depois da primeira visita.',
  'Quando uma versão nova do site é publicada, aparece um aviso para atualizar.',
  'A busca (Ctrl K) ganhou filtros por área e a opção "Só páginas".',
  'Botão Imprimir, com layout próprio para papel e PDF: fundo branco e sem menus.',
  'Esta página de Novidades.']),
 ('15/12/2026','Estilos Platinum e Astro',[
  'O botão Estilo agora alterna entre Retro, Grimório, Platinum e Astro, cada um nos modos claro, escuro e automático.',
  'Lobisomem com o HP base embaixo do título; títulos de HP padronizados em outras raças.']),
 ('14/12/2026','Criar ficha e novas páginas de Sistemas',[
  'Criar ficha: modelo para copiar, formulário opcional e Pocket Att.',
  'Origens em catálogo, com uma página para cada origem.',
  'Novas páginas em Sistemas: O básico do básico, XP, Atributos, Forja, Loot, Invocações, Pets, Necromancia, Multis, Guilda e Fé.',
  'O estilo e o tema escolhidos continuam valendo ao trocar de página, e o tema pode seguir o sistema do aparelho.',
  'Correções de legibilidade em tabelas, cartões e no caminho no topo das páginas.']),
 ('Versões anteriores','Base do site',[
  '24 raças, incluindo o Duende Polar, regiões do mundo, glossário de condições e comparador de raças.',
  'Dois estilos alternáveis (Retro e Grimório) e fundos animados por seção.'])]

def pagina_novidades():
    sec=''.join(f'<section class="panel nov"><p class="nd">{esc(d)}</p><h2>{esc(t)}</h2><ul>'+''.join(f'<li>{esc(i)}</li>' for i in its)+'</ul></section>' for d,t,its in NOVIDADES)
    inst=('<section class="panel nov"><h2>Instalar o app</h2><ul>'
          '<li><b>Android (Chrome):</b> use o botão <b>Instalar app</b> da barra do site, quando ele aparecer, ou o menu ⋮ e <i>Instalar app</i> / <i>Adicionar à tela inicial</i>.</li>'
          '<li><b>iPhone (Safari):</b> toque em Compartilhar e depois em <i>Adicionar à Tela de Início</i>.</li>'
          '<li><b>Computador (Chrome ou Edge):</b> clique no ícone de instalar na barra de endereço ou use o botão <b>Instalar app</b> do site.</li></ul>'
          '<p>O app confere sozinho se há versão nova: ao abrir, ao voltar para a aba e a cada 20 minutos. Havendo, aparece um aviso com o botão <b>Atualizar agora</b>.</p></section>')
    return ('<div class="ribbon first" role="heading" aria-level="1">Novidades</div>'
            +sec+'<div class="ribbon" id="instalar-app">Instalar o app</div>'+inst+f'<p class="vsite">Versão do site: {VERSAO}</p>')

def pwa(arquivos):
    from PIL import Image
    d=os.path.join(ROOT,'assets','icons');os.makedirs(d,exist_ok=True)
    if not os.path.exists(os.path.join(d,'icon-512.png')):
        src=Image.open(os.path.join(ROOT,'assets','avalon-icone.webp')).convert('RGB')
        def mk(n,size,pad):
            bg=Image.new('RGB',(size,size),(15,26,31));k=int(size*(1-2*pad));im=src.resize((k,k),Image.LANCZOS);bg.paste(im,((size-k)//2,(size-k)//2));bg.save(os.path.join(d,n))
        mk('icon-192.png',192,.06);mk('icon-512.png',512,.06);mk('icon-maskable-512.png',512,.17);mk('apple-touch-icon.png',180,.06)
    man={'name':'Avalon RPG','short_name':'Avalon','description':'Livro de regras do RPG Avalon','lang':'pt-BR','start_url':'./index.html','scope':'./','display':'standalone','background_color':'#0f1a1f','theme_color':'#0f1a1f',
         'icons':[{'src':'assets/icons/icon-192.png','sizes':'192x192','type':'image/png'},{'src':'assets/icons/icon-512.png','sizes':'512x512','type':'image/png'},{'src':'assets/icons/icon-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]}
    open(os.path.join(ROOT,'manifest.webmanifest'),'w',encoding='utf-8').write(json.dumps(man,ensure_ascii=False,indent=1))
    open(os.path.join(ROOT,'versao.json'),'w',encoding='utf-8').write(json.dumps({'v':VERSAO}))
    lista=['./']+['./'+a for a in arquivos]
    sw=SW_TXT.replace('@@V@@',VERSAO).replace('@@LISTA@@',json.dumps(lista,ensure_ascii=False))
    open(os.path.join(ROOT,'sw.js'),'w',encoding='utf-8').write(sw)

def arquivos_do_site():
    out=[]
    for dp,dn,fn in os.walk(ROOT):
        dn[:]=[x for x in dn if x not in ('.git','fonte','node_modules','__pycache__')]
        for f in fn:
            rel=os.path.relpath(os.path.join(dp,f),ROOT).replace(os.sep,'/')
            if rel in ('sw.js','versao.json','build.py','.nojekyll') or rel.endswith(('.zip','.py','.pyc','.txt','.md')): continue
            out.append(rel)
    return sorted(out)

SW_TXT=r"""/* Avalon: service worker. Gerado por build.py (não edite). */
var V='@@V@@',C='avalon-'+V,E='avalon-ext',CORE=@@LISTA@@;
self.addEventListener('install',function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(CORE)}).then(function(){return self.skipWaiting()}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf('avalon-')===0&&k!==C&&k!==E}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}))});
function trim(c){return c.keys().then(function(ks){var n=ks.length-200;return n>0?Promise.all(ks.slice(0,n).map(function(k){return c.delete(k)})):0})}
self.addEventListener('fetch',function(e){
 var r=e.request;if(r.method!=='GET')return;var u=new URL(r.url);
 if(u.origin===location.origin){
  e.respondWith(fetch(r,{cache:'no-cache'}).then(function(res){if(res&&res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match('./404.html')})}));
 }else if(/\.(png|jpe?g|webp|gif|svg|woff2?)(\?|$)/i.test(u.pathname)||u.hostname.indexOf('fonts.g')===0){
  e.respondWith(caches.open(E).then(function(c){return c.match(r).then(function(m){return m||fetch(r).then(function(res){if(res&&(res.ok||res.type==='opaque')){c.put(r,res.clone());trim(c)}return res})})}));
 }
});
"""

def pagina_glossario(paginas):
    uso=collections.defaultdict(list)
    for rel,(nome,href) in paginas.items():
        f=os.path.join(ROOT,'fonte',rel+'.scribe.txt')
        if not os.path.exists(f): continue
        t=re.sub(r'\(https?://[^)]*\)','',open(f,encoding='utf-8').read()); t=re.sub(r'`[^`\n]*`','',t)
        achados={chave(m.group(1)) for m in re.finditer(r'(?<!!)\[([^\]\n]{2,40})\](?!\()',t)}
        for k in achados:
            if k in GLOSS and rel!='sistemas/condicoes': uso[k].append((nome,href))
    cats=collections.OrderedDict()
    for k,g in GLOSS.items(): cats.setdefault(g['cat'],[]).append((k,g))
    ordem=[c for c in ORDEM_CAT if c in cats]+sorted(c for c in cats if c not in ORDEM_CAT and c not in('Específicos de raça',))+[c for c in cats if c=='Específicos de raça']
    corpo=(f'<div class="ribbon first" role="heading" aria-level="1">Glossário</div>'
           '<div class="gbusca"><label for="gbusca">Buscar</label><input id="gbusca" type="search" placeholder="Buscar termo" autocomplete="off"></div>'
           '<p class="gvazio" hidden>Nenhum termo encontrado.</p>')
    for c in ordem:
        its=sorted(cats[c],key=lambda x:x[1]['nome'].lower())
        corpo+=f'<section class="gsec"><h2 class="gcat">{esc(c)}<span>{len(its)}</span></h2><div class="ggrid">'
        for k,g in its:
            us=sorted(set(uso.get(k,[])))
            ush=('<p class="usos"><b>Aparece em:</b> '+', '.join(f'<a href="{h}">{esc(n)}</a>' for n,h in us[:8])+(' …' if len(us)>8 else '')+'</p>') if us else ''
            fonte_h=''
            if g['fonte'] not in('extra','sistemas/condicoes','sistemas/combate') and g['fonte'] in paginas:
                fonte_h=f'<p class="usos"><b>Específico de:</b> <a href="{paginas[g["fonte"]][1]}">{esc(paginas[g["fonte"]][0])}</a></p>'
            q=(g['nome']+' '+g['plain']).lower()
            corpo+=(f'<article class="panel gcard" id="{g["id"]}" data-q="{esc(q)}"><h3><span class="kw">[</span>{esc(g["nome"])}<span class="kw">]</span></h3>'
                    f'<div class="md">{md([g["defin"]])}</div>{fonte_h}{ush}</article>')
        corpo+='</div></section>'
    return corpo


SITEJS+=r'''
(function(){var r=document.querySelector('.rail'),tb=document.querySelector('.toolbar'),s=r&&r.querySelector('.rs');if(!r||!tb||!s||!window.matchMedia)return;
var mq=window.matchMedia('(max-width:900px)'),busca=tb.querySelector('#abrir-busca'),fim=['tema','estilo','tamanho','imprimir','instalar'].map(function(i){return tb.querySelector('#'+i)}).filter(Boolean);
var g=document.createElement('button');g.type='button';g.className='theme ajb';g.id='ajustes-btn';g.setAttribute('aria-label','Ajustes: tema, estilo, tamanho da letra e imprimir');g.setAttribute('aria-expanded','false');g.setAttribute('aria-controls','ajustes');
g.innerHTML='<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h10"/><path d="M18 6h2"/><circle cx="16" cy="6" r="2"/><path d="M4 12h2"/><path d="M10 12h10"/><circle cx="8" cy="12" r="2"/><path d="M4 18h12"/><path d="M20 18h0"/><circle cx="18" cy="18" r="2"/></svg>';
var p=document.createElement('div');p.className='ajustes';p.id='ajustes';p.hidden=true;p.setAttribute('role','group');p.setAttribute('aria-label','Ajustes');
function abre(v){p.hidden=!v;g.setAttribute('aria-expanded',v?'true':'false')}
g.addEventListener('click',function(e){e.stopPropagation();abre(p.hidden)});
document.addEventListener('click',function(e){if(!p.hidden&&!p.contains(e.target))abre(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!p.hidden){abre(false);g.focus()}});
p.addEventListener('click',function(e){var b=e.target.closest('button');if(b&&b.id==='imprimir')abre(false)});
function por(){var m=mq.matches,L=r.querySelector('.rl');
 if(m){document.body.appendChild(p);r.insertBefore(g,L);if(busca)r.insertBefore(busca,g);fim.forEach(function(b){p.appendChild(b)});tb.hidden=true}
 else{abre(false);g.remove();p.remove();tb.hidden=false;if(busca)tb.insertBefore(busca,tb.querySelector('.tbhome').nextSibling);fim.forEach(function(b){tb.appendChild(b)})}
 window.dispatchEvent(new Event('resize'))}
por();if(mq.addEventListener)mq.addEventListener('change',por);else if(mq.addListener)mq.addListener(por);
/* esconde a barra ao descer, mostra ao subir */
var y0=window.scrollY,tk=0,D=document.documentElement;
function sc(){tk=0;if(!mq.matches){D.classList.remove('rail-off');return}var y=window.scrollY,d=y-y0;
 if(Math.abs(d)<8)return;
 var fimPg=window.innerHeight+y>=document.documentElement.scrollHeight-40;
 if(d>0&&y>140&&!fimPg){D.classList.add('rail-off');abre(false)}else if(d<0||fimPg||y<=140)D.classList.remove('rail-off');y0=y}
window.addEventListener('scroll',function(){if(!tk)tk=requestAnimationFrame(sc)},{passive:true});
r.addEventListener('focusin',function(){D.classList.remove('rail-off')});
/* recolher a barra por botão */
var ch=function(d){return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>'};
var x=document.createElement('button');x.type='button';x.className='railx';x.setAttribute('aria-label','Recolher a barra de navegação');x.innerHTML=ch('M6 9l6 6l6-6');
var t=document.createElement('button');t.type='button';t.className='railtab';t.hidden=true;t.setAttribute('aria-label','Mostrar a barra de navegação');t.innerHTML=ch('M6 15l6-6l6 6')+'<span>Menu</span>';
r.appendChild(x);document.body.appendChild(t);
function min(v,salva){D.classList.toggle('rail-min',v);t.hidden=!v;if(v)abre(false);if(salva){try{avSet('barra',v?'min':'')}catch(e){}}}
x.addEventListener('click',function(){min(true,true)});t.addEventListener('click',function(){min(false,true);D.classList.remove('rail-off')});
try{if(avGet('barra')==='min')min(true,false)}catch(e){}
})();
'''

SITEJS+=r'''
(function(){document.addEventListener('click',function(e){var r=e.target.closest&&e.target.closest('.ribbon');if(!r||document.documentElement.getAttribute('data-ui')!=='retro')return;
var u=location.href.split('#')[0];var h=r.id||(r.closest('[id]')||{}).id;if(h)u+='#'+h;
function ok(){var t=document.createElement('div');t.className='ribtoast';t.textContent='Link copiado';t.setAttribute('role','status');r.appendChild(t);setTimeout(function(){t.remove()},1400)}
try{navigator.clipboard.writeText(u).then(ok,function(){})}catch(x){}});
document.querySelectorAll('.ribbon').forEach(function(r){r.setAttribute('title','Copiar link desta seção')})})();
'''

SITEJS+=r'''
(function(){var D=document.documentElement,B=document.body;
/* tamanho da letra */
var FS=[['normal','Normal',0],['grande','Grande',1],['maior','Muito grande',2]];
function fs(){var v=parseInt((window.avGet&&avGet('fs'))||'0',10);return v>=0&&v<3?v:0}
function setfs(v){D.setAttribute('data-fs',v);var b=document.getElementById('tamanho');if(b){var t='Tamanho da letra: '+FS[v][0];b.setAttribute('aria-label',t);b.setAttribute('title',t+'. Clique para trocar');var sp=b.querySelector('span');if(sp)sp.textContent='Letra: '+FS[v][0]}}
setfs(fs());var tb=document.getElementById('tamanho');if(tb)tb.addEventListener('click',function(){var v=(fs()+1)%3;try{avSet('fs',String(v))}catch(e){}setfs(v)});
/* voltar ao topo */
var up=document.createElement('button');up.type='button';up.className='totop';up.hidden=true;up.setAttribute('aria-label','Voltar ao topo');up.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M6 15l6-6l6 6"/></svg>';B.appendChild(up);
var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
up.addEventListener('click',function(){window.scrollTo({top:0,behavior:rm?'auto':'smooth'})});
var tk=0;window.addEventListener('scroll',function(){if(tk)return;tk=setTimeout(function(){tk=0;up.hidden=window.scrollY<700},100)},{passive:true});
/* copiar texto da habilidade (formatado para WhatsApp) */
function limpa(t){return t.replace(/\s+/g,' ').trim()}
function fx(t){return t.replace(/([*_]) ([,.;:!?)\]])/g,'$1$2').replace(/([(\[]) ([*_])/g,'$1$2')}
function wa(n){if(n.nodeType===3)return n.nodeValue.replace(/\s+/g,' ');if(n.nodeType!==1)return '';var t=n.tagName,x='';n.childNodes.forEach(function(c){x+=wa(c)});
if(t==='STRONG'||t==='B'){var q=x.trim();return q?' *'+q+'* ':''}if(t==='EM'||t==='I'){var r=x.trim();return r?' _'+r+'_ ':''}
if(/^H[1-6]$/.test(t)){var hq=x.trim();return hq?'\n\n*'+hq+'*\n':''}if(t==='BR')return '\n';if(t==='LI')return '\n• '+x.trim();if(t==='P'||t==='DIV'||t==='UL'||t==='OL')return '\n\n'+x.trim()+'\n\n';return x}
function textoHab(s){var o=[],h3=s.querySelector('.hd h3'),lv=s.querySelector('.hd .lv'),nm=h3?limpa(h3.firstChild?h3.firstChild.textContent:''):'',ac=h3&&h3.querySelector('.act')?' '+limpa(h3.querySelector('.act').textContent):'';
o.push('*'+nm+'*'+ac);if(lv)o.push('_'+limpa(lv.textContent)+'_');
var tr=[].map.call(s.querySelectorAll('.traits .chip'),function(c){return limpa(c.textContent)}).filter(Boolean);if(tr.length)o.push(tr.join(', '));
var st=[].map.call(s.querySelectorAll('.stats .stat'),function(e){var l=e.querySelector('small'),v=e.querySelector('small')?e.querySelector('small').parentNode.cloneNode(true):null;if(!v)return '';v.querySelector('small').remove();return '*'+limpa(l.textContent)+':* '+limpa(v.textContent)}).filter(Boolean);if(st.length)o.push('\n'+st.join('\n'));
var md=s.querySelectorAll('.md');var corpo='';md.forEach(function(m){corpo+=wa(m)});corpo=corpo.replace(/ *\n */g,'\n').replace(/\n{3,}/g,'\n\n').replace(/ {2,}/g,' ').replace(/\*\s+\*/g,' ').trim();if(corpo)o.push('\n'+corpo);
return fx(o.join('\n').replace(/\n{3,}/g,'\n\n').trim())}
function textoPagina(sc){sc=sc||document.querySelector('main');var h=sc.querySelector('.hero');if(!h)return '';var o=[],nm=h.querySelector('.hname');o.push('*'+limpa(nm?nm.textContent:document.title)+'*');
var ch=[].map.call(h.querySelectorAll('.chips .chip:not([data-hp])'),function(c){return limpa(c.textContent)}).filter(Boolean);if(ch.length)o.push(ch.join(' · '));
var ld=h.querySelector('.lead');if(ld){var l=wa(ld).replace(/ *\n */g,'\n').replace(/\n{3,}/g,'\n\n').trim();if(l)o.push('\n'+l)}
var vis={};sc.querySelectorAll('.col, .prose, .skill[id]').forEach(function(e){
 if(e.classList.contains('skill')){if(vis[e.id])return;vis[e.id]=1;o.push('\n──────────\n'+textoHab(e));return}
 var t=e.querySelector('h2,h3'),b=e.querySelector('.md')||e,c=wa(b).replace(/ *\n */g,'\n').replace(/\n{3,}/g,'\n\n').replace(/ {2,}/g,' ').replace(/\*\s+\*/g,' ').trim();
 var tt=t?limpa(t.textContent):'';if(!c||limpa(c.replace(/[*_]/g,''))===tt)return;if(t)c='*'+tt+'*\n'+c;o.push('\n'+c)});
return fx(o.join('\n').replace(/\n{3,}/g,'\n\n').trim())}
function copia(t,el){function ok(){var k=document.createElement('span');k.className='lktoast';k.textContent='Texto copiado';k.setAttribute('role','status');el.appendChild(k);setTimeout(function(){k.remove()},1400)}
function velho(){var a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy')&&ok()}catch(e){}a.remove()}
try{navigator.clipboard.writeText(t).then(ok,velho)}catch(x){velho()}}
document.querySelectorAll('.skill[id]').forEach(function(s){var h=s.querySelector('.hd h3');if(!h)return;var b=document.createElement('button');b.type='button';b.className='lk';b.setAttribute('aria-label','Copiar o texto desta habilidade para colar no WhatsApp');b.setAttribute('title','Copiar texto para o WhatsApp');
b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg>';
b.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();copia(textoHab(s),b)});h.appendChild(b)});
var tocv=document.querySelector('main nav.toc.tabs'),lbv=tocv&&tocv.querySelector('span')?tocv.querySelector('span').textContent:'';
document.querySelectorAll('main .hero').forEach(function(hero,ix){var hh=hero.querySelector('.ht');if(!hh)return;var pn=hero.closest('.vpane'),sc=pn||document.querySelector('main'),rot='Copiar para o WhatsApp';
 if(pn){var intro=pn===document.querySelector('main .vpane')&&lbv==='Variações';rot=intro?'Copiar introdução':(lbv==='Categorias'?'Copiar esta categoria':'Copiar esta variação')}
 var cb=document.createElement('button');cb.type='button';cb.className='btn cptodo';cb.innerHTML='<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg>'+rot;cb.setAttribute('title',rot+', formatado para o WhatsApp');
 cb.addEventListener('click',function(){copia(textoPagina(sc),cb)});var wr=document.createElement('div');wr.className='cpwrap';wr.appendChild(cb);hh.appendChild(wr)});
/* lembrar onde parei */
try{if(document.querySelector('.tiles')&&document.querySelector('.banner')){var u=avGet&&avGet('ultima');if(u){var p=u.split('|');if(p[0]&&p[1]&&!/^(https?:|\/\/)/.test(p[0])){var a=document.createElement('a');a.className='retomar';a.href=p[0];a.textContent='Continuar em '+p[1];var tl=document.querySelector('.tiles');tl.parentNode.insertBefore(a,tl)}}}
else if(!/404/.test(location.pathname)){var tt=(document.title||'').replace(/\s·\sAvalon$/,'');var root=new URL(window.AV_BASE||'./',location.href).pathname;var path=location.pathname.slice(root.length);
if(tt&&path)avSet('ultima',path+'|'+tt)}}catch(e){}
})();
'''


def niveis_titulo():
    """Evita saltos de nível (h1 -> h3) só na árvore de acessibilidade, sem mexer no visual."""
    import glob
    rx=re.compile(r'<h([1-6])\b([^>]*)>|<div class="ribbon first" role="heading" aria-level="1">')
    for fp in glob.glob(os.path.join(ROOT,'**','*.html'),recursive=True):
        h=open(fp,encoding='utf-8').read(); prev=[0]; mud=[0]
        def f(m):
            if m.group(1) is None:
                prev[0]=1; return m.group(0)
            n=int(m.group(1)); eff=n
            if prev[0] and n-prev[0]>1: eff=prev[0]+1
            prev[0]=eff
            if eff!=n and 'aria-level' not in m.group(2):
                mud[0]+=1; return f'<h{n}{m.group(2)} aria-level="{eff}">'
            return m.group(0)
        h2=rx.sub(f,h)
        if mud[0]: open(fp,'w',encoding='utf-8').write(h2)


def cartoes_og():
    """Gera a imagem de prévia de cada página e aponta o og:image para ela; usa o texto de abertura como descrição."""
    import glob,cartoes,html as _html
    SITE='https://malpingu.github.io'+BASE_PATH
    def tx(x): return re.sub(r'\s+',' ',_html.unescape(re.sub(r'<[^>]+>','',x))).strip()
    for fp in sorted(glob.glob(os.path.join(ROOT,'**','*.html'),recursive=True)):
        rel=os.path.relpath(fp,ROOT).replace(os.sep,'/')
        if rel=='404.html': continue
        h=open(fp,encoding='utf-8').read()
        mt=re.search(r'<title>(.*?)</title>',h); 
        if not mt: continue
        tit=tx(mt.group(1)); tit=re.sub(r'\s·\sAvalon$','',tit)
        m=re.search(r'<h1 class="hname">(.*?)</h1>',h,re.S); nome=tx(m.group(1)) if m else tit
        if rel.startswith('racas/') or rel.startswith('origens/') or rel.startswith('prestigio/') or rel.startswith('mundo/') or rel.startswith('sistemas/'):
            if m and rel.startswith('racas/') and ':' in nome: pass
        pasta=rel.split('/')[0] if '/' in rel else ''
        sec=cartoes.ROT.get(pasta) or ('Raças' if rel in('racas.html','comparar.html') else 'Avalon RPG')
        ch=[tx(c) for c in re.findall(r'<(?:span|a)\s+class="chip(?![^"]*\bgl\b)[^"]*"(?![^>]*data-hp)[^>]*>(.*?)</(?:span|a)>',(re.search(r'<section class="hero".*?</section>',h,re.S) or [''])[0] if re.search(r'<section class="hero".*?</section>',h,re.S) else '',re.S)]
        linha=' · '.join([c for c in ch if c][:4])
        ml=re.search(r'<div class="lead">(.*?)</div>',h,re.S); desc=''
        if ml:
            t=tx(ml.group(1)).strip('"“” ')
            if len(t)>150:
                t=t[:150].rsplit(' ',1)[0].rstrip('.,;: ')+'…'
            t=re.sub(r'^(\[[^\]]+\]\s*)+','',t).strip()
            desc=t
        md=re.search(r'<meta name="description" content="([^"]*)"',h); atual=_html.unescape(md.group(1)) if md else ''
        if not desc and atual and tx(atual)!=tit and not atual.endswith('· Avalon'): desc=atual
        bg=(re.search(r'<body data-bg="(\w)"',h) or [None,'a'])[1]
        slug_='-'.join(rel[:-5].split('/')); jpg=os.path.join(ROOT,'assets','cards',slug_+'.jpg')
        cartoes.gerar(jpg,sec,nome,linha,desc,bg)
        url=SITE+'assets/cards/'+slug_+'.jpg'
        h=re.sub(r'<meta property="og:image" content="[^"]*">','<meta property="og:image" content="'+url+'"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',h)
        h=h.replace('<meta name="twitter:card" content="summary">','<meta name="twitter:card" content="summary_large_image">')
        if desc and (not atual or atual.endswith('· Avalon') or tx(atual)==tit or atual.startswith('[') or atual.startswith('Origem ') or atual.startswith('Raça ')):
            d_=esc(desc)
            h=re.sub(r'(<meta name="description" content=")[^"]*"',lambda x:x.group(1)+d_+'"',h,count=1)
            h=re.sub(r'(<meta property="og:description" content=")[^"]*"',lambda x:x.group(1)+d_+'"',h,count=1)
        open(fp,'w',encoding='utf-8').write(h)

def main():
    carregar_glossario()
    build_sprite(); open(os.path.join(ROOT,'assets','site.js'),'w').write(SITEJS)
    metas=build_group('racas',[(a,b) for a,b in RACAS],'racas','Raças','racas.html','Raças','Raça {} do RPG Avalon')

    import json
    rd={m['slug']:{'nome':m['exib'],'href':f'racas/{m["slug"]}.html','img':m['img'],'chips':[[c,tone(c)] for c in m['chips']],'habs':[[n,i,p] for n,i,p in m.get('habs',[])]} for m in metas}
    open(os.path.join(ROOT,'assets','racas-dados.js'),'w',encoding='utf-8').write('window.AV_RACAS='+json.dumps(rd,ensure_ascii=False)+';')
    def sel(i,pre): return f'<label><span>Raça {i+1}{" (opcional)" if i==2 else ""}</span><select>'+('<option value="">—</option>' if i==2 else '')+''.join(f'<option value="{m["slug"]}"{" selected" if k==pre else ""}>{esc(m["exib"])}</option>' for k,m in enumerate(metas))+'</select></label>'
    comp=('<div class="ribbon first" role="heading" aria-level="1">Comparar raças</div>'
          '<div class="filtro" id="cmp">'+sel(0,0)+sel(1,3)+sel(2,-1)+'</div><div id="cmpout" aria-live="polite"></div><script src="assets/racas-dados.js"></script>')
    open(os.path.join(ROOT,'comparar.html'),'w',encoding='utf-8').write(page('','Comparar raças · Avalon',comp,'Raças','Compare raças de Avalon lado a lado'))
    gerar_calculadora(page)
    atribs=[('for','For'),('des','Des'),('con','Con'),('mag','Mag'),('ego','Ego'),('sor','Sor')]
    barra=('<div class="filtro" role="search"><label class="fbusca"><span>Nome</span><input id="rf" type="search" placeholder="Filtrar por nome" autocomplete="off"></label>'
           '<div class="fbtn" id="fb"><span>Bônus em</span>'+''.join(f'<button type="button" data-b="{a}" aria-pressed="false">{n}</button>' for a,n in atribs)+
           '<span class="sep"></span><button type="button" data-p="0" aria-pressed="false">Sem penalidade</button><button type="button" id="fz" hidden>Limpar</button></div>'
           '<p class="fcount" id="fn" aria-live="polite"></p></div>')
    lista=(f'<div class="ribbon first" role="heading" aria-level="1">Raças de Avalon</div>'+'<p class="more" style="text-align:left;margin:0 0 14px"><a class="btn" href="comparar.html">Comparar raças</a></p>'+barra+
           '<div class="cards" id="rl">'+''.join(unit(m,'',True) for m in metas)+'</div><p class="fvazio" id="fv" hidden>Nenhuma raça combina com esse filtro.</p>')
    open(os.path.join(ROOT,'racas.html'),'w',encoding='utf-8').write(page('','Raças · Avalon',lista,'Raças','Todas as raças de Avalon'))
    totais={}
    origens_res=None
    for k,pasta,nome,ic,desc,pags in SECOES:
        if k=='origens':
            os.makedirs(os.path.join(ROOT,'origens'),exist_ok=True)
            origens_res=build_origens(); ms=[m for _,_,_,mm in origens_res for m in mm]; totais[k]=len(ms)
            for cs,cn,intro,mm in origens_res:
                if intro:
                    corpo,_=render_page(cs,cn,intro,None,None); corpo=corpo.replace('<div class="pager"><span></span><span></span></div>','')
                else: corpo=f'<div class="ribbon first" role="heading" aria-level="1">{esc(cn)}</div>'
                corpo+=f'<div class="ribbon">{len(mm)} origens {esc(cn)}</div><div class="cards">'+''.join(unit(m,'../') for m in mm)+'</div>'
                open(os.path.join(ROOT,'origens',cs+'.html'),'w',encoding='utf-8').write(page('../',f'{cn} · Avalon',f'<div class="crumbs"><a href="index.html">Origens</a> / {esc(cn)}</div>'+corpo,'Origens',f'Origens de poder: {cn}',bg=cena('origens',cs)))
            corpo=f'<div class="ribbon first" role="heading" aria-level="1">{esc(nome)}</div>'
            for cs,cn,intro,mm in origens_res:
                corpo+=f'<h2 class="catn"><a href="{cs}.html">{esc(cn)}</a> <small>{len(mm)} origens</small></h2><div class="cards">'+''.join(unit(m,'../') for m in mm)+'</div>'
            open(os.path.join(ROOT,pasta,'index.html'),'w',encoding='utf-8').write(page('../',f'{nome} · Avalon',corpo,nome,desc,bg=cena(pasta)))
            continue
        ms=build_group(pasta,[(a,b) for a,b,_ in pags],k,nome,f'{pasta}/index.html',nome,'{} · Avalon')
        totais[k]=len(ms)
        if k=='prestigio':
            cl=[m for m in ms if m.get('tipo') not in ('raca','eco','comum')]; cc=[m for m in ms if m.get('tipo')=='comum']; rc=[m for m in ms if m.get('tipo')=='raca']; ec=[m for m in ms if m.get('tipo')=='eco']
            _nc=len(cl)+len(cc)
            totais[k]=f"{_nc} {'classe' if _nc==1 else 'classes'}, {len(rc)} {'raça' if len(rc)==1 else 'raças'}, {len(ec)} {'eco' if len(ec)==1 else 'ecos'}"
            _pg=re.compile(r'<div class="pager">(?:(?!</div>).)*</div>',re.S)
            for m in ms:
                fp=os.path.join(ROOT,pasta,m['slug']+'.html'); t=open(fp,encoding='utf-8').read(); t=_pg.sub('',t)
                if m.get('tipo')=='eco':
                    t=t.replace(f'<a href="../prestigio/index.html">Prestígio</a> / {esc(m["exib"])}',f'<a href="../prestigio/index.html">Prestígio</a> / <a href="eco.html">Usuário de Eco</a> / {esc(m["exib"])}',1)
                if m['slug']=='eco' and ec:
                    t=t.replace('</main>',f'<div class="ribbon" id="ecos">Ecos disponíveis ({len(ec)})</div><div class="cards wide">'+''.join(unit(e,'../') for e in ec)+'</div>'+_portadores(ec)+'</main>',1)
                _gr=cl+cc if m in cl+cc else (rc if m in rc else ec)
                if len(_gr)>1 and m['slug']!='eco':
                    _i=_gr.index(m); _p=_gr[_i-1] if _i>0 else None; _n=_gr[_i+1] if _i<len(_gr)-1 else None
                    _pgr='<div class="pager">'
                    _pgr+=(f'<a class="panel" href="{_p["slug"]}.html"><svg class="ic"><use href="#i-arrow-left"/></svg><span><small>Anterior</small>{esc(_p["exib"])}</span></a>' if _p else '<span></span>')
                    _pgr+=(f'<a class="panel nx" href="{_n["slug"]}.html"><span><small>Próxima</small>{esc(_n["exib"])}</span><svg class="ic"><use href="#i-arrow-right"/></svg></a>' if _n else '<span></span>')
                    t=t.replace('</main>',_pgr+'</main>',1)
                open(fp,'w',encoding='utf-8').write(t)
            regras=('<div class="cols c1"><div class="panel col x"><h2>'+svg('book')+'Regras gerais</h2><div class="md">'
                    '<p>Toda classe ou raça de prestígio tem um <b>nível inicial mínimo</b>, que é a dificuldade da missão para obtê-la e o nível com que o personagem precisa começar para usá-la. Ela fica atrelada ao <b>player</b>, não ao personagem. '
                    'Os bônus de uma raça de prestígio <b>se acumulam</b> com os da raça original, e você tem <b>um slot de raça de prestígio a cada 10 níveis</b>.</p>'
                    '<p><a class="btn" href="../sistemas/multis.html">Ler as regras completas em Multis</a></p></div></div></div>')
            corpo=(f'<div class="ribbon first" role="heading" aria-level="1">{esc(nome)}</div>'+regras+
                   f'<div class="ribbon">Classes ({len(cc)})</div><div class="cards wide">'+''.join(unit(m,'../') for m in cc)+'</div>'
                   f'<div class="ribbon">Classes de prestígio ({len(cl)})</div><div class="cards wide">'+''.join(unit(m,'../') for m in cl)+'</div>'
                   f'<div class="ribbon">Raças de prestígio ({len(rc)})</div>'+(('<div class="cards wide">'+''.join(unit(m,'../') for m in rc)+'</div>') if rc else ''))
            open(os.path.join(ROOT,pasta,'index.html'),'w',encoding='utf-8').write(page('../',f'{nome} · Avalon',corpo,nome,desc,bg=cena(pasta)))
            continue
        corpo=f'<div class="ribbon first" role="heading" aria-level="1">{esc(nome)}</div><div class="cards wide">'+''.join(unit(m,'../') for m in ms)+'</div>'
        open(os.path.join(ROOT,pasta,'index.html'),'w',encoding='utf-8').write(page('../',f'{nome} · Avalon',corpo,nome,desc,bg=cena(pasta)))
    os.makedirs(os.path.join(ROOT,'ficha'),exist_ok=True)
    open(os.path.join(ROOT,'ficha','index.html'),'w',encoding='utf-8').write(page('../','Criar ficha · Avalon',pagina_ficha(),'Criar ficha','Modelo da ficha de personagem de Avalon, com campos explicados e formulário opcional.',bg=cena('ficha')))
    paginas={'racas/'+a:(b,'racas/'+a+'.html') for a,b in RACAS}
    for k,pasta,nome,ic,desc,pags in SECOES:
        for sl,n,_ in pags: paginas[f'{k}/{sl}']=(n,f'{pasta}/{sl}.html')
        if k=='origens':
            for _,_,_,mm in origens_res:
                for m in mm: paginas[f'origens/{m["slug"]}']=(m['exib'],m['href'])
    open(os.path.join(ROOT,'glossario.html'),'w',encoding='utf-8').write(page('','Glossário · Avalon',pagina_glossario(paginas).replace('href="racas/','href="racas/'),'Glossário','Termos de jogo de Avalon explicados'))
    def curto(t,n=96):
        t=re.sub(r'\s+',' ',t).strip()
        return t if len(t)<=n else t[:n].rsplit(' ',1)[0].rstrip(',;:')+'…'
    regs=[n for k,pasta,nome,ic,desc,pags in SECOES if k=='mundo' for _,n,_ in pags if n!='Party']
    leque=''.join(f'<img referrerpolicy="no-referrer" decoding="async" alt="" src="{esc(m["img"])}" onerror="this.remove()">' for m in sorted([x for x in metas if x['img']],key=lambda x:x['img'].lower().split('?')[0].endswith('.gif'))[:5])
    sg=GLOSS.get('SANGRAMENTO')
    decos={
     'Raças':f'<div class="fan">{leque}</div>',
     'Origens':'<div class="mini">'+''.join(f'<i>{esc(n)}</i>' for _,n,_ in SECOES[0][5])+'</div>',
     'Sistemas':'<div class="mini acts"><i><span>◆</span> ação</i><i><span>↺</span> reação</i><i><span>◇</span> ação livre</i></div>',
     'O mundo':'<div class="mini">'+''.join(f'<i>{esc(r)}</i>' for r in regs[:3])+(f'<i>+{len(regs)-3}</i>' if len(regs)>3 else '')+'</div>',
     'Glossário':(f'<div class="amostra"><b>[{esc(sg["nome"])}]</b> {esc(curto(sg["plain"]))}</div>' if sg else ''),
    }
    tiles=[('check','Criar ficha','Modelo para copiar, campos explicados e formulário que monta a ficha.','modelo + formulário','ficha/index.html'),
           ('calculator','Calculadora','Calcule CA, vida, stamina e resistência física com o passo a passo.','CA e HP','calculadora.html'),
           ('helmet','Raças','Vinte e três povos, de humanos a slimes.',f'{len(metas)} raças','racas.html')]
    for k,pasta,nome,ic,desc,pags in SECOES:
        if k=='prestigio': continue
        tiles.append((ic,nome,desc,(f'{totais[k]} origens' if k=='origens' else f'{len(pags)} páginas'),pasta+'/index.html'))
    tiles.append(('book','Glossário','Condições, distâncias e outros termos explicados.',f'{len(GLOSS)} termos','glossario.html'))
    for k,pasta,nome,ic,desc,pags in SECOES:
        if k=='prestigio': tiles.append((ic,nome,desc,totais[k],pasta+'/index.html'))
    tiles.append(('bell','Novidades','O que mudou no site e como instalar o app no celular.','versão '+VERSAO,'novidades.html'))
    tl=''.join(f'<a class="panel tile" href="{h}"><div class="m" data-i="{i}">{svg(i)}</div><h3>{t}</h3><p>{d}</p>{decos.get(t,"")}<b>{c}</b></a>' for i,t,d,c,h in tiles)
    home=(f'<div class="banner"><div><h1>AVALON</h1><blockquote>“O Nexus se partiu. E com ele, a ilusão de que os mundos eram separados.”</blockquote><p>Há noventa anos, a quebra do Nexus distorceu o tempo e o espaço, misturando mundos inteiros. Reinos em ruínas se fundiram para sobreviver, e foi nesse equilíbrio frágil que os demônios voltaram, agora sob um conselho de alto grau, tomando terras e devorando o que restou da ordem. As nações mais poderosas fundaram a Guilda, última linha de defesa contra a extinção.</p></div>'
          f'<img class="big" src="assets/avalon-icone.webp" alt="Ícone de Avalon"></div><div class="tiles">{tl}</div>'
          f'<div class="ribbon">Raças do Nexus</div><div class="cards">'+''.join(unit(m) for m in metas[:10])+'</div>'
          f'<p class="more"><a class="btn" href="racas.html">Ver as {len(metas)} raças</a></p>')
    open(os.path.join(ROOT,'index.html'),'w',encoding='utf-8').write(page('','Avalon',home,None,'Livro de regras do RPG Avalon'))
    open(os.path.join(ROOT,'novidades.html'),'w',encoding='utf-8').write(page('','Novidades · Avalon',pagina_novidades(),'Novidades','O que mudou no site de Avalon e como instalar o app','f'))
    open(os.path.join(ROOT,'.nojekyll'),'w').write('')
    # página 404 amigável (o GitHub Pages usa o arquivo 404.html na raiz)
    c404=('<div class="banner"><div><h1>404</h1><p>Esta página não existe ou mudou de lugar. Volte ao início ou escolha uma seção no menu.</p>'
          f'<p class="more" style="text-align:left"><a class="btn" href="{BASE_PATH}index.html">Ir para o início</a></p></div></div>')
    open(os.path.join(ROOT,'404.html'),'w',encoding='utf-8').write(page(BASE_PATH,'Página não encontrada · Avalon',c404,None,'',bg='b'))
    ph=[('index.html','Início'),('racas.html','Raças'),('comparar.html','Raças'),('calculadora.html','Calculadora')]+[(f'racas/{a}.html','Raças') for a,_ in RACAS]+[('ficha/index.html','Criar ficha'),('glossario.html','Glossário'),('novidades.html','Novidades')]
    for k,pasta,nome,ic,desc,pags in SECOES:
        ph.append((f'{pasta}/index.html',nome)); ph+=[(f'{pasta}/{sl}.html',nome) for sl,_,_ in pags]
        if k=='origens': ph+=[(m['href'],nome) for _,_,_,mm in origens_res for m in mm]
    gerar_busca(ph)
    niveis_titulo()
    cartoes_og()
    pwa([])
    verificar_links()
    pwa(arquivos_do_site())
    print('ok',len(metas),'raças',totais)
def _slug(t):
    import unicodedata
    t=unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',t).strip('-')
def _ancora(pagina_html,nome):
    """Acha o id real do título (o build acrescenta -N) para linkar direto na seção."""
    h=open(os.path.join(ROOT,pagina_html),encoding='utf-8').read()
    m=re.search(r'id="('+re.escape(_slug(nome))+r'(?:-\d+)?)"',h)
    return m.group(1) if m else ''
ORIGEM_CATS=[('sobrenatural','Sobrenatural'),('artefatos','Artefato'),('tecnologia','Tecnologia'),('mundano','Mundano')]
def _serializa(blocos):
    out=[]
    for k,n,l in blocos:
        out.append(f'{n} (\n'+'\n'.join(l)+'\n)\n' if k=='bloco' else '\n'.join(l)+'\n')
    return '\n'.join(out)
_DIV=[]
def dividir_origens():
    """Cada arquivo de origens vira várias origens: uma nova começa em todo bloco head cujo título é de nível 2 (##)."""
    if _DIV: return _DIV
    vistos=set()
    for cs,cn in ORIGEM_CATS:
        blocos=parse(open(os.path.join(ROOT,'fonte','origens',cs+'.scribe.txt'),encoding='utf-8').read())
        intro=[];orig=[];cur=None
        for b in blocos:
            k,n,l=b
            if k=='bloco' and n in ('title','watermark'): continue
            if k=='bloco' and n=='head':
                fl=next((x.strip() for x in l if x.strip()),'')
                if re.match(r'^##(?!#)',fl):
                    cur=[titulo(re.sub(r'^##\s*','',fl)),[b]]; orig.append(cur); continue
            (cur[1] if cur else intro).append(b)
        lista=[]
        for nome,bl in orig:
            sl=slug(nome); assert sl not in vistos,'origem repetida: '+sl; vistos.add(sl)
            lista.append((sl,nome,_serializa(bl)))
        _DIV.append((cs,cn,_serializa(intro) if intro else '',lista))
    return _DIV
def origens_do_site():
    return [(cn,f'../origens/{cs}.html',[(nm,f'../origens/{sl}.html') for sl,nm,_ in lista]) for cs,cn,_,lista in dividir_origens()]
def build_origens():
    res=[]
    for cs,cn,intro,orig in dividir_origens():
        pag=[(sl,nm) for sl,nm,_ in orig]; metas=[]
        for i,(sl,nm,txt) in enumerate(orig):
            prev=pag[i-1] if i>0 else None; nxt=pag[i+1] if i<len(pag)-1 else None
            body,meta=render_page(sl,nm,txt,prev,nxt)
            hb=meta.get('habs',[]); reqs=list(meta['chips'])
            meta.update(slug=sl,exib=nm,href=f'origens/{sl}.html',cat=cn,catslug=cs,nhab=len(hb))
            rq=re.search(r'^#{3,4}\s*(Requisitos?:[^\n]+)',txt,re.M)
            if rq and not reqs: reqs=[rq.group(1).strip()]
            meta['chips']=reqs or ([f'{len(hb)} habilidade'+('s' if len(hb)!=1 else '')] if hb else [])
            metas.append(meta)
            chip=f'<a class="chip x" href="{cs}.html">{svg("wand")}{esc(cn)}</a>'
            if '<div class="chips">' in body: body=body.replace('</div><div class="lead">',chip+'</div><div class="lead">',1)
            crumb=f'<div class="crumbs"><a href="index.html">Origens</a> / <a href="{cs}.html">{esc(cn)}</a> / {esc(nm)}</div>'
            BG_PAG[('origens',sl)]=BG_PAG[('origens',cs)]
            open(os.path.join(ROOT,'origens',sl+'.html'),'w',encoding='utf-8').write(page('../',f'{nm} · Avalon',crumb+body,'Origens',f'Origem {nm} do RPG Avalon',bg=cena('origens',sl)))
        res.append((cs,cn,intro,metas))
    return res

DICAS=[
 ('Nome','O nome próprio ou apelido do seu personagem.',None),
 ('Idade','Não tem mínimo ou máximo de idade, desde que seja condizente com a sua raça e ADULTO.',None),
 ('Região de Origem','De qual região do Nexus o personagem vem.','../mundo/index.html'),
 ('Raça','Gera um bônus dependente da escolha da raça.','../racas.html'),
 ('Origem','Escolha uma das opções de origem de poder (lista abaixo).','../origens/index.html'),
 ('História','Algumas origens podem demandar uma história para fornecer um item ou similar. Veja se é o seu caso.',None),
 ('Habilidades','Crie até 3 habilidades, ativas e ou passivas, ligadas à sua Origem de Poder. Cada uma tem nome, custo e efeito. Em Habilidade de Origem, escolha uma das opções da sua origem de poder.',None),
 ('Atributos','30 pontos iniciais. Não pode negativar nem zerar atributos.','../sistemas/atributos.html'),
 ('Perícias','Número de perícias iniciais: 5 + o Ego inicial do personagem.','../sistemas/modificadores.html#@@PER@@'),
 ('Itens iniciais','Três opções de itens para começar.',None),
]
POCKET_ATT='''꒷꒦꒷꒦꒷꒦꒷꒦꒷꒦꒷
> Pocket Att 𐔌՞. .՞𐦯
────────────
*ఌ︎。* Nome: 
*ఌ︎。* Raça:
*ఌ︎。* Origem:
────────────
*ఌ︎。* Créditos: 
*ఌ︎。* XP: 
*ఌ︎。* Level: 
*ఌ︎。* Atributos: 
For:
Dex: 
Mag: 
Con: 
Ego: 
Sor: 
╰┈➤Total: 
────────────
*ఌ︎。* `Perícias:`
────────────
*ఌ︎。* `Itens Equipados:`
* Capacete:
* Peitoral:
* Manoplas:
* Perneiras:
* Arma 1:
* Arma 2:
* Sub-Arma:
* Acessório 1:
* Acessório 2:
* Acessório 3:

*ఌ︎。* `Equipamento:`
* 
*ఌ︎。* `Forja:`
* 
*ఌ︎。* `Alquimia:`
* 
*ఌ︎。* `Tralha:`
* 
*ఌ︎。* `Habilidades:`

・┆✦ʚ♡ɞ✦┆・ᝰ.ᐟ'''

def _dados_calc():
    """Lê vida base e ajustes de Con/Des das raças direto das fontes."""
    out=[]
    mp={'for':'for','força':'for','forca':'for','con':'con','constituição':'con','constituicao':'con','des':'des','dex':'des','destreza':'des'}
    for f in sorted(glob.glob(os.path.join(ROOT,'fonte','racas','*.scribe.txt'))):
        L=open(f,encoding='utf-8').read().split('\n')
        for i,l in enumerate(L):
            m=re.match(r'^#{1,3}\s*(.+?)\s*[-—–]\s*(\d+)\s*HP(?:\s*Base)?\s*$',l)
            if not m: continue
            nome=m.group(1).strip().rstrip(':')
            nome=re.sub(r'^(HUMANO)\s+variante:',r'Humano variante:',nome,flags=re.I)
            nome=nome.replace('HUMANO:','Humano:').replace('HUMANO Variante:','Humano variante:')
            nome=titulo(nome) if nome.isupper() else nome
            aj={'for':0,'con':0,'des':0}
            for j in range(i+1,min(i+4,len(L))):
                s=L[j].strip()
                m2=re.match(r'^#{1,3}\s*([+-])',s)
                if not m2: break
                sinal=1 if m2.group(1)=='+' else -1
                corpo=re.sub(r'^#+\s*','',s)
                partes=re.split(r'(?<![\d+-])(?=[+-]?\d+%)',corpo)
                for p_ in partes:
                    mm=re.match(r'([+-]?)(\d+)%\s*(?:em\s+)?(.*)$',p_.strip())
                    if not mm: continue
                    sg=-1 if mm.group(1)=='-' else (1 if mm.group(1)=='+' else sinal)
                    for w in re.split(r',| e ',mm.group(3)):
                        k=mp.get(w.strip().lower().rstrip('*'))
                        if k: aj[k]=sg*int(mm.group(2))
            out.append({'n':nome,'hp':int(m.group(2)),'for':aj['for'],'con':aj['con'],'des':aj['des'],'esc':20 if re.search('gigante',nome,re.I) else 10})
    return out

def gerar_calculadora(page):
    import json
    dados=_dados_calc()
    js=('window.AV_CALC='+json.dumps(dados,ensure_ascii=False)+';\n'+CALCJS)
    open(os.path.join(ROOT,'assets','calculadora.js'),'w',encoding='utf-8').write(js)
    def num(i,rot,v,mn,mx,dica=''):
        return f'<label><span>{rot}</span><input id="{i}" type="number" inputmode="numeric" min="{mn}" max="{mx}" value="{v}">{("<small>"+dica+"</small>") if dica else ""}</label>'
    per=''.join(f'<option value="{v}">{n}</option>' for n,v in [('Sem treino (+0)',0),('Treinado (+2)',2),('Expert (+4)',4),('Mestre (+6)',6),('Lendário (+8)',8)])
    def sel(i,rot,ops,extra=''): return f'<label><span>{rot}</span><select id="{i}">{ops}</select>{extra}</label>'
    atr=lambda *a: ''.join(f'<option value="{k}">{n}</option>' for k,n in a)
    racas=''.join(f'<option value="{k}">{esc(d["n"])} ({d["hp"]} HP)</option>' for k,d in enumerate(dados))
    corpo=('<div class="ribbon first" role="heading" aria-level="1">Calculadora de CA e HP</div>'
      '<p class="lead2">Fórmulas em <a href="sistemas/combate.html">Combate</a> e <a href="sistemas/atributos.html">Atributos</a>.</p>'
      '<div class="calc"><div class="filtro" id="cin">'
      f'<label><span>Raça</span><select id="c-raca"><option value="">Outra / digitar à mão</option>{racas}</select></label>'
      +num('c-nivel','Nível',1,1,100)
      +num('c-hpb','HP base da raça',50,0,999)
      +num('c-for','Força (pontos)',0,0,9999)+num('c-forp','Ajuste racial em For (%)',0,-100,500,'Preenchido pela raça; zere se não quiser aplicar.')
      +num('c-con','Constituição (pontos)',0,0,9999)+num('c-conp','Ajuste racial em Con (%)',0,-100,500)
      +num('c-des','Destreza (pontos)',0,0,9999)+num('c-desp','Ajuste racial em Des (%)',0,-100,500)
      +sel('c-arm','Perícia Armadura',per)+sel('c-arma','Atributo da Armadura',atr(('con','Constituição'),('for','Força')))
      +sel('c-esc','Perícia Escudo ou Esquiva',per)+sel('c-esca','Atributo do Escudo ou Esquiva',atr(('des','Destreza'),('con','Constituição'),('for','Força')))
      +sel('c-def','Usando a ação Defender?','<option value="1">Sim</option><option value="0">Não</option>','<small>O bônus de Escudo ou Esquiva só entra ao usar a ação.</small>')
      +num('c-defx','Bônus extra ao Defender',0,-99,99,'Gigantes têm +2 adicionais.')
      +num('c-ca-x','Outros bônus de CA',0,-99,999)
      +num('c-esch','Escala de HP',10,1,999,'Vida por ponto de Con. Padrão 10; efeitos podem aumentar.')
      +num('c-escs','Escala de Stamina',10,1,999)
      +num('c-hp-x','Outros bônus de HP',0,-9999,99999)
      +'</div><div class="cres" aria-live="polite"><div class="cbig"><div><small>CA</small><b id="r-ca">–</b><i id="r-cad"></i></div>'
       '<div><small>HP máximo</small><b id="r-hp">–</b><i id="r-hpd"></i></div></div>'
       '<table class="cmpt" id="r-tab"><tbody></tbody></table>'
       '<p class="cnota">Os ajustes raciais são aplicados sobre os pontos do atributo e o resultado é arredondado para baixo; o bônus de atributo é +1 a cada 10 pontos. Confira com o seu narrador se a sua mesa usa outra regra.</p></div></div>'
      '<script src="assets/calculadora.js"></script>')
    open(os.path.join(ROOT,'calculadora.html'),'w',encoding='utf-8').write(page('','Calculadora de CA e HP · Avalon',corpo,'Calculadora','Calcule CA e vida do seu personagem de Avalon com o passo a passo.'))

CALCJS=r"""(function(){
var D=window.AV_CALC||[],$=function(i){return document.getElementById(i)};
function n(i){var v=parseFloat($(i).value);return isFinite(v)?v:0}
function ap(pts,p){return Math.floor(pts*(1+p/100))}
function mu(p){return (1+p/100).toFixed(2).replace('.',',')}
function linha(a,b,c){return '<tr><th>'+a+'</th><td>'+b+'</td><td>'+(c||'')+'</td></tr>'}
var NOME={'for':'Força','con':'Constituição','des':'Destreza'};
function calc(){
 var ef={'for':ap(n('c-for'),n('c-forp')),con:ap(n('c-con'),n('c-conp')),des:ap(n('c-des'),n('c-desp'))};
 var niv=n('c-nivel'),aa=$('c-arma').value,ae=$('c-esca').value;
 var ma=Math.floor(ef[aa]/10),me=Math.floor(ef[ae]/10),pa=n('c-arm'),pe=n('c-esc');
 var ox=n('c-ca-x'),nd=n('c-def');
 var ca=10+niv+pa+ma+ox,esc=pe+me,dx=n('c-defx'),cad=ca+esc+dx;
 var conB=ef.con,eh=n('c-esch'),es=n('c-escs');
 var hp=n('c-hpb')+conB*eh+n('c-hp-x');
 $('r-ca').textContent=ca;$('r-cad').textContent=nd?('ao Defender: '+cad):'';
 $('r-hp').textContent=hp;
 function ef_(k){var pts=n('c-'+k),p=n('c-'+k+'p');return NOME[k]+' '+pts+(p?' × '+mu(p)+' = '+ef[k]:'')}
 var h=linha('Base','10')+linha('Nível','+'+niv);
 h+=linha('Perícia Armadura','+'+pa);
 h+=linha('Bônus de '+NOME[aa],'+'+ma,ef_(aa)+' ÷ 10');
 if(ox)h+=linha('Outros (CA)',(ox>0?'+':'')+ox);
 h+=linha('<b>CA</b>','<b>'+ca+'</b>');
 if(nd){
  h+=linha('Perícia Escudo ou Esquiva','+'+pe);
  h+=linha('Bônus de '+NOME[ae],'+'+me,ef_(ae)+' ÷ 10');
  if(dx)h+=linha('Bônus extra ao Defender',(dx>0?'+':'')+dx);
  h+=linha('<b>CA ao Defender</b>','<b>'+cad+'</b>');
 }
 h+=linha('HP base da raça',n('c-hpb'));
 h+=linha('Con efetiva',conB,ef_('con'));
 h+=linha('Vida da Con','+'+(conB*eh),conB+' × escala '+eh);
 if(n('c-hp-x'))h+=linha('Outros (HP)',(n('c-hp-x')>0?'+':'')+n('c-hp-x'));
 h+=linha('<b>HP máximo</b>','<b>'+hp+'</b>');
 h+=linha('Stamina máxima',conB*es,conB+' × escala '+es);
 h+=linha('Resistência física',conB*2,conB+' × 2');
 $('r-tab').querySelector('tbody').innerHTML=h;
}
$('c-raca').addEventListener('change',function(){var d=D[this.value];if(d){$('c-hpb').value=d.hp;$('c-forp').value=d['for'];$('c-conp').value=d.con;$('c-desp').value=d.des;$('c-esch').value=d.esc;$('c-escs').value=d.esc;$('c-defx').value=/gigante/i.test(d.n)?2:0}calc()});
document.getElementById('cin').addEventListener('input',calc);document.getElementById('cin').addEventListener('change',calc);calc();
})();"""

def pagina_ficha():
    regs=[n for k,pasta,nome,ic,desc,pags in SECOES if k=='mundo' for _,n,_ in pags if n!='Party']
    orig=origens_do_site()
    dados={'regioes':regs,'racas':[n for _,n in RACAS],'origens':[{'cat':c,'itens':[n for n,_ in it]} for c,_,it in orig]}
    per=_ancora('sistemas/modificadores.html','Perícias e Trabalho')
    dicas=''
    for t,d,h in DICAS:
        h=h.replace('@@PER@@',per) if h else h
        link=f' <a href="{h}">Ver página</a>' if h else ''
        dicas+=f'<div class="fxd"><dt>{esc(t)}</dt><dd>{esc(d)}{link}</dd></div>'
    cats=''.join(f'<div class="fxo"><h3><a href="{u}">{esc(c)}</a></h3><ul>'+''.join(f'<li><a href="{h}">{esc(n)}</a></li>' for n,h in it)+'</ul></div>' for c,u,it in orig)
    return (f'<div class="ribbon first" role="heading" aria-level="1">Criar ficha</div>'
      ''
      '<div class="fx"><section class="panel fxm" aria-labelledby="fx-h"><h2 id="fx-h">Modelo da ficha</h2>'
      '<div class="bar"><button class="btn" type="button" id="fx-copiar">Copiar ficha</button><button class="btn sec" type="button" id="fx-limpar">Limpar</button><span class="st" id="fx-st" role="status" aria-live="polite"></span></div>'
      '<pre id="fx-texto" tabindex="0" aria-label="Texto da ficha"></pre></section>'
      '<section class="panel fxf" aria-labelledby="fx-h2"><h2 id="fx-h2">Preencher aqui</h2><p class="st">Opcional. O modelo ao lado acompanha o que você digita.</p>'
      '<details id="fx-form"><summary>Abrir formulário</summary><div id="fx-campos"></div></details></section></div>'
      '<div class="ribbon">Ficha de atualização (Pocket Att)</div>'
      '<section class="panel fxm2" aria-labelledby="pa-h"><h2 id="pa-h">Pocket Att</h2><div class="bar"><button class="btn" type="button" id="pa-copiar">Copiar Pocket Att</button><span class="st" id="pa-st" role="status" aria-live="polite"></span></div><pre id="pa-texto" tabindex="0" aria-label="Texto da Pocket Att">'+esc(POCKET_ATT)+'</pre></section>'
      '<div class="ribbon">O que cada campo pede</div><div class="panel"><dl class="fxdl">'+dicas+'</dl></div>'
      '<div class="ribbon">Origens de poder</div><div class="fxog">'+cats+'</div>'
      '<script type="application/json" id="fx-data">'+json.dumps(dados,ensure_ascii=False)+'</script><script src="../assets/ficha.js"></script>')


main()
