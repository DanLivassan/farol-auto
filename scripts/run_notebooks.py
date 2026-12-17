"""Executa notebooks com APIs reais e guarda saídas fora do Git."""

import argparse
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--only", "--somente", help="Prefixo do notebook, por exemplo 00 ou 05")
parser.add_argument("--from-prefix", "--a-partir", help="Começar deste prefixo, por exemplo 07")
args = parser.parse_args()
destination = ROOT / "results" / "notebooks"
destination.mkdir(parents=True, exist_ok=True)
for path in sorted((ROOT / "notebooks").glob("*.ipynb")):
    if args.only and not path.name.startswith(args.only):
        continue
    if args.from_prefix and path.name[:2] < args.from_prefix:
        continue
    print("Executando com APIs reais:", path.name, flush=True)
    notebook = nbformat.read(path, as_version=4)
    try:
        NotebookClient(
            notebook, timeout=1200, resources={"metadata": {"path": str(ROOT)}}
        ).execute()
    finally:
        nbformat.write(notebook, destination / path.name)
    print("Concluído:", path.name, flush=True)
