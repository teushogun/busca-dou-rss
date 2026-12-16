PAGE = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b3d91">
<title>Radar DOU</title>
<style>
:root{--c:#0b3d91;--bg:#f4f6fb;--t:#1b2333;--m:#5b6577;--b:#dde2ee}
*{box-sizing:border-box}
body{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--t)}
header{background:var(--c);color:#fff;padding:20px 16px}
header h1{margin:0;font-size:1.6rem;letter-spacing:.3px;cursor:pointer}
header p{margin:2px 0 0;opacity:.85;font-size:.9rem}
main{max-width:760px;margin:0 auto;padding:16px}
.card,form{background:#fff;border:1px solid var(--b);border-radius:12px;padding:16px;box-shadow:0 1px 3px #0001}
label{display:block;font-size:.8rem;font-weight:600;color:var(--m);margin:0 0 4px}
input,select,button{font:inherit;width:100%;padding:12px;border:1px solid var(--b);border-radius:10px;background:#fff;color:var(--t)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px}
@media(max-width:480px){.row.r3{grid-template-columns:1fr}}
button{background:var(--c);color:#fff;border:0;font-weight:600;cursor:pointer}
button:disabled{opacity:.6}
button.sec{background:#fff;color:var(--c);border:2px solid var(--c)}
button.red{background:#fff;color:#b00020;border:2px solid #b00020}
.mt{margin-top:16px}
/* menu */
.menu h2{margin:0 0 10px;font-size:1.2rem}
.menu p{margin:6px 0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}
.grid button{padding:18px 8px;background:#e6edfb;color:var(--c);border:1px solid #c9d6f3;font-size:1rem}
.grid button:active{background:#d4e0fa}
.back{width:auto;background:none;color:var(--c);padding:6px 0;margin-bottom:10px;font-weight:600}
h2.v{margin:0 0 12px;font-size:1.2rem}
#res{margin-top:16px;display:grid;gap:12px}
.item h3{margin:0 0 6px;font-size:1.02rem}
.meta{font-size:.82rem;color:var(--m);margin-bottom:8px}
.tag{display:inline-block;background:#e6edfb;color:var(--c);border-radius:6px;padding:1px 8px;font-weight:600;margin-right:6px}
.snip{font-size:.92rem;word-break:break-word}
mark{background:#ffe27a;padding:0 2px;border-radius:3px}
a{color:var(--c);font-weight:600}
.msg{text-align:center;color:var(--m);padding:16px}
.err{color:#b00020}
.ok{color:#1b7f3b}
#rssbox small{display:block;color:var(--m);margin-top:6px;word-break:break-all}
.per{display:grid;gap:8px}.per>button{background:#e6edfb;color:var(--c);border:1px solid #c9d6f3;padding:14px}
.btns{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
.btns button{padding:10px 4px;font-size:.85rem}
[hidden]{display:none!important}
@media print{header,form,#rssbox,.noprint,.back{display:none!important}.card{box-shadow:none;break-inside:avoid}}
</style></head><body>
<header><h1 id="home">\U0001F4E1 Radar DOU</h1><p>Diário Oficial da União em tempo real</p></header>
<main>

<section id="v-menu" class="card menu">
 <h2>\U0001F3DB\uFE0F Menu Principal - Radar DOU</h2>
 <p>\U0001F4CA Seus termos: <b id="cnt">0/5</b></p>
 <p>\U0001F3AF Escolha uma opção:</p>
 <div class="grid">
  <button data-go="cad">\u2795 Cadastrar Termo</button>
  <button data-go="lista">\U0001F4CB Meus Termos</button>
  <button data-go="busca">\U0001F50D Consultar Publicação</button>
  <button data-go="ajuda">\u2753 Ajuda</button>
 </div>
</section>

<section id="v-cad" hidden>
 <button class="back" data-go="menu">\u2190 Menu</button>
 <form id="fc">
  <h2 class="v">\u2795 Cadastrar Termo</h2>
  <label for="cq">Termo ou frase (use vírgula para vários)</label>
  <input id="cq" placeholder="ex.: concurso público, nomeação" required autocomplete="off">
  <div class="row r3">
   <div><label for="cmodo">Modo</label><select id="cmodo"><option value="qualquer">Qualquer termo</option><option value="todos">Todos os termos</option></select></div>
   <div><label for="csecao">Seção</label><select id="csecao"><option value="todas">Todas</option><option value="1">Seção 1</option><option value="2">Seção 2</option><option value="3">Seção 3</option></select></div>
  </div>
  <button class="mt" type="submit">Salvar</button>
  <div id="cmsg" class="msg"></div>
 </form>
</section>

<section id="v-lista" hidden>
 <button class="back" data-go="menu">\u2190 Menu</button>
 <h2 class="v">\U0001F4CB Meus Termos <span id="cnt2" style="color:var(--m);font-weight:400"></span></h2>
 <div id="lista" style="display:grid;gap:12px"></div>
</section>

<section id="v-busca" hidden>
 <button class="back" data-go="menu">\U0001F519 Menu Principal</button>
 <form id="f">
  <h2 class="v">\U0001F50D Consultar Publicações</h2>
  <label for="q">Termos ou frases (separados por vírgula)</label>
  <input id="q" placeholder="ex.: concurso público, nomeação" required autocomplete="off">
  <div class="row r3">
   <div><label for="modo">Modo</label><select id="modo"><option value="qualquer">Qualquer termo</option><option value="todos">Todos os termos</option></select></div>
   <div><label for="secao">Seção</label><select id="secao"><option value="todas">Todas</option><option value="1">Seção 1</option><option value="2">Seção 2</option><option value="3">Seção 3</option></select></div>
  </div>
  <p class="mt" style="margin-bottom:4px"><b>Escolha o período que deseja consultar:</b></p>
  <div class="per">
   <button type="submit" data-p="1">🗓️ 24h (hoje)</button>
   <button type="submit" data-p="7">📆 7 dias</button>
   <button type="submit" data-p="30">🗂️ 30 dias</button>
   <button type="submit" data-p="365">📚 12 meses</button>
   <button type="submit" data-p="0">♾️ Todo período</button>
   <div><label for="data">ou uma data específica</label><div style="display:grid;grid-template-columns:1fr auto;gap:8px"><input type="date" id="data" min="2020-01-01"><button type="submit" data-p="d" style="width:auto;padding:12px 18px">Ir</button></div></div>
  </div>
 </form>
 <div id="prog" class="msg noprint" hidden></div>
 <div id="res"></div>
 <div id="rssbox" class="mt" hidden>
  <button class="sec" id="copy" type="button">\U0001F514 Copiar Link RSS para Notificações Diárias</button>
  <small id="rssurl"></small>
 </div>
</section>

<section id="v-ajuda" class="card" hidden>
 <button class="back" data-go="menu">\u2190 Menu</button>
 <h2 class="v">\u2753 Ajuda</h2>
 <p><b>Cadastrar Termo:</b> guarde até 5 termos para consultar com um toque (ficam salvos neste aparelho).</p>
 <p><b>Meus Termos:</b> busque o DOU de hoje, copie o link RSS ou exclua cada termo.</p>
 <p><b>Consultar Publicação:</b> pesquisa livre em qualquer data, com leitura da matéria completa e PDF.</p>
 <p><b>RSS:</b> cole o link copiado em um leitor de feeds (Feedly, Inoreader…) para receber avisos diários.</p>
</section>
</main>

<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MAX=5, KEY='radar_termos';
const SEC={todas:'Todas as seções','1':'Seção 1','2':'Seção 2','3':'Seção 3'}, MOD={qualquer:'Qualquer termo',todos:'Todos os termos'};
const hoje=new Date(Date.now()-3*3600e3).toISOString().slice(0,10);
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||[]}catch{return []}};
const save=a=>localStorage.setItem(KEY,JSON.stringify(a));

function show(v){
 ['menu','cad','lista','busca','ajuda'].forEach(n=>$('v-'+n).hidden=n!==v);
 if(v==='menu'||v==='lista')count();
 if(v==='lista')render();
 window.scrollTo(0,0);
}
function count(){const n=load().length;$('cnt').textContent=n+'/'+MAX;$('cnt2').textContent=n+'/'+MAX}
document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>show(b.dataset.go));
$('home').onclick=()=>show('menu');

/* cadastrar */
$('fc').addEventListener('submit',e=>{
 e.preventDefault();
 const a=load(),m=$('cmsg');
 if(a.length>=MAX){m.className='msg err';m.textContent='Limite de '+MAX+' termos atingido. Exclua algum em Meus Termos.';return}
 const q=$('cq').value.trim();
 if(a.some(x=>x.q.toLowerCase()===q.toLowerCase()&&x.modo===$('cmodo').value&&x.secao===$('csecao').value)){m.className='msg err';m.textContent='Esse termo já está cadastrado.';return}
 a.push({q,modo:$('cmodo').value,secao:$('csecao').value});save(a);count();
 m.className='msg ok';m.textContent='\\u2705 Termo salvo! ('+a.length+'/'+MAX+')';$('cq').value='';
});

/* meus termos */
function rssLink(x){return location.origin+'/api/rss?'+new URLSearchParams({q:x.q,modo:x.modo,secao:x.secao})}
function render(){
 const a=load(),L=$('lista');
 if(!a.length){L.innerHTML='<div class="card msg">Nenhum termo cadastrado ainda.</div>';return}
 L.innerHTML=a.map((x,i)=>'<div class="card"><b>'+esc(x.q)+'</b><div class="meta">'+MOD[x.modo]+' · '+SEC[x.secao]+'</div>'+
  '<div class="btns"><button data-a="b" data-i="'+i+'">\\u{1F50D} Consultar</button>'+
  '<button class="sec" data-a="r" data-i="'+i+'">\\u{1F514} Copiar RSS</button>'+
  '<button class="red" data-a="d" data-i="'+i+'">\\u{1F5D1} Excluir</button></div></div>').join('');
}
$('lista').addEventListener('click',async e=>{
 const b=e.target.closest('button[data-a]');if(!b)return;
 const a=load(),i=+b.dataset.i,x=a[i];
 if(b.dataset.a==='d'){a.splice(i,1);save(a);count();render()}
 else if(b.dataset.a==='r'){await copiar(rssLink(x));const t=b.textContent;b.textContent='\\u2705 Copiado';setTimeout(()=>b.textContent=t,1800)}
 else{$('q').value=x.q;$('modo').value=x.modo;$('secao').value=x.secao;show('busca')}
});
async function copiar(u){try{await navigator.clipboard.writeText(u)}catch{const i=document.createElement('input');i.value=u;document.body.appendChild(i);i.select();document.execCommand('copy');i.remove()}}

/* consultar */
$('data').value=hoje;$('data').max=hoje;
function qs(rss,d){const p={q:$('q').value.trim(),modo:$('modo').value,secao:$('secao').value};
 if(!rss)p.data=d||hoje; /* RSS diário sempre usa hoje */
 return new URLSearchParams(p).toString()}
let alvo='1',rodando=false,parar=false;
document.querySelectorAll('.per button').forEach(b=>b.addEventListener('click',()=>{alvo=b.dataset.p}));
$('f').addEventListener('submit',async e=>{
 e.preventDefault();
 if(rodando)return;
 const per=alvo,res=$('res'),prog=$('prog');
 const lim=per==='0'?4000:per==='d'?1:+per,dias=[];
 const ini=new Date((per==='d'?($('data').value||hoje):hoje)+'T12:00:00Z');
 for(let i=0;i<lim;i++){const d=new Date(ini-i*864e5),w=d.getUTCDay();
  if(lim>30&&(w===0||w===6))continue; /* períodos longos: pula fins de semana */
  dias.push(d.toISOString().slice(0,10))}
 rodando=true;parar=false;$('rssbox').hidden=true;res.innerHTML='';prog.hidden=false;
 const SECO={todas:'todos','1':'do1','2':'do2','3':'do3'}[$('secao').value];
 const ex={'30':'mes','365':'ano'}[per];
 const oficial=ex?'<div class="msg noprint" style="padding:6px">\u26A1 Mais rápido: <a target="_blank" rel="noopener" href="https://www.in.gov.br/consulta/-/buscar/dou?'+new URLSearchParams({q:'"'+$('q').value.trim()+'"',s:SECO,exactDate:ex,sortType:'0'})+'">pesquisar este período no site oficial do DOU \u2197</a></div>':'';
 res.innerHTML=oficial;
 document.querySelectorAll('.per button').forEach(b=>b.disabled=true);
 let total=0,vazios=0,feitos=0,motivo='';
 const stopBtn=' <button type="button" class="sec" id="stop" style="width:auto;padding:6px 14px">Parar</button>';
 for(const dia of dias){
  if(parar){motivo='Busca interrompida.';break}
  const dt=dia.split('-').reverse().join('/');
  prog.innerHTML='Consultando '+dt+' ('+(feitos+1)+'/'+(per==='0'?'\u221E':dias.length)+') \u2014 '+total+' achada(s)'+(lim>1?stopBtn:'');
  if($('stop'))$('stop').onclick=()=>{parar=true};
  try{
   const r=await fetch('/api/buscar?'+qs(false,dia));const d=await r.json();
   if(!r.ok)throw new Error(d.erro||'Erro na busca');
   feitos++;
   if(d.lidas===0){vazios++;if(lim>1&&vazios>=(lim>30?8:30)&&per!=='1'){motivo='O INLABS não tem edições mais antigas que '+dt+'.';break}}else vazios=0;
   if(d.total){
    total+=d.total;
    res.insertAdjacentHTML('beforeend','<div class="msg" style="padding:6px"><b>📅 '+dt+'</b> \u2014 '+d.total+' matéria(s)</div>');
    d.resultados.forEach(i=>{
     res.insertAdjacentHTML('beforeend','<article class="card item"><h3>'+esc(i.titulo)+'</h3>'+
      '<div class="meta"><span class="tag">Seção '+esc(i.secao)+'</span>'+esc(i.orgao_completo||i.orgao)+'</div>'+
      '<div class="snip">'+i.trecho+'</div>'+
      '<p class="noprint" style="margin:10px 0 0"><a href="/materia?'+new URLSearchParams({id:i.id,data:d.data,secao:i.secao})+'" target="_blank">Ler matéria completa</a> · <a href="'+esc(i.link)+'" target="_blank" rel="noopener">Site oficial \u2197</a></p></article>');
    });
   }
  }catch(err){motivo='Erro: '+err.message;break}
 }
 rodando=false;
 document.querySelectorAll('.per button').forEach(b=>b.disabled=false);
 prog.innerHTML=(motivo?esc(motivo)+' ':'')+(total?'<b>'+total+' matéria(s)</b> em '+feitos+' dia(s) consultado(s). <button type="button" class="sec" style="width:auto;padding:6px 14px;margin-top:6px" onclick="print()">\u2B07 Salvar em PDF</button>':
   'Nenhuma matéria encontrada em '+feitos+' dia(s) consultado(s) (sem edição ou sem ocorrências).');
 $('rssurl').textContent=location.origin+'/api/rss?'+qs(true);$('rssbox').hidden=false;
});
$('copy').addEventListener('click',async()=>{
 const b=$('copy'),t=b.textContent;await copiar($('rssurl').textContent);
 b.textContent='\\u2705 Link copiado!';setTimeout(()=>b.textContent=t,2000);
});
count();
</script></body></html>"""
