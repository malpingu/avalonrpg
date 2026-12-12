(function(){var b=document.getElementById('tema');if(!b)return;var u=b.querySelector('use');var base=u.getAttribute('href').split('#')[0];
function ax(){var d=document.documentElement.dataset.theme==='dark';u.setAttribute('href',base+'#i-'+(d?'sun':'moon'));b.querySelector('span').textContent=d?'Tema claro':'Tema escuro'}
ax();b.addEventListener('click',function(){var d=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=d;try{localStorage.setItem('tema',d)}catch(e){}ax()});})();
