/* Página "Criar ficha": modelo para copiar e formulário opcional que monta o mesmo texto. */
(function(){
var dadosEl=document.getElementById('fx-data');if(!dadosEl)return;
var D=JSON.parse(dadosEl.textContent);
var pre=document.getElementById('fx-texto'),det=document.getElementById('fx-form'),st=document.getElementById('fx-st');
var sep='━━━━━━━❰✭❱━━━━━━━';
var campos={},usado=false;

function el(tag,attrs,kids){var e=document.createElement(tag);for(var k in (attrs||{}))e.setAttribute(k,attrs[k]);(kids||[]).forEach(function(c){e.appendChild(typeof c==='string'?document.createTextNode(c):c)});return e}
function lab(txt,input){var l=el('label',{},[txt]);l.appendChild(input);return l}
function inp(id,attrs){var i=el('input',Object.assign({id:id,type:'text',autocomplete:'off'},attrs||{}));campos[id]=i;return i}

/* ---------- formulário ---------- */
var f=document.getElementById('fx-campos');
f.appendChild(lab('Nome',inp('nome')));
f.appendChild(lab('Idade',inp('idade',{inputmode:'numeric'})));
var reg=inp('regiao',{list:'fx-regs'});var dl=el('datalist',{id:'fx-regs'});D.regioes.forEach(function(r){dl.appendChild(el('option',{value:r}))});
f.appendChild(lab('Região de Origem',reg));f.appendChild(dl);
var rs=el('select',{id:'raca'});rs.appendChild(el('option',{value:''},['Escolha uma raça']));D.racas.forEach(function(r){rs.appendChild(el('option',{value:r},[r]))});campos.raca=rs;
f.appendChild(lab('Raça',rs));
var os=el('select',{id:'origem'});os.appendChild(el('option',{value:''},['Escolha uma origem']));
D.origens.forEach(function(g){var og=el('optgroup',{label:g.cat});g.itens.forEach(function(n){og.appendChild(el('option',{value:g.cat+' - '+n},[n]))});os.appendChild(og)});campos.origem=os;
f.appendChild(lab('Origem de poder',os));
var h=el('textarea',{id:'historia',rows:'4'});campos.historia=h;f.appendChild(lab('História',h));
f.appendChild(el('h3',{},['Habilidades']));
for(var i=1;i<=3;i++){
  f.appendChild(lab('Habilidade '+i+' · nome',inp('hn'+i)));
  f.appendChild(lab('Custo',inp('hc'+i)));
  var ef=el('textarea',{id:'he'+i,rows:'2'});campos['he'+i]=ef;f.appendChild(lab('Efeito',ef));
}
f.appendChild(lab('Habilidade de Origem',inp('ho')));
f.appendChild(el('h3',{},['Atributos']));
var tot=el('p',{id:'fx-pts','aria-live':'polite','class':'st'});f.appendChild(tot);
var NA=[['for','Força'],['des','Destreza'],['mag','Magia'],['con','Constituição'],['ego','Ego'],['sor','Sorte']];
var gA=el('div',{'class':'fx-attr'});
NA.forEach(function(a){gA.appendChild(lab(a[1],inp('a-'+a[0],{type:'number',min:'1',step:'1',value:'5',inputmode:'numeric'})))});
f.appendChild(gA);
f.appendChild(el('h3',{},['Perícias']));
var np=el('p',{id:'fx-npp','class':'st'});f.appendChild(np);
var gP=el('div',{id:'fx-pers'});f.appendChild(gP);
f.appendChild(el('h3',{},['Itens iniciais']));
for(var j=1;j<=3;j++)f.appendChild(lab('Item '+j,inp('it'+j)));

function nPer(){var e=parseInt(campos['a-ego'].value,10);return 5+(isNaN(e)||e<0?0:e)}
function sincPer(){
  var n=nPer(),atual=gP.children.length;
  while(gP.children.length<n){var k=gP.children.length+1;gP.appendChild(lab('Perícia '+k,inp('p'+k)))}
  while(gP.children.length>n){var u=gP.lastChild;delete campos[u.querySelector('input').id];gP.removeChild(u)}
  np.textContent='Perícias iniciais: '+n+' (5 + Ego inicial).';
}
function sincPts(){
  var s=0;NA.forEach(function(a){var v=parseInt(campos['a-'+a[0]].value,10);s+=isNaN(v)?0:v});
  var d=30-s;
  tot.textContent=d===0?'30 de 30 pontos distribuídos.':(d>0?'Faltam '+d+' pontos (30 iniciais).':'Passou '+(-d)+' pontos do total de 30.');
  tot.className='st'+(d===0?'':' alerta');
}

/* ---------- texto ---------- */
function v(id){return campos[id]?campos[id].value.trim():''}
function linha(rotulo,valor){return valor?rotulo+' '+valor:rotulo}
function gerar(){
  var L=[];
  L.push('> _Fichα de Personαgem ✍️_','');
  L.push(linha('```[Nome]:```',usado?v('nome'):''));
  L.push(linha('```[Idade]:```',usado?v('idade'):''));
  L.push(linha('```[Região de Origem]:```',usado?v('regiao'):''));
  L.push(linha('```[Raça]:```',usado?v('raca'):''));
  L.push(linha('Origem :',usado?v('origem'):''));
  L.push(sep,'> _História_','- '+(usado?v('historia').replace(/\n+/g,' '):''),sep);
  L.push('> _Habilidades_');
  for(var i=1;i<=3;i++){
    var n=usado?v('hn'+i):'';
    L.push('```['+(n||'Nome')+']```');
    L.push(linha('*Custo*',usado?v('hc'+i):''));
    L.push(linha('_Efeito_',usado?v('he'+i).replace(/\n+/g,' '):''),'');
  }
  L.push('*Habilidade de Origem:*','_• '+(usado?v('ho'):'')+'_',sep,'> _Atributos_','*30 Pontos Iniciais*','');
  NA.forEach(function(a){L.push('*'+a[1]+':*'+(usado?' '+v('a-'+a[0]):''))});
  L.push('','> Perícias');
  var n2=usado?nPer():5;
  for(var p=1;p<=n2;p++)L.push('• '+(usado?v('p'+p):''));
  L.push(sep,'> _Itens Iniciais (3 Opções)_');
  for(var k=1;k<=3;k++)L.push('• '+(usado?v('it'+k):''));
  return L.join('\n').replace(/[ \t]+$/gm,'')+'\n';
}
function atualizar(){pre.textContent=gerar()}

det.addEventListener('input',function(e){
  usado=true;
  if(e.target.id==='a-ego')sincPer();
  sincPts();atualizar();
});
det.addEventListener('change',function(){usado=true;sincPts();atualizar()});

document.getElementById('fx-limpar').addEventListener('click',function(){
  Object.keys(campos).forEach(function(k){var c=campos[k];if(k.indexOf('a-')===0)c.value='5';else c.value=''});
  usado=false;sincPer();sincPts();atualizar();st.textContent='';
});

/* ---------- copiar ---------- */
function copiar(){
  var t=pre.textContent;
  function ok(){st.textContent='Ficha copiada.';clearTimeout(copiar.t);copiar.t=setTimeout(function(){st.textContent=''},2600)}
  function falha(){var r=document.createRange();r.selectNodeContents(pre);var s=getSelection();s.removeAllRanges();s.addRange(r);st.textContent='Selecionei o texto: use Ctrl+C (ou Copiar do celular).'}
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,falha)}
  else{
    var ta=el('textarea',{'aria-hidden':'true',style:'position:fixed;left:-9999px'});ta.value=t;document.body.appendChild(ta);ta.select();
    try{document.execCommand('copy')?ok():falha()}catch(e){falha()}document.body.removeChild(ta);
  }
}
document.getElementById('fx-copiar').addEventListener('click',copiar);

(function(){
var bt=document.getElementById('pa-copiar'),pp=document.getElementById('pa-texto'),ps=document.getElementById('pa-st');
if(!bt||!pp)return;
function ok(){ps.textContent='Pocket Att copiada.';setTimeout(function(){ps.textContent=''},2600)}
function falha(){var r=document.createRange();r.selectNodeContents(pp);var s=getSelection();s.removeAllRanges();s.addRange(r);ps.textContent='Selecionei o texto: use Ctrl+C.'}
bt.addEventListener('click',function(){
  var t=pp.textContent;
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,falha)}
  else{var ta=document.createElement('textarea');ta.style.cssText='position:fixed;left:-9999px';ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy')?ok():falha()}catch(e){falha()}document.body.removeChild(ta)}
});
})();

sincPer();sincPts();atualizar();
})();
