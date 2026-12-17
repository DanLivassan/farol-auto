"""Limpa saídas dos notebooks antes de compartilhar."""

from pathlib import Path

import nbformat

for path in (Path(__file__).resolve().parents[1] / "notebooks").glob("*.ipynb"):
    notebook = nbformat.read(path, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    nbformat.write(notebook, path)
