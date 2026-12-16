import os
import sys
from datetime import datetime
from email.utils import format_datetime
from xml.sax.saxutils import escape as xesc

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, Query, Request  # noqa: E402
from fastapi.responses import HTMLResponse, JSONResponse, Response  # noqa: E402

import dou  # noqa: E402

app = FastAPI(title="Radar DOU", docs_url=None, redoc_url=None)

MODOS = {"qualquer", "todos"}
SECOES = {"todas", "1", "2", "3"}


def _data(d):
    """Valida AAAA-MM-DD; vazio/ inválido/futuro -> hoje."""
    h = dou.hoje()
    try:
        datetime.strptime(d or "", "%Y-%m-%d")
    except ValueError:
        return h
    return min(d, h)


def _params(q, modo, secao):
    modo = modo if modo in MODOS else "qualquer"
    secao = secao if secao in SECOES else "todas"
    return q, modo, secao


@app.get("/api/buscar")
def api_buscar(q: str = Query(""), modo: str = "qualquer", secao: str = "todas", data: str = ""):
    q, modo, secao = _params(q, modo, secao)
    data = _data(data)
    if not dou.parse_termos(q):
        return JSONResponse({"erro": "Informe ao menos um termo."}, status_code=400)
    try:
        res = dou.buscar(q, modo, secao, data)
    except dou.InlabsErro as e:
        return JSONResponse({"erro": str(e)}, status_code=502)
    except Exception as e:  # rede, zip corrompido etc.
        return JSONResponse({"erro": f"Falha ao consultar o INLABS: {e}"}, status_code=502)
    return {"data": data, "total": len(res), "resultados": res}


@app.get("/api/rss")
def api_rss(request: Request, q: str = Query(""), modo: str = "qualquer", secao: str = "todas", data: str = ""):
    q, modo, secao = _params(q, modo, secao)
    data = _data(data)
    self_url = str(request.url)
    itens, erro = [], None
    if dou.parse_termos(q):
        try:
            itens = dou.buscar(q, modo, secao, data)
        except Exception as e:
            erro = str(e)
    now = format_datetime(datetime.now(dou.TZ_BR))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           f"<title>Radar DOU: {xesc(q or 'sem termos')}</title>",
           f"<link>{xesc(str(request.base_url))}</link>",
           f"<description>Matérias do DOU de {data} contendo "
           f"{'todos os termos' if modo == 'todos' else 'qualquer termo'}: {xesc(q)}</description>",
           "<language>pt-br</language>", f"<lastBuildDate>{now}</lastBuildDate>",
           f'<atom:link href="{xesc(self_url, {chr(34): "&quot;"})}" rel="self" type="application/rss+xml"/>']
    if erro:
        out.append(f"<item><title>Erro ao consultar o INLABS</title><description>{xesc(erro)}</description>"
                   f"<guid isPermaLink=\"false\">erro-{data}</guid><pubDate>{now}</pubDate></item>")
    for i in itens:
        desc = f"{i['orgao_completo']} — Seção {i['secao']}\n{i['trecho_texto']}"
        out.append(
            f"<item><title>{xesc(i['titulo'])}</title><link>{xesc(i['link'])}</link>"
            f"<description>{xesc(desc)}</description>"
            f"<category>Seção {xesc(i['secao'])}</category>"
            f"<guid isPermaLink=\"false\">dou-{data}-{xesc(str(i['id']))}</guid>"
            f"<pubDate>{now}</pubDate></item>")
    out.append("</channel></rss>")
    return Response("\n".join(out), media_type="application/rss+xml; charset=utf-8")


@app.get("/materia", response_class=HTMLResponse)
def materia(id: str, data: str = "", secao: str = "todas"):
    data = _data(data)
    secao = secao if secao in SECOES else "todas"
    try:
        art = next((a for a in dou.carregar(secao, data) if str(a["id"]) == id), None)
    except Exception as e:
        return HTMLResponse(f"<p>Erro: {xesc(str(e))}</p>", status_code=502)
    if not art:
        return HTMLResponse("<p>Matéria não encontrada.</p>", status_code=404)
    paras = "".join(f"<p>{xesc(p)}</p>" for p in art["paragrafos"])
    return MATERIA.format(titulo=xesc(art["titulo"]), orgao=xesc(art["orgao_completo"]),
                          secao=xesc(art["secao"]), data="/".join(reversed(data.split("-"))),
                          link=xesc(art["link"], {'"': "&quot;"}), corpo=paras)


MATERIA = """<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{titulo}</title>
<style>body{{font:16px/1.6 Georgia,serif;max-width:760px;margin:0 auto;padding:16px;color:#1b2333}}
.m{{font:.85rem system-ui;color:#5b6577}}button,a.b{{font:600 .95rem system-ui;padding:10px 14px;border-radius:10px;border:2px solid #0b3d91;
background:#fff;color:#0b3d91;cursor:pointer;text-decoration:none;display:inline-block;margin:0 6px 8px 0}}
@media print{{.no{{display:none}}}}</style></head><body>
<div class="no"><a class="b" href="javascript:history.length>1?history.back():location.href='/'">← Voltar</a>
<button onclick="print()">⬇ Baixar PDF</button><a class="b" href="{link}" target="_blank" rel="noopener">Site oficial ↗</a></div>
<div class="m">DOU · Seção {secao} · {data} · {orgao}</div><h2>{titulo}</h2>{corpo}</body></html>"""


