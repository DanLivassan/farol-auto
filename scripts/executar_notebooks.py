"""Executa notebooks com APIs reais e guarda saídas fora do Git."""

import argparse
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--somente", help="Prefixo do notebook, por exemplo 01 ou 09")
parser.add_argument("--a-partir", help="Começar deste prefixo, por exemplo 07")
args = parser.parse_args()
destino = ROOT / "resultados" / "notebooks"
destino.mkdir(parents=True, exist_ok=True)
for caminho in sorted((ROOT / "notebooks").glob("*.ipynb")):
    if args.somente and not caminho.name.startswith(args.somente):
        continue
    if args.a_partir and caminho.name[:2] < args.a_partir:
        continue
    print("Executando com APIs reais:", caminho.name, flush=True)
    notebook = nbformat.read(caminho, as_version=4)
    try:
        NotebookClient(notebook, timeout=600, resources={"metadata": {"path": str(ROOT)}}).execute()
    finally:
        nbformat.write(notebook, destino / caminho.name)
    print("Concluído:", caminho.name, flush=True)
