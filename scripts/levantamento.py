"""Levantamento de perfis do nicho pela Business Discovery da API oficial (so le dados publicos).

Uso (no GitHub Actions, com IG_ACCESS_TOKEN e IG_USER_ID):
  python3 scripts/levantamento.py usuario1,usuario2,...   -> grava levantamento.json em RUNNER_TEMP
So funciona com contas comerciais ou de criador. Nao publica nada.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publicar import IG_ID, TOKEN, ErroAPI, chamar  # noqa: E402

CAMPOS = ("business_discovery.username({u}){{username,name,biography,followers_count,media_count,"
          "media.limit(8){{caption,permalink,timestamp,like_count,comments_count,media_product_type}}}}")


def main():
    if not TOKEN or not IG_ID:
        sys.exit("Faltam os segredos IG_ACCESS_TOKEN e/ou IG_USER_ID.")
    nomes = [n.strip().lstrip("@") for n in sys.argv[1].split(",") if n.strip()]
    saida = {}
    for n in nomes:
        try:
            saida[n] = chamar("GET", IG_ID, {"fields": CAMPOS.format(u=n)}).get("business_discovery", {})
            print(f"[ok] {n}: {saida[n].get('followers_count')} seguidores, {len(saida[n].get('media', {}).get('data', []))} posts")
        except ErroAPI as e:
            saida[n] = {"erro": str(e)[:300]}
            print(f"[erro] {n}: {str(e)[:200]}")
    Path(os.environ.get("RUNNER_TEMP", "."), "levantamento.json").write_text(
        json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
