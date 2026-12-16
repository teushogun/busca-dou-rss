"""Acesso ao INLABS (login, download de ZIPs de XML), cache em memória e busca."""
import io
import os
import re
import threading
import time
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from html import escape, unescape

import requests

BASE = "https://inlabs.in.gov.br"
TZ_BR = timezone(timedelta(hours=-3))
# Edições: ordinárias e extras de cada seção
EDICOES = {
    "1": ["DO1", "DO1E"],
    "2": ["DO2", "DO2E"],
    "3": ["DO3", "DO3E"],
}

_lock = threading.Lock()
_cookie = {"value": None, "ts": 0.0}
_cache: dict = {}  # (data, edicao) -> {"ts": float, "artigos": list}
CACHE_OK_TTL = 6 * 3600       # edição baixada: 6h (o DOU pode ganhar edições extras)
CACHE_VAZIO_TTL = 10 * 60     # edição ainda não publicada: tenta de novo em 10 min


class InlabsErro(Exception):
    pass


def hoje() -> str:
    return datetime.now(TZ_BR).strftime("%Y-%m-%d")


def _login(force: bool = False) -> str:
    email = os.environ.get("INLABS_EMAIL")
    senha = os.environ.get("INLABS_SENHA")
    if not email or not senha:
        raise InlabsErro("Variáveis INLABS_EMAIL e INLABS_SENHA não configuradas.")
    with _lock:
        if _cookie["value"] and not force and time.time() - _cookie["ts"] < 3 * 3600:
            return _cookie["value"]
        s = requests.Session()
        r = s.post(f"{BASE}/logar.php", data={"email": email, "password": senha},
                   timeout=20, allow_redirects=False)
        c = s.cookies.get("inlabs_session_cookie") or r.cookies.get("inlabs_session_cookie")
        if not c:
            raise InlabsErro("Falha no login do INLABS. Verifique e-mail e senha.")
        _cookie.update(value=c, ts=time.time())
        return c


def _limpar(html: str) -> str:
    t = re.sub(r"<(br|/p|/div|/tr)\s*/?>", " ", html or "", flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", unescape(t)).strip()


def _parse_zip(blob: bytes) -> list:
    artigos = []
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for nome in z.namelist():
            if not nome.lower().endswith(".xml"):
                continue
            try:
                root = ET.fromstring(z.read(nome))
            except ET.ParseError:
                continue
            for a in root.iter("article"):
                g = lambda tag: _limpar((a.findtext(f"body/{tag}") or ""))
                titulo = g("Identifica") or g("Titulo") or g("Ementa") or a.get("name", "")
                texto = " ".join(x for x in (g("Ementa"), g("Texto")) if x)
                link = a.get("pdfPage") or ""
                paras = [_limpar(x) for x in re.split(r"</p>", a.findtext("body/Texto") or "", flags=re.I)]
                artigos.append({
                    "paragrafos": [x for x in paras if x][:400],
                    "titulo": titulo or a.get("name", "(sem título)"),
                    "orgao": (a.get("artCategory") or "").split("/")[0].strip(),
                    "orgao_completo": (a.get("artCategory") or "").replace("/", " › "),
                    "secao": re.sub(r"\D", "", (a.get("pubName") or "")[:3]) or "?",
                    "edicao": a.get("pubName") or "",
                    "texto": texto,
                    "link": link if link.startswith("http") else
                            "https://www.in.gov.br/consulta/-/buscar/dou?q=" +
                            requests.utils.quote(titulo[:120]),
                    "id": a.get("idMateria") or a.get("id") or nome,
                    "tipo": a.get("artType") or "",
                })
    return artigos


def _baixar(data: str, edicao: str) -> list:
    key = (data, edicao)
    c = _cache.get(key)
    if c:
        ttl = CACHE_OK_TTL if c["artigos"] else CACHE_VAZIO_TTL
        if time.time() - c["ts"] < ttl:
            return c["artigos"]
    url = f"{BASE}/index.php?p={data}&dl={data}-{edicao}.zip"
    for tentativa in (0, 1):
        cookie = _login(force=bool(tentativa))
        r = requests.get(url, cookies={"inlabs_session_cookie": cookie},
                         headers={"Referer": f"{BASE}/index.php?p={data}"}, timeout=50)
        if r.status_code == 200 and r.content[:2] == b"PK":
            artigos = _parse_zip(r.content)
            break
        if r.status_code == 200 and b"logar" in r.content[:2000].lower():
            continue  # sessão expirada -> novo login
        artigos = []  # 404/HTML: edição inexistente (ex.: sem extra, fim de semana)
        break
    else:
        artigos = []
    _cache[key] = {"ts": time.time(), "artigos": artigos}
    # memória limitada: mantém só os 3 dias mais recentes consultados em cache
    datas = sorted({k[0] for k in _cache}, reverse=True)
    for k in [k for k in _cache if k[0] not in datas[:3] and k[0] != hoje()]:
        _cache.pop(k, None)
    return artigos


def carregar(secao: str, data: str | None = None) -> list:
    data = data or hoje()
    secs = ["1", "2", "3"] if secao == "todas" else [secao]
    edicoes = [e for s in secs for e in EDICOES[s]]
    _login()  # falha cedo e uma única vez (evita corrida de logins)
    with ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(lambda e: _baixar(data, e), edicoes))
    return [a for lst in res for a in lst]


