# Radar DOU

FastAPI + Vercel. Busca em tempo real nas matérias do dia do DOU via INLABS, com feed RSS.

- `/` interface web · `/api/buscar?q=a,b&modo=qualquer|todos&secao=todas|1|2|3` · `/api/rss` (mesmos parâmetros)

## Deploy na Vercel
1. Importe o repositório na Vercel.
2. Em *Settings → Environment Variables* defina `INLABS_EMAIL` e `INLABS_SENHA`.
3. Deploy. Sem banco; o cache dos XMLs do dia fica em memória da instância (some em cold start).

Teste local: `pip install -r requirements.txt uvicorn && INLABS_EMAIL=... INLABS_SENHA=... uvicorn api.index:app`

## Recursos
- Campo **Data** para consultar edições de outros dias.
- `/materia?id=...&data=...&secao=...` mostra a matéria completa; use "Baixar PDF" (impressão do navegador).
