"""Limpa saídas dos notebooks antes de compartilhar."""

from pathlib import Path

import nbformat

for caminho in (Path(__file__).resolve().parents[1] / "notebooks").glob("*.ipynb"):
    livro = nbformat.read(caminho, as_version=4)
    for celula in livro.cells:
        if celula.cell_type == "code":
            celula.outputs = []
            celula.execution_count = None
    nbformat.write(livro, caminho)