# ---------- busca ----------
def _norm(s: str) -> str:
    """minúsculas e sem acento, preservando o comprimento (para mapear trechos)."""
    out = []
    for ch in s:
        d = unicodedata.normalize("NFD", ch)[0].lower()
        out.append(d[0] if d else ch)
    return "".join(out)


def parse_termos(q: str) -> list:
    return [t.strip() for t in (q or "").split(",") if t.strip()]


def _snippet(texto: str, ntexto: str, termos_n: list, janela: int = 160) -> str:
    pos = [(ntexto.find(t), t) for t in termos_n]
    pos = [(p, t) for p, t in pos if p >= 0]
    if not pos:
        return escape(texto[: janela * 2]) + ("…" if len(texto) > janela * 2 else "")
    p0 = min(p for p, _ in pos)
    ini = max(0, p0 - janela)
    fim = min(len(texto), p0 + janela * 2)
    trecho, ntrecho = texto[ini:fim], ntexto[ini:fim]
    marcas = []
    for t in termos_n:
        for m in re.finditer(re.escape(t), ntrecho):
            marcas.append((m.start(), m.end()))
    marcas.sort()
    out, cur = [], 0
    for s, e in marcas:
        if s < cur:
            continue
        out += [escape(trecho[cur:s]), "<mark>", escape(trecho[s:e]), "</mark>"]
        cur = e
    out.append(escape(trecho[cur:]))
    return ("…" if ini > 0 else "") + "".join(out) + ("…" if fim < len(texto) else "")


def buscar(q: str, modo: str, secao: str, data: str | None = None, lidas: list | None = None) -> list:
    """lidas: lista de 1 item preenchida com o nº de matérias do dia (0 = sem edição)."""
    lidas = lidas if lidas is not None else [0]
    termos = parse_termos(q)
    if not termos:
        return []
    termos_n = [_norm(t) for t in termos]
    todos = modo == "todos"
    achados = []
    base = carregar(secao, data)
    lidas[0] = len(base)
    for a in base:
        nt = _norm(a["titulo"] + " " + a["texto"])
        hits = [t in nt for t in termos_n]
        if (all(hits) if todos else any(hits)):
            achados.append({
                "titulo": a["titulo"], "orgao": a["orgao"], "orgao_completo": a["orgao_completo"],
                "secao": a["secao"], "link": a["link"], "id": a["id"], "tipo": a["tipo"],
                "trecho": _snippet(a["titulo"] + " " + a["texto"],
                                   nt, [t for t, h in zip(termos_n, hits) if h]),
                "trecho_texto": _limpar(_snippet(a["titulo"] + " " + a["texto"],
                                                 nt, [t for t, h in zip(termos_n, hits) if h])),
            })
    return achados
