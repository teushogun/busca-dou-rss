import os
import sys
from datetime import datetime
from email.utils import format_datetime
from xml.sax.saxutils import escape as xesc

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, Query, Request  # noqa: E402
from fastapi.responses import HTMLResponse, JSONResponse, Response  # noqa: E402

import dou  # noqa: E402
from page import PAGE  # noqa: E402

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
        lidas = [0]
        res = dou.buscar(q, modo, secao, data, lidas)
    except dou.InlabsErro as e:
        return JSONResponse({"erro": str(e)}, status_code=502)
    except Exception as e:  # rede, zip corrompido etc.
        return JSONResponse({"erro": f"Falha ao consultar o INLABS: {e}"}, status_code=502)
    return {"data": data, "total": len(res), "lidas": lidas[0], "resultados": res}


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
