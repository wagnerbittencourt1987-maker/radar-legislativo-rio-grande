"""Confere site/dados/radar.json antes de publicar. Uso: python scripts/validar.py [--publicacao]

Com --publicacao, dados marcados como exemplo são recusados.
Sai com código 1 se achar problema (assim a publicação automática para).
"""
import json
import sys
from pathlib import Path

caminho = Path(__file__).resolve().parent.parent / "site" / "dados" / "radar.json"
erros = []

d = json.loads(caminho.read_text(encoding="utf-8"))

if "--publicacao" in sys.argv and d.get("exemplo"):
    erros.append("dados marcados como EXEMPLO não podem ser publicados")

for campo in ("gerado_em", "periodo", "fonte", "total_sessoes", "vereadores", "proposicoes"):
    if campo not in d:
        erros.append(f"falta o campo '{campo}'")

ids = {v.get("id") for v in d.get("vereadores", [])}
for v in d.get("vereadores", []):
    if (v.get("sessoes_presentes") or 0) > (d.get("total_sessoes") or 0):
        erros.append(f"{v.get('nome')}: presenças maiores que o total de sessões")
for p in d.get("proposicoes", []):
    if not p.get("fonte_url") or p["fonte_url"].startswith("#"):
        if not d.get("exemplo"):
            erros.append(f"{p.get('tipo')} {p.get('numero')}/{p.get('ano')}: sem link para a fonte")
    for a in p.get("autores", []):
        if a not in ids:
            erros.append(f"{p.get('tipo')} {p.get('numero')}/{p.get('ano')}: autor '{a}' não está na lista")

if erros:
    print("REPROVADO:")
    for e in erros:
        print(" -", e)
    sys.exit(1)
print("APROVADO")
