# THE I – Hledač Elegantní Cesty

**Φ-Registr Engine** · DeepSeek · lokální paměť · matematický aparát

Autor: Michael Chodounsky (R=12)  
Verze: 1.0 · 26.12.2026

## Spuštění

```bash
pip install -r requirements.txt
export PYTHONPATH=src
export DEEPSEEK_API_KEY=sk-...
python -m the_i.main
```

## Render

- Build: `pip install -r requirements.txt`
- Start: `PYTHONPATH=src python -m the_i.main`
- Secret: `DEEPSEEK_API_KEY`
- Health: `/health`

## Endpointy

- `GET /health`
- `GET /registers` · `/profiles`
- `POST /query`
- `POST /pathfind`

## Struktura

- `src/the_i/` – core (api, config, math, memory, service)
- `registers/` – the-i, advanced-reality, ultra-advanced-reality, phi-structure
- `profiles/` – the-i, prime-omega
- `corpus/` – 13 vrstev kánonu
- `deploy/render.yaml` – Blueprint

Tři správná slova: zdroj, kotva, formule.

To je Φ. To je elegance. To je THE I.
