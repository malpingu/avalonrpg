# Gera uma imagem de prévia (1200x630) para cada página, usada no cartão de link do WhatsApp.
import os,re,random,html as _h
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.dirname(os.path.abspath(__file__))
PIX=os.path.join(ROOT,'assets','ui','avalon-pixel.ttf')
IB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; IR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
COR={'a':(47,111,176),'b':(122,79,176),'c':(31,181,201),'e':(217,113,43),'f':(47,181,154)}
ROT={'racas':'Raças','origens':'Origens','sistemas':'Sistemas','mundo':'O mundo','prestigio':'Prestígio','ficha':'Criar ficha'}
def _mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
def _quebra(d,txt,fonte,larg,max_l):
    pal=txt.split(); ls=[]; cur=''
    for p in pal:
        t=(cur+' '+p).strip()
        if d.textlength(t,font=fonte)<=larg: cur=t
        else:
            if cur: ls.append(cur)
            cur=p
    if cur: ls.append(cur)
    if len(ls)>max_l:
        ls=ls[:max_l]; u=ls[-1]
        while d.textlength(u+'…',font=fonte)>larg and ' ' in u: u=u.rsplit(' ',1)[0]
        ls[-1]=u.rstrip('.,;: ')+'…'
    return ls
def gerar(destino,secao,titulo,linha,desc,bg):
    W,H=1200,630; base=(15,26,31); ac=COR.get(bg,COR['a']); claro=_mix(ac,(255,255,255),.55)
    im=Image.new('RGB',(W,H),base); d=ImageDraw.Draw(im)
    for y in range(H):
        d.line([(0,y),(W,y)],fill=_mix(_mix(ac,base,.55),base,y/H))
    rnd=random.Random(titulo)
    for _ in range(46):
        x=rnd.randrange(0,W//8)*8; y=rnd.randrange(0,H//8)*8; s=rnd.choice((8,8,16))
        if x>400 and 80<y<560: continue
        d.rectangle([x,y,x+s-1,y+s-1],fill=_mix(ac,(255,255,255),rnd.uniform(.15,.5)) if rnd.random()<.5 else _mix(ac,base,.7))
    d.rectangle([16,16,W-17,H-17],outline=claro,width=8); d.rectangle([32,32,W-33,H-33],outline=base,width=4)
    ic=Image.open(os.path.join(ROOT,'assets','avalon-icone.webp')).convert('RGBA').resize((300,300),Image.LANCZOS)
    m=Image.new('L',(300,300),0); ImageDraw.Draw(m).ellipse([0,0,299,299],fill=255)
    d.ellipse([62,162,378,478],fill=claro); d.ellipse([70,170,370,470],fill=base)
    im.paste(ic,(70,170),m)
    x0=430; L=W-x0-70
    fs=ImageFont.truetype(IB,32); d.text((x0,92),secao.upper(),font=fs,fill=claro)
    for tam in range(88,47,-4):
        ft=ImageFont.truetype(PIX,tam); ls=_quebra(d,titulo,ft,L,2)
        if not ls[-1].endswith('…') and all(d.textlength(l,font=ft)<=L for l in ls): break
    y=148
    for l in ls:
        d.text((x0+4,y+4),l,font=ft,fill=(0,0,0)); d.text((x0,y),l,font=ft,fill=(255,255,255)); y+=int(tam*1.12)
    y+=30
    if linha:
        fl=ImageFont.truetype(IB,28)
        for l in _quebra(d,linha,fl,L,2): d.text((x0,y),l,font=fl,fill=claro); y+=40
        y+=8
    if desc:
        fd=ImageFont.truetype(IR,30)
        for l in _quebra(d,desc,fd,L,max(1,min(3,(H-y-90)//42))): d.text((x0,y),l,font=fd,fill=(214,226,255)); y+=42
    fr=ImageFont.truetype(IB,24); d.text((x0,H-76),'Avalon RPG',font=fr,fill=claro)
    os.makedirs(os.path.dirname(destino),exist_ok=True); im.save(destino,'JPEG',quality=86,optimize=True,progressive=False)
