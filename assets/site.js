(function(){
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


/* mancha de tinta: campo de ruído (fBm com distorção de domínio) + distância; revela onde campo < progresso */
function inkField(cx,cy){
var S=Math.max(2,Math.ceil(innerWidth/340)),W=Math.ceil(innerWidth/S),H=Math.ceil(innerHeight/S),seed=Math.random()*1000;
function h(i,j){var n=Math.sin(i*127.1+j*311.7+seed)*43758.5453;return n-Math.floor(n)}
function vn(x,y){var i=Math.floor(x),j=Math.floor(y),fx=x-i,fy=y-j,ux=fx*fx*(3-2*fx),uy=fy*fy*(3-2*fy);
return h(i,j)*(1-ux)*(1-uy)+h(i+1,j)*ux*(1-uy)+h(i,j+1)*(1-ux)*uy+h(i+1,j+1)*ux*uy}
function fbm(x,y,o){var s=0,a=.5,f=1,n=0;for(var k=0;k<o;k++){s+=a*vn(x*f,y*f);n+=a;a*=.5;f*=2.03;x+=17.3;y+=9.1}return s/n}
var F=new Float32Array(W*H),mn=9,mx=-9,R=Math.hypot(Math.max(cx,innerWidth-cx),Math.max(cy,innerHeight-cy)),m=Math.max(innerWidth,innerHeight),i,j;
for(j=0;j<H;j++)for(i=0;i<W;i++){var px=i*S,py=j*S,d=Math.hypot(px-cx,py-cy)/R,nx=px/m*3.2,ny=py/m*3.2;
var wx=fbm(nx+5.2,ny+1.3,3),wy=fbm(nx+8.1,ny+3.7,3),n=fbm(nx+3.2*wx,ny+3.2*wy,5),g=fbm(nx*7,ny*7,3);
var v=.5*d+.62*(n-.5)+.16*(g-.5);F[j*W+i]=v;if(v<mn)mn=v;if(v>mx)mx=v}
var cv=document.createElement('canvas');cv.width=W;cv.height=H;var cx2=cv.getContext('2d'),im=cx2.createImageData(W,H),dt=im.data,k;
for(k=0;k<W*H;k++){dt[k*4]=dt[k*4+1]=dt[k*4+2]=0}
function wr(p,d){var w=.018;for(var k=0;k<W*H;k++){var a=(p-F[k])/w;a=a<0?0:a>1?1:a;d[k*4+3]=a*a*(3-2*a)*255}}
function frame(p){wr(p,dt);cx2.putImageData(im,0,0);return cv.toDataURL()}
return {frame:frame,wr:wr,W:W,H:H,p0:mn-.04,p1:mx+.04}}
var b=document.getElementById('tema');
if(b){var u=b.querySelector('use');var base=u.getAttribute('href').split('#')[0];
function sys(){return matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}
function ax(){var D=document.documentElement,m=D.dataset.mode||'auto';u.setAttribute('href',base+'#i-'+(m==='auto'?'palette':m==='dark'?'moon':'sun'));var t='Tema: '+(m==='auto'?'automático':m==='dark'?'escuro':'claro');b.querySelector('span').textContent=t;b.setAttribute('title',m==='auto'?'Segue o tema do seu sistema ('+(sys()==='dark'?'escuro':'claro')+')':'Clique para trocar o tema')}
function aplica(m){var D=document.documentElement;D.dataset.mode=m;D.dataset.theme=m==='auto'?sys():m;avSet('tema',m);ax()}
ax();b.addEventListener('click',function(){var m=document.documentElement.dataset.mode||'auto';var n=m==='auto'?'light':m==='light'?'dark':'auto';
function run(){aplica(n);bgBuild(true)}
if(matchMedia('(prefers-reduced-motion: reduce)').matches||window.__inking){aplica(n);return}
var r=b.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,R=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y));
if(!document.startViewTransition||matchMedia('(pointer:coarse)').matches){
var D0=document.documentElement,old=D0.dataset.theme;D0.dataset.theme=n==='auto'?sys():n;var col=getComputedStyle(D0).getPropertyValue('--bg').trim()||getComputedStyle(document.body).backgroundColor;D0.dataset.theme=old;
var K2=inkField(x,y),ov=document.createElement('canvas'),g=ov.getContext('2d'),tc=document.createElement('canvas').getContext('2d');tc.fillStyle=col;tc.fillRect(0,0,1,1);var rgb=tc.getImageData(0,0,1,1).data;
ov.width=K2.W;ov.height=K2.H;window.__inking=1;
ov.style.cssText='position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:2147483000;pointer-events:none;transition:opacity .9s ease';
var im2=g.createImageData(K2.W,K2.H),d2=im2.data;for(var q=0;q<K2.W*K2.H;q++){d2[q*4]=rgb[0];d2[q*4+1]=rgb[1];d2[q*4+2]=rgb[2]}
document.body.appendChild(ov);var s0=performance.now(),DD=7000;
(function st(now){var u=Math.min(1,(now-s0)/DD),e=1-Math.pow(1-u,1.35);K2.wr(K2.p0+(K2.p1-K2.p0)*e,d2);g.putImageData(im2,0,0);
if(u<1)return requestAnimationFrame(st);aplica(n);bgBuild(true);ov.style.opacity=0;setTimeout(function(){ov.remove();window.__inking=0},950)})(s0);
return}
var K=inkField(x,y),root=document.documentElement;root.style.setProperty('--ink','url('+K.frame(K.p0)+')');
var vt=document.startViewTransition(run);
vt.ready.then(function(){var t0=performance.now(),D=7000;root.animate({opacity:[1,1]},{duration:D+80,pseudoElement:'::view-transition-new(root)'});
function step(now){var u=Math.min(1,(now-t0)/D),e=1-Math.pow(1-u,1.35);root.style.setProperty('--ink','url('+K.frame(K.p0+(K.p1-K.p0)*e)+')');if(u<1)requestAnimationFrame(step)}
requestAnimationFrame(step)}).catch(function(){});
vt.finished.then(function(){root.style.removeProperty('--ink')},function(){root.style.removeProperty('--ink')})});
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
 function norm(t){return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
 q.addEventListener('input',function(){var t=norm(q.value.trim()),n=0;
  cards.forEach(function(c){var ok=!t||norm(c.dataset.q).indexOf(t)>-1;c.hidden=!ok;if(ok)n++});
  secs.forEach(function(s){s.hidden=!s.querySelector('.gcard:not([hidden])')});vazio.hidden=n>0});
 if(location.hash){var alvo=document.getElementById(location.hash.slice(1));if(alvo)alvo.classList.add('alvo')}}
})();

(function(){var r=document.querySelector('.rail');if(!r)return;
var s=document.createElement('div');s.className='rs';var nvs=r.querySelectorAll('.nv');if(!nvs.length)return;
r.insertBefore(s,nvs[0]);for(var i=0;i<nvs.length;i++)s.appendChild(nvs[i]);
function mk(c,d,l){var b=document.createElement('button');b.type='button';b.className='rarr '+c;b.setAttribute('aria-label',l);b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>';return b}
var L=mk('rl','M15 6l-6 6l6 6','Ver categorias anteriores'),R=mk('rr','M9 6l6 6l-6 6','Ver mais categorias');
r.insertBefore(L,s);r.appendChild(R);
function up(){var m=s.scrollWidth-s.clientWidth;L.style.visibility=(m<4||s.scrollLeft<4)?'hidden':'visible';R.style.visibility=(m<4||s.scrollLeft>m-4)?'hidden':'visible'}
L.addEventListener('click',function(){s.scrollBy({left:-s.clientWidth*.6,behavior:'smooth'})});
R.addEventListener('click',function(){s.scrollBy({left:s.clientWidth*.6,behavior:'smooth'})});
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
