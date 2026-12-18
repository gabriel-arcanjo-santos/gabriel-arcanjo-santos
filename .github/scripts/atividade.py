"""Escreve no README os repositórios públicos mexidos mais recentemente.

Só lê dados PÚBLICOS da API do GitHub, então nenhum nome de projeto privado
aparece no perfil. Projetos privados continuam contando no gráfico de
contribuições (como quadradinhos anônimos).
"""
import json
import os
import re
import urllib.request
from datetime import datetime, timezone

USUARIO = os.environ["USUARIO"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")
LIMITE = 5
INICIO, FIM = "<!--ATIVIDADE:INICIO-->", "<!--ATIVIDADE:FIM-->"


def repos_publicos() -> list[dict]:
    url = f"https://api.github.com/users/{USUARIO}/repos?type=owner&sort=pushed&per_page=100"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {TOKEN}",
        "User-Agent": "atualizador-de-perfil",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        dados = json.load(resp)
    return [
        r for r in dados
        if not r["private"] and not r["fork"] and not r["archived"]
        and r["name"].lower() != USUARIO.lower()          # ignora o próprio README
    ]


def montar_tabela(repos: list[dict]) -> str:
    if not repos:
        return "_Novos projetos públicos aparecem aqui automaticamente._"
    linhas = ["| Projeto | Sobre | Linguagem | Última mudança |", "|---|---|---|---|"]
    for r in repos[:LIMITE]:
        quando = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
        sobre = (r["description"] or "—").replace("|", "\\|")
        linhas.append(
            f"| [{r['name']}]({r['html_url']}) | {sobre} | {r['language'] or '—'} | {quando:%d/%m/%Y} |"
        )
    return "\n".join(linhas)


def main() -> None:
    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    if INICIO not in readme or FIM not in readme:
        raise SystemExit("Marcadores ATIVIDADE não encontrados no README.")
    bloco = f"{INICIO}\n{montar_tabela(repos_publicos())}\n{FIM}"
    novo = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIM), lambda _: bloco, readme, flags=re.S)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(novo)
    print("README atualizado." if novo != readme else "Sem mudanças.")


if __name__ == "__main__":
    main()
