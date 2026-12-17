window.AV_CALC=[{"n": "Análogo", "hp": 1, "for": -100, "con": -100, "des": -100, "esc": 10}, {"n": "Anões", "hp": 100, "for": 10, "con": 10, "des": 0, "esc": 10}, {"n": "Anjo", "hp": 80, "for": 0, "con": -10, "des": -10, "esc": 10}, {"n": "Cog Heads", "hp": 80, "for": 0, "con": 10, "des": 0, "esc": 10}, {"n": "Besta Grande", "hp": 80, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Besta Média", "hp": 60, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Besta Pequena", "hp": 50, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Succubi", "hp": 100, "for": 0, "con": 10, "des": -10, "esc": 10}, {"n": "Doggos", "hp": 50, "for": -10, "con": 0, "des": 10, "esc": 10}, {"n": "Duendes Polares", "hp": 50, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Elfos", "hp": 50, "for": -10, "con": -10, "des": 10, "esc": 10}, {"n": "Felicatus", "hp": 50, "for": -15, "con": 0, "des": 15, "esc": 10}, {"n": "Gigantes", "hp": 100, "for": 50, "con": 50, "des": -50, "esc": 20}, {"n": "Goblin", "hp": 80, "for": 0, "con": 10, "des": 10, "esc": 10}, {"n": "Hexe", "hp": 50, "for": -13, "con": -13, "des": -13, "esc": 10}, {"n": "Humano: Adaptável", "hp": 50, "for": 0, "con": -10, "des": 0, "esc": 10}, {"n": "Humano variante: Médio", "hp": 80, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Humano variante: Elíseo", "hp": 100, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Humano variante: Ura", "hp": 50, "for": 0, "con": -10, "des": 10, "esc": 10}, {"n": "Kobolds", "hp": 50, "for": -15, "con": 0, "des": 15, "esc": 10}, {"n": "Lobisomem", "hp": 100, "for": 10, "con": 10, "des": 10, "esc": 10}, {"n": "Makaiano", "hp": 100, "for": 0, "con": 10, "des": 0, "esc": 10}, {"n": "Metamorfo", "hp": 50, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Zumbis", "hp": 50, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Esqueletos", "hp": 50, "for": -50, "con": 0, "des": 50, "esc": 10}, {"n": "Espectro", "hp": 25, "for": -50, "con": -50, "des": 0, "esc": 10}, {"n": "Rakshasas", "hp": 80, "for": 0, "con": 0, "des": 0, "esc": 10}, {"n": "Slimes", "hp": 50, "for": 0, "con": 0, "des": -20, "esc": 10}];
(function(){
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
})();