@app.get("/api/index", response_class=HTMLResponse, include_in_schema=False)
@app.get("/api/index.py", response_class=HTMLResponse, include_in_schema=False)
@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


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
header h1{margin:0;font-size:1.6rem;letter-spacing:.3px}
header p{margin:2px 0 0;opacity:.85;font-size:.9rem}
main{max-width:760px;margin:0 auto;padding:16px}
form,.card{background:#fff;border:1px solid var(--b);border-radius:12px;padding:16px;box-shadow:0 1px 3px #0001}
label{display:block;font-size:.8rem;font-weight:600;color:var(--m);margin:0 0 4px}
input,select,button{font:inherit;width:100%;padding:12px;border:1px solid var(--b);border-radius:10px;background:#fff}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px}
@media print{header,form,#rssbox,.noprint{display:none!important}.card{box-shadow:none;break-inside:avoid}}
@media(max-width:480px){.row{grid-template-columns:1fr}}
button{background:var(--c);color:#fff;border:0;font-weight:600;cursor:pointer;margin-top:16px}
button:disabled{opacity:.6}
button.sec{background:#fff;color:var(--c);border:2px solid var(--c);margin-top:0}
#res{margin-top:16px;display:grid;gap:12px}
.card h3{margin:0 0 6px;font-size:1.02rem}
.meta{font-size:.82rem;color:var(--m);margin-bottom:8px}
.tag{display:inline-block;background:#e6edfb;color:var(--c);border-radius:6px;padding:1px 8px;font-weight:600;margin-right:6px}
.snip{font-size:.92rem;word-break:break-word}
mark{background:#ffe27a;padding:0 2px;border-radius:3px}
a{color:var(--c);font-weight:600}
.msg{text-align:center;color:var(--m);padding:20px}
.err{color:#b00020}
#rssbox{margin-top:16px}
#rssbox small{display:block;color:var(--m);margin-top:6px;word-break:break-all}
</style></head><body>
<header><h1>📡 Radar DOU</h1><p>Busque no Diário Oficial da União de hoje</p></header>
<main>
<form id="f">
 <label for="q">Termos ou frases (separados por vírgula)</label>
 <input id="q" name="q" placeholder="ex.: concurso público, nomeação" required autocomplete="off">
 <div class="row">
  <div><label for="modo">Modo</label>
   <select id="modo"><option value="qualquer">Qualquer termo</option><option value="todos">Todos os termos</option></select></div>
  <div><label for="data">Data</label>
   <input type="date" id="data" min="2020-01-01"></div>
  <div><label for="secao">Seção</label>
   <select id="secao"><option value="todas">Todas</option><option value="1">Seção 1</option><option value="2">Seção 2</option><option value="3">Seção 3</option></select></div>
 </div>
 <button id="go" type="submit">Pesquisar</button>
</form>
<div id="res"></div>
<div id="rssbox" hidden>
 <button class="sec" id="copy" type="button">🔔 Copiar Link RSS para Notificações Diárias</button>
 <small id="rssurl"></small>
</div>
</main>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const hoje=new Date(Date.now()-3*3600e3).toISOString().slice(0,10);
$('data').value=hoje;$('data').max=hoje;
function qs(rss){const p={q:$('q').value.trim(),modo:$('modo').value,secao:$('secao').value};
 if(!rss||$('data').value!==hoje)p.data=$('data').value||hoje; // RSS diário sempre usa "hoje"
 return new URLSearchParams(p).toString()}
$('f').addEventListener('submit',async e=>{
 e.preventDefault();
 const go=$('go'),res=$('res');
 go.disabled=true;go.textContent='Buscando…';$('rssbox').hidden=true;
 res.innerHTML='<div class="msg">Consultando o INLABS… a primeira busca do dia pode levar alguns segundos.</div>';
 try{
  const r=await fetch('/api/buscar?'+qs());const d=await r.json();
  if(!r.ok)throw new Error(d.erro||'Erro na busca');
  res.innerHTML=d.total?'<div class="msg">'+d.total+' matéria(s) em '+d.data.split('-').reverse().join('/')+
    ' <button type="button" class="sec noprint" style="margin-top:8px" onclick="print()">⬇ Salvar resultados em PDF</button></div>':
   '<div class="msg">Nenhuma matéria encontrada em '+d.data.split('-').reverse().join('/')+' (sem edição nesse dia ou sem ocorrências).</div>';
  d.resultados.forEach(i=>{
   res.insertAdjacentHTML('beforeend','<article class="card"><h3>'+esc(i.titulo)+'</h3>'+
    '<div class="meta"><span class="tag">Seção '+esc(i.secao)+'</span>'+esc(i.orgao_completo||i.orgao)+'</div>'+
    '<div class="snip">'+i.trecho+'</div>'+
    '<p class="noprint" style="margin:10px 0 0"><a href="/materia?'+new URLSearchParams({id:i.id,data:d.data,secao:i.secao})+'" target="_blank">Ler matéria completa</a> · <a href="'+esc(i.link)+'" target="_blank" rel="noopener">Site oficial ↗</a></p></article>');
  });
  const url=location.origin+'/api/rss?'+qs(true);
  $('rssurl').textContent=url;$('rssbox').hidden=false;
 }catch(err){res.innerHTML='<div class="msg err">'+esc(err.message)+'</div>'}
 go.disabled=false;go.textContent='Pesquisar';
});
$('copy').addEventListener('click',async()=>{
 const u=$('rssurl').textContent,b=$('copy'),t=b.textContent;
 try{await navigator.clipboard.writeText(u)}catch{const i=document.createElement('input');i.value=u;document.body.appendChild(i);i.select();document.execCommand('copy');i.remove()}
 b.textContent='✅ Link copiado!';setTimeout(()=>b.textContent=t,2000);
});
</script></body></html>"""